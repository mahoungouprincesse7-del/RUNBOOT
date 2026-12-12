import json            # module pour lire les fichiers JSON
import pandas as pd    # pandas, pour lire logs.csv sous forme de tableau



def get_incident(id_ticket):
    # id_ticket : le numéro reçu, par exemple "INC0001"
    with open("tickets.json", "r", encoding="utf-8") as f:
        # ouvre le fichier en lecture ; "with" le referme tout seul à la fin
        tickets = json.load(f)
        # transforme le JSON en une liste de 6 tickets
    for ticket in tickets:
        # passe sur chaque ticket de la liste, un par un
        if ticket["id"] == id_ticket:
            # compare l'id de ce ticket au numéro reçu
            return ticket
            # trouvé : renvoie toute la fiche (titre, description, service, priorité, date)
    return {"erreur": f"Ticket {id_ticket} introuvable"}
    # après la boucle : aucun ticket ne correspond, on renvoie un message d'erreur


def search_logs(service, avant, minutes=60):
    # service : l'application à fouiller, par exemple "commandes-api"
    # avant : la date d'ouverture du ticket, par exemple "2026-12-08T09:42:00"
    # minutes : la taille de la fenêtre ; 60 par défaut si on ne précise rien
    logs = pd.read_csv("logs.csv")
    # charge les logs dans un tableau : timestamp, service, niveau, message
    logs["timestamp"] = pd.to_datetime(logs["timestamp"])
    # les dates sont du texte ; on les transforme en vraies dates pour pouvoir calculer
    fin = pd.to_datetime(avant)
    # fin de la fenêtre : le moment où le ticket a été ouvert
    debut = fin - pd.Timedelta(minutes=minutes)
    # début de la fenêtre : on retire 60 minutes (Timedelta = une durée)
    filtre = (
        (logs["service"] == service)       # bon service
        & (logs["timestamp"] >= debut)     # ET après le début
        & (logs["timestamp"] <= fin)       # ET avant la fin
    )
    # pour chaque ligne : vrai si les 3 conditions sont vraies, faux sinon
    return logs[filtre].to_dict(orient="records")
    # garde les lignes "vrai" et les renvoie en liste de dictionnaires, lisible par un LLM


def search_runbook(mot_cle):
    # mot_cle : le mot à chercher, par exemple "disque"
    with open("runbook.md", "r", encoding="utf-8") as f:
        # ouvre le runbook en lecture
        texte = f.read()
        # lit tout le texte d'un coup
    for paragraphe in texte.split("## "):
        # coupe le texte à chaque titre de panne : un morceau par panne
        if mot_cle.lower() in paragraphe.lower():
            # tout en minuscules : "Disque" et "disque" sont trouvés pareil
            return paragraphe.strip()
            # renvoie le morceau trouvé, sans les espaces en trop au début et à la fin
    return f"Aucun correctif trouvé pour « {mot_cle} »"
    # aucun morceau ne contient le mot-clé


if __name__ == "__main__":
    # ces tests ne tournent que si on lance ce fichier directement
    print(get_incident("INC0001"))      # doit afficher le premier ticket
    print(get_incident("INC9999"))      # doit afficher le message d'erreur
    print(search_logs("commandes-api", "2026-12-08T09:42:00"))  # doit montrer les erreurs « pool exhausted »
    print(search_runbook("disque"))     # doit afficher le paragraphe sur le disque plein