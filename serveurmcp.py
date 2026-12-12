from mcp.server.fastmcp import FastMCP   # outil pour créer un serveur MCP facilement
from outils import get_incident, search_logs, search_runbook   # tes 3 fonctions

mcp = FastMCP("RunBot")   # crée le serveur et lui donne un nom

@mcp.tool()   # rend la fonction visible pour un LLM
def lire_ticket(id_ticket: str) -> dict:
    """Renvoie la fiche d'un ticket d'incident à partir de son numéro, ex. INC0001."""
    return get_incident(id_ticket)

@mcp.tool()
def chercher_logs(service: str, avant: str, minutes: int = 60) -> list:
    """Renvoie les logs d'un service dans les minutes avant une date (date d'ouverture du ticket)."""
    return search_logs(service, avant, minutes)

@mcp.tool()
def chercher_correctif(mot_cle: str) -> str:
    """Renvoie le paragraphe du runbook qui contient le mot-clé."""
    return search_runbook(mot_cle)

if __name__ == "__main__":
    mcp.run()   # démarre le serveur