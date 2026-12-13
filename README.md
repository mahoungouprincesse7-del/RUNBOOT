# 🤖 RunBot — AI Agent for IT Incident Management

Prototype d'agent IA d'assistance aux équipes RUN (maintien en conditions opérationnelles) d'applications de supply chain, basé sur un LLM et le **Model Context Protocol (MCP)**.

## 🎯 Objectif

Automatiser le diagnostic des incidents informatiques : analyser les tickets, identifier la cause racine à partir des logs, proposer un correctif et soumettre celui-ci à une validation humaine avant toute mise à jour.

Ce projet personnel est réalisé avec des données entièrement simulées.

## 📊 Résultats

| Indicateur | Résultat |
|---|---:|
| Incidents simulés | 6 |
| Causes racines identifiées | 6/6 (100 %) |
| Temps moyen de diagnostic | ~15 secondes |
| Validation humaine | Obligatoire avant mise à jour |

Résultats obtenus avec `openai/gpt-oss-120b` via Groq. L'évaluation repose sur une vérification par mots-clés ; ces résultats ne constituent pas une validation en production.

## 🏗️ Architecture

```mermaid
flowchart LR
    U[Équipe RUN] --> A[Agent IA]
    A <-->|Raisonnement et choix des outils| L[LLM - Groq]
    A <-->|MCP| S[Serveur MCP]
    S --> T[(Tickets simulés)]
    S --> G[(Logs simulés)]
    S --> R[(Runbook)]
    A --> V{Validation humaine}
    V -->|Oui| M[Mise à jour simulée du ticket]
    V -->|Non| J[Journal du refus]
```

## 🔎 Fonctionnalités

- Lecture des tickets et recherche ciblée dans les logs.
- Identification des causes racines, y compris dans des services dépendants.
- Recherche de correctifs dans un runbook.
- Diagnostic structuré : catégorie, cause, preuves, correctif et niveau de confiance.
- Boucle agentique limitée à 10 tours et masquage de certains secrets dans les logs avant transmission au LLM.
- Validation humaine et journalisation des décisions.

## 🛠️ Technologies

`Python` • `MCP / FastMCP` • `LLM` • `Groq API` • `Tool Calling` • `Asyncio` • `Pandas` • `Human-in-the-loop`

## 📁 Structure du projet

| Fichier | Rôle |
|---|---|
| `agent.py` | Boucle agentique et appels au LLM |
| `serveurmcp.py` | Serveur MCP exposant les outils |
| `outils.py` | Recherche dans les tickets, logs et runbook |
| `valider.py` | Validation humaine et journalisation |
| `mesure.py` | Évaluation des performances |
| `tickets.json`, `logs.csv`, `runbook.md` | Données simulées |
| `mesure_resultats.csv` | Résultats de l'évaluation |

## ▶️ Installation et utilisation

Python 3.10 ou supérieur.

```bash
git clone https://github.com/mahoungouprincesse7-del/RUNBOOT.git
cd RUNBOOT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Créer un fichier local `.env` contenant `GROQ_API_KEY=` suivi de sa propre clé Groq. Ne jamais publier ce fichier.

```bash
python agent.py INC0004
python valider.py INC0001
python mesure.py
```
## Consulter un ticket avec Streamlit

Depuis la racine du projet, avec l’environnement virtuel activé, lance ces commandes pour utiliser l’interface seule :

```bash
python -m pip install streamlit pandas
python -m streamlit run app.py
```

Dans le navigateur, saisis `INC0001` et appuie sur Entrée pour afficher la fiche du ticket. Essaie `INC9999` pour vérifier que l’application signale un ticket introuvable.

## 🚀 Perspectives

Connecteurs vers ServiceNow et Datadog, recherche sémantique (RAG) dans le runbook et évaluation sur des incidents réels.

👩‍💻 **Princesse Mahoungou** — M1 Modélisation des données, Université de Lille · [LinkedIn](https://www.linkedin.com/in/mahoungou-princesse-74509a2a0)
