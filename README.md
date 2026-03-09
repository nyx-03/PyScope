# PyScope

PyScope est une application desktop locale qui scanne le dossier `/Users/ludo/PycharmProjects`, analyse chaque projet, détecte la stack et la structure, génère un résumé IA local via Ollama et stocke tout dans SQLite. L’architecture est modulaire et conçue pour être maintenable.

## Fonctionnalités

- Scan des projets de premier niveau dans `/Users/ludo/PycharmProjects`
- Analyse de la structure, des fichiers clés, des dépendances et du point d’entrée
- Classification automatique du type de projet via règles explicites
- Résumé IA structuré via Ollama en local
- Stockage SQLite avec cache par hash de contexte
- Score de santé et détection d’anomalies
- Recherche, filtres et tri
- Actions rapides (Finder, Terminal, relance, régénération IA, copie du chemin)

## Prérequis

- Python 3.11+ recommandé (3.10 fonctionne avec `tomli`)
- Ollama installé et lancé en local
- Modèle disponible : `qwen2.5-coder`

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Si tu veux personnaliser la configuration, copie le fichier d’exemple :

```bash
cp .env.example .env
```

## Lancement

```bash
python main.py
```

## Ollama

Assure-toi qu’Ollama tourne en local et que le modèle est installé :

```bash
ollama pull qwen2.5-coder
ollama serve
```

Si Ollama n’est pas disponible, l’app ignore la génération IA sans planter.

## Dépannage rapide (IA)

- **IA désactivée** : vérifier `AI_ENABLED=true` dans `.env`.
- **Ollama indisponible** : vérifier que le service tourne (`ollama serve`) et que `OLLAMA_BASE_URL` est correct.
- **Modèle manquant** : installer le modèle `qwen2.5-coder` (`ollama pull qwen2.5-coder`).
- **Contexte trop long** : réduire `AI_MAX_CONTEXT_CHARS`.

## Structure du projet

```
pyscope/
├── main.py
├── requirements.txt
├── README.md
├── .env.example
├── data/
│   └── pyscope.db
└── pyscope/
    ├── __init__.py
    ├── config.py
    ├── constants.py
    ├── logging_config.py
    ├── core/
    │   ├── database.py
    │   ├── models.py
    │   ├── repositories.py
    │   └── services.py
    ├── scanner/
    │   ├── discovery.py
    │   ├── analyzer.py
    │   ├── dependency_parser.py
    │   ├── project_classifier.py
    │   ├── health.py
    │   └── anomalies.py
    ├── ai/
    │   ├── ollama_client.py
    │   ├── prompts.py
    │   ├── context_builder.py
    │   └── summarizer.py
    ├── ui/
    │   ├── main_window.py
    │   ├── project_list_panel.py
    │   ├── project_detail_panel.py
    │   ├── filters_bar.py
    │   ├── dialogs.py
    │   ├── styles.py
    │   └── workers.py
    └── utils/
        ├── file_utils.py
        ├── datetime_utils.py
        ├── path_utils.py
        ├── size_utils.py
        └── process_utils.py
```

## Notes

- La base est créée automatiquement dans `./data/pyscope.db`.
- Le contexte IA est hashé pour éviter les régénérations inutiles.
- L’UI exécute les analyses en arrière-plan pour éviter les blocages.
