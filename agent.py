import asyncio   # pour parler au serveur MCP (communication asynchrone)
import json      # pour lire les arguments que le LLM envoie aux outils
import os        # pour lire la clé GROQ_API_KEY
import re        # pour masquer les mots de passe dans les résultats
import sys       # pour lire le numéro de ticket donné en ligne de commande

from mcp import ClientSession, StdioServerParameters   # client MCP
from mcp.client.stdio import stdio_client              # lance le serveur et lui parle

MODELE = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
# modèle Groq utilisé ; on peut en changer sans toucher au code : export GROQ_MODEL=...
TOURS_MAX = 10
# l'agent s'arrête au bout de 10 tours, même s'il n'a pas fini

CONSIGNES = """Tu es un ingénieur RUN qui diagnostique des incidents d'une supply chain.
Méthode :
1. Lis le ticket avec lire_ticket.
2. Cherche les logs du service concerné avec chercher_logs (avant = date d'ouverture du ticket).
3. Si les logs pointent vers un autre service ou un job amont, fouille aussi ce service,
   et élargis la fenêtre (minutes=180 par exemple) si besoin.
   Services connus : commandes-api, transport-api, reappro-entrepot, prevision-ventes.
4. Cherche le correctif dans le runbook avec chercher_correctif (un seul mot-clé simple,
   par exemple "pool", "disque", "transporteur", "amont", "429", "deux fois").
Ne devine pas : appuie-toi uniquement sur ce que renvoient les outils.
Termine par ce diagnostic, en français :
- Catégorie :
- Cause racine :
- Preuves : (lignes de logs exactes, avec l'heure)
- Correctif :
- Confiance : haute / moyenne / basse, avec la raison"""


def masquer_secrets(texte):
    # remplace "password=xxx", "token=xxx"... par "password=***" avant d'envoyer au LLM
    return re.sub(r"(?i)\b(password|passwd|pwd|token|secret|api_key)=\S+", r"\1=***", texte)


def llm_groq(messages, outils):
    # envoie la conversation et la liste des outils à Groq, renvoie la réponse du LLM
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["GROQ_API_KEY"], base_url="https://api.groq.com/openai/v1")
    reponse = client.chat.completions.create(model=MODELE, messages=messages, tools=outils)
    return reponse.choices[0].message


async def diagnostiquer(id_ticket, llm=llm_groq):
    # la boucle de l'agent : le LLM choisit un outil, le serveur l'exécute, et on recommence
    dossier = os.path.dirname(os.path.abspath(__file__))
    serveur = StdioServerParameters(
        command=sys.executable,                          # le Python du .venv
        args=[os.path.join(dossier, "serveurmcp.py")],   # ton serveur MCP
        cwd=dossier,                                     # pour qu'il trouve tickets.json, etc.
    )
    journal_serveur = open(os.path.join(dossier, "serveur.log"), "w")
    # les messages techniques du serveur vont dans serveur.log au lieu d'encombrer l'écran
    async with stdio_client(serveur, errlog=journal_serveur) as (lecture, ecriture):
        async with ClientSession(lecture, ecriture) as session:
            await session.initialize()

            # 1. on demande au serveur la liste de ses outils, au format attendu par le LLM
            outils = [
                {
                    "type": "function",
                    "function": {
                        "name": o.name,
                        "description": o.description,
                        "parameters": o.inputSchema,
                    },
                }
                for o in (await session.list_tools()).tools
            ]

            messages = [
                {"role": "system", "content": CONSIGNES},
                {"role": "user", "content": f"Diagnostique l'incident {id_ticket}."},
            ]

            for _ in range(TOURS_MAX):
                # 2. le LLM réfléchit : soit il appelle des outils, soit il donne sa réponse
                message = llm(messages, outils)
                appels = message.tool_calls or []
                messages.append({
                    "role": "assistant",
                    "content": message.content or "",
                    **({"tool_calls": [
                        {"id": a.id, "type": "function",
                         "function": {"name": a.function.name, "arguments": a.function.arguments}}
                        for a in appels
                    ]} if appels else {}),
                })
                if not appels:
                    return message.content   # plus d'outil demandé : c'est le diagnostic

                # 3. on exécute chaque outil demandé sur le serveur MCP
                for appel in appels:
                    arguments = json.loads(appel.function.arguments or "{}")
                    print(f"🔧 {appel.function.name} {arguments}")
                    resultat = await session.call_tool(appel.function.name, arguments)
                    texte = "\n".join(c.text for c in resultat.content if hasattr(c, "text"))
                    # 4. le résultat repart vers le LLM, sans les secrets
                    messages.append({
                        "role": "tool",
                        "tool_call_id": appel.id,
                        "content": masquer_secrets(texte) or "(aucun résultat)",
                    })

            return f"Arrêt après {TOURS_MAX} tours sans diagnostic final."


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : python agent.py INC0001")
    try:
        from dotenv import load_dotenv
        load_dotenv()   # lit la clé dans un fichier .env s'il existe
    except ImportError:
        pass
    if not os.environ.get("GROQ_API_KEY"):
        sys.exit("GROQ_API_KEY introuvable : fais export GROQ_API_KEY=... dans CE terminal, "
                 "ou mets-la dans un fichier .env")
    print(asyncio.run(diagnostiquer(sys.argv[1])))
