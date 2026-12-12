# ÉTAPE 6 : la mesure
# L'agent diagnostique les 6 tickets. On mesure son temps et on vérifie s'il trouve la bonne cause.
# Usage : python mesure.py

import asyncio                    # pour lancer l'agent
import csv                        # pour enregistrer les résultats
import os                         # pour les chemins de fichiers
import time                       # pour chronométrer

from dotenv import load_dotenv    # pour lire la clé Groq dans .env
load_dotenv()

from agent import diagnostiquer   # ton agent de l'étape 4

# La grille de correction : pour chaque ticket, des mots qui DOIVENT apparaître
# dans le diagnostic si l'agent a trouvé la vraie cause (il suffit d'en trouver un).
GRILLE = {
    "INC0001": ["pool"],                                # base de données saturée
    "INC0002": ["transexpress", "timeout"],             # API du transporteur en panne
    "INC0003": ["no space", "disque"],                  # disque plein
    "INC0004": ["export_ventes_quotidien"],             # le piège : la cause est dans commandes-api
    "INC0005": ["429", "quota"],                        # quota d'API dépassé
    "INC0006": ["deux fois", "retry", "double"],        # job lancé deux fois
}

# Ton temps à la main, en minutes : chronomètre-toi en cherchant la cause dans logs.csv
# et runbook.md, puis remplace None par ton temps (ex. 4). Laisse None si tu ne l'as pas mesuré.
TEMPS_MANUEL_MIN = {
    "INC0001": None,
    "INC0002": None,
    "INC0003": None,
    "INC0004": None,
    "INC0005": None,
    "INC0006": None,
}

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mesure_resultats.csv")


def mesurer(llm=None):
    resultats = []
    for id_ticket, mots in GRILLE.items():                         # un ticket après l'autre
        print(f"\n===== {id_ticket} =====")
        debut = time.perf_counter()
        try:
            if llm:
                diagnostic = asyncio.run(diagnostiquer(id_ticket, llm))   # faux LLM (pour les tests)
            else:
                diagnostic = asyncio.run(diagnostiquer(id_ticket))        # vrai LLM (Groq)
        except Exception as erreur:                                 # un ticket qui plante n'arrête pas la mesure
            diagnostic = f"ERREUR : {erreur}"
        duree = round(time.perf_counter() - debut, 1)

        trouve = any(mot in diagnostic.lower() for mot in mots)    # au moins un mot de la grille ?
        print(f"→ {duree} s, cause trouvée : {'oui' if trouve else 'NON'}")

        resultats.append({
            "ticket": id_ticket,
            "temps_agent_s": duree,
            "temps_manuel_min": TEMPS_MANUEL_MIN[id_ticket] if TEMPS_MANUEL_MIN[id_ticket] is not None else "",
            "cause_trouvee": "oui" if trouve else "non",
        })
        time.sleep(2)                                               # petite pause pour ne pas dépasser le quota Groq

    # --- enregistrer le tableau ---
    with open(FICHIER, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=resultats[0].keys())
        ecrivain.writeheader()
        ecrivain.writerows(resultats)

    # --- le résumé ---
    nb_trouves = sum(r["cause_trouvee"] == "oui" for r in resultats)
    temps_moyen = sum(r["temps_agent_s"] for r in resultats) / len(resultats)
    print("\n===== RÉSUMÉ =====")
    print(f"Causes racines trouvées : {nb_trouves}/{len(resultats)} ({100 * nb_trouves / len(resultats):.0f} %)")
    print(f"Temps moyen de l'agent : {temps_moyen:.1f} s par ticket")

    manuels = [r for r in resultats if r["temps_manuel_min"] != ""]
    if manuels:                                                     # seulement si tu as rempli tes temps
        moy_manuel_s = 60 * sum(r["temps_manuel_min"] for r in manuels) / len(manuels)
        moy_agent_s = sum(r["temps_agent_s"] for r in manuels) / len(manuels)
        print(f"Temps moyen à la main : {moy_manuel_s:.0f} s, soit {moy_manuel_s / moy_agent_s:.0f} fois plus lent que l'agent")
    else:
        print("Temps à la main : pas encore mesuré (remplis TEMPS_MANUEL_MIN en haut du fichier)")
    print(f"Détail enregistré dans {os.path.basename(FICHIER)}")


if __name__ == "__main__":
    if not os.environ.get("GROQ_API_KEY"):
        raise SystemExit("GROQ_API_KEY introuvable : vérifie ton fichier .env")
    mesurer()