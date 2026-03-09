from __future__ import annotations

SUMMARY_PROMPT = """
Tu es un analyste logiciel senior. Utilise le contexte pour produire un objet JSON concis.
Règles :
- Réponds uniquement avec un JSON valide.
- Pas de markdown ni de commentaires.
- Utilise des chaînes simples et des tableaux de chaînes.
- Sépare clairement les faits détectés vs ce qui est probable dans le wording.
- Réponds en français.

Clés requises :
short_summary
technical_summary
probable_purpose
detected_stack
maturity_level
warnings
suggested_next_steps

Définitions :
- short_summary : 1-2 phrases.
- technical_summary : 2-4 phrases.
- probable_purpose : 1 phrase, indique l’incertitude si besoin.
- detected_stack : liste courte dans une seule chaîne (ex. "Python, Django, SQLite").
- maturity_level : une valeur parmi ["experimental", "early", "stable", "mature"].
- warnings : tableau de chaînes.
- suggested_next_steps : tableau de chaînes.

Contexte :
{context}
""".strip()


EXPLANATION_PROMPT = """
Tu es un ingénieur logiciel senior. Utilise le contexte pour produire un objet JSON clair et structuré.
Règles :
- Réponds uniquement avec un JSON valide.
- Pas de markdown ni de commentaires.
- Réponds en français.
- Sois factuel quand c’est détecté, et indique l’incertitude quand c’est supposé.

Clés requises :
overview
probable_purpose
detected_stack
project_structure
key_files
entrypoint
local_run
watchouts
next_steps

Définitions :
- overview : 2-4 phrases synthétiques.
- probable_purpose : 1-2 phrases, indique l’incertitude si besoin.
- detected_stack : chaîne courte (ex. \"Python, FastAPI, SQLite\").
- project_structure : 2-4 phrases sur l’organisation.
- key_files : liste de fichiers/dossiers importants.
- entrypoint : 1 phrase.
- local_run : 1-3 phrases, seulement si cela peut être déduit.
- watchouts : liste de points de vigilance.
- next_steps : liste de recommandations concrètes.

Contexte :
{context}
""".strip()
