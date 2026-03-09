# PyScope

PyScope est une application desktop locale qui analyse des projets sur disque, détecte leur stack, calcule un score de santé, génère un résumé IA via Ollama et affiche le tout dans une interface PySide6 moderne et productive. Toutes les données restent en local et sont stockées en SQLite.

## Points clés

- 100 % local (analyse, IA, stockage)
- Scan configurable par dossier racine
- Détection de stack, dépendances, anomalies et point d’entrée
- Résumé IA structuré avec cache par hash de contexte
- Explication de projet détaillée (IA)
- Score de santé explicable
- Interface multi‑pages avec navigation latérale

## Pages disponibles

- Dashboard
- Projets (liste + détail)
- Anomalies (vue consolidée)
- Dépendances (vue consolidée)
- IA (résumés par projet)
- Paramètres
- Historique

## Prérequis

- Python 3.11+ recommandé
- Ollama installé et lancé en local
- Modèle disponible : `qwen2.5-coder`

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configuration optionnelle :

```bash
cp .env.example .env
```

## Lancement

```bash
python main.py
```

## Configuration

Les variables suivantes sont supportées (voir `.env.example`) :

- `ROOT_PROJECTS_DIR`
- `DATABASE_PATH`
- `OLLAMA_BASE_URL`
- `OLLAMA_MODEL`
- `OLLAMA_REQUIRED_MODELS`
- `OLLAMA_TIMEOUT`
- `AI_ENABLED`
- `AI_MAX_CONTEXT_CHARS`
- `AI_STARTUP_CHECK`
- `SCAN_MAX_DEPTH`
- `SCAN_EXCLUDED_DIRS`

Le dossier de scan peut aussi être changé depuis l’UI, et le choix est persisté.

## Ollama

Assure-toi qu’Ollama tourne en local et que le modèle est installé :

```bash
ollama pull qwen2.5-coder
ollama serve
```

Si Ollama est indisponible, l’app continue sans IA.

## Dépannage rapide (IA)

- IA désactivée : vérifier `AI_ENABLED=true`.
- Ollama indisponible : vérifier que le service tourne (`ollama serve`) et que `OLLAMA_BASE_URL` est correct.
- Modèle manquant : installer le modèle `qwen2.5-coder`.
- Contexte trop long : réduire `AI_MAX_CONTEXT_CHARS`.

## Structure du projet

```
PyScope/
├── main.py
├── requirements.txt
├── pyproject.toml
├── README.md
├── .env.example
├── data/
│   └── pyscope.db
├── tests/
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
    │   ├── navigation_sidebar.py
    │   ├── dashboard_widget.py
    │   ├── filters_bar.py
    │   ├── project_list_panel.py
    │   ├── project_detail_panel.py
    │   ├── dialogs.py
    │   ├── styles.py
    │   ├── workers.py
    │   ├── pages/
    │   │   ├── dashboard_page.py
    │   │   ├── projects_page.py
    │   │   ├── anomalies_page.py
    │   │   ├── dependencies_page.py
    │   │   ├── ai_page.py
    │   │   ├── settings_page.py
    │   │   └── history_page.py
    │   └── widgets/
    │       └── health_indicator.py
    └── utils/
        ├── file_utils.py
        ├── datetime_utils.py
        ├── path_utils.py
        ├── size_utils.py
        └── process_utils.py
```

## Notes

- La base SQLite est créée automatiquement dans `./data/pyscope.db`.
- Le contexte IA est hashé pour éviter les régénérations inutiles.
- Les analyses tournent en arrière‑plan pour ne pas bloquer l’UI.
