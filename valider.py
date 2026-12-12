# ÉTAPE 5 : validation humaine + journal
# L'agent PROPOSE un correctif. Rien n'est modifié tant qu'un humain n'a pas dit « oui ».
# Usage : python valider.py INC0001

import asyncio                    # pour lancer l'agent (il est asynchrone)
import csv                        # pour écrire le journal au format CSV
import json                       # pour écrire les mises à jour du ticket
import os                         # pour construire les chemins de fichiers
import sys                        # pour lire le numéro de ticket tapé
import time                       # pour chronométrer le diagnostic
from datetime import datetime     # pour dater chaque ligne du journal

from dotenv import load_dotenv    # pour lire la clé Groq dans le fichier .env
load_dotenv()                     # à faire AVANT d'utiliser l'agent, sinon la clé est introuvable

from agent import diagnostiquer   # on réutilise ton agent de l'étape 4, sans le modifier

DOSSIER = os.path.dirname(os.path.abspath(__file__))                   # le dossier runboot
JOURNAL = os.path.join(DOSSIER, "journal.csv")                          # le journal de toutes les actions
SERVICENOW = os.path.join(DOSSIER, "servicenow_mises_a_jour.json")      # ServiceNow simulé : les tickets mis à jour


def ecrire_journal(id_ticket, action, detail=""):
    # ajoute une ligne au journal : quand, quel ticket, quelle action, quel détail
    nouveau = not os.path.exists(JOURNAL)                       # le fichier n'existe pas encore ?
    with open(JOURNAL, "a", newline="", encoding="utf-8") as f:  # "a" = ajouter à la fin, sans effacer
        ecrivain = csv.writer(f)
        if nouveau:
            ecrivain.writerow(["horodatage", "ticket", "action", "detail"])   # en-tête, une seule fois
        ecrivain.writerow([datetime.now().isoformat(timespec="seconds"), id_ticket, action, detail])


def mettre_a_jour_ticket(id_ticket, diagnostic, valideur):
    # simule la mise à jour du ticket dans ServiceNow (seulement après validation humaine)
    mises_a_jour = []
    if os.path.exists(SERVICENOW):                              # s'il y a déjà des mises à jour, on les garde
        with open(SERVICENOW, encoding="utf-8") as f:
            mises_a_jour = json.load(f)
    mises_a_jour.append({
        "ticket": id_ticket,
        "statut": "Correctif validé – en cours d'application",
        "note_de_travail": diagnostic,                          # le diagnostic de l'agent, copié dans le ticket
        "valide_par": valideur,                                 # qui a dit oui
        "date_validation": datetime.now().isoformat(timespec="seconds"),
    })
    with open(SERVICENOW, "w", encoding="utf-8") as f:
        json.dump(mises_a_jour, f, ensure_ascii=False, indent=2)   # ensure_ascii=False garde les accents


def main(id_ticket):
    ecrire_journal(id_ticket, "debut_diagnostic")

    debut = time.perf_counter()                                 # top chrono
    diagnostic = asyncio.run(diagnostiquer(id_ticket))          # l'agent enquête (lire_ticket, chercher_logs...)
    duree = round(time.perf_counter() - debut, 1)               # fin du chrono, en secondes

    ecrire_journal(id_ticket, "diagnostic_propose", f"{duree} s")
    print("\n" + diagnostic)
    print(f"\n⏱️  Diagnostic en {duree} secondes")

    # --- Le moment clé : c'est l'humain qui décide ---
    reponse = input("\nValides-tu ce correctif ? (oui / non) : ").strip().lower()

    if reponse.startswith("o"):   # accepte "oui", "o", "oui c'est bon"..
        valideur = input("Ton nom : ").strip() or "inconnu"
        mettre_a_jour_ticket(id_ticket, diagnostic, valideur)
        ecrire_journal(id_ticket, "correctif_valide", valideur)
        print(f"✅ Ticket {id_ticket} mis à jour dans servicenow_mises_a_jour.json")
    else:
        raison = input("Pourquoi refuses-tu ? (une phrase) : ").strip()
        ecrire_journal(id_ticket, "correctif_refuse", raison)   # un refus est aussi une information utile
        print("❌ Refusé : rien n'a été modifié.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage : python valider.py INC0001")
    if not os.environ.get("GROQ_API_KEY"):
        sys.exit("GROQ_API_KEY introuvable : vérifie ton fichier .env")
    main(sys.argv[1])