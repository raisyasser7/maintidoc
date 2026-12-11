# MaintiDoc : assistant documentaire multimodal et agentique pour la maintenance

**Module :** IA générative multimodale, EMSI 2026 · **Livrable 1 :** cadrage, corpus et architecture
**Équipe FARIH-RAIS :** Mohamed Amine FARIH · Yasser RAIS

## Objectif du projet
MaintiDoc aide les techniciens de maintenance des **chambres froides** (CF-01 positive, CF-02 négative) et des **centrales de traitement d'air** (CTA-01 simple flux, CTA-02 double flux) :
- il répond à une question en français, accompagnée d'une photo de l'afficheur ou du voyant, en **citant la page et la figure** des documents sources ;
- il consulte l'historique des équipements via un **serveur MCP** ;
- il prépare des tickets de maintenance, créés **uniquement après approbation humaine**.

Il ne pilote aucun équipement, ne garantit aucun diagnostic et ne remplace pas un technicien habilité. Les marques (FrigoNord, AéroMaroc), les utilisateurs, les tickets et les historiques sont **fictifs**.

Stack prévue : Streamlit, FastAPI, LangChain et LangGraph, Qwen2.5-VL-7B-Instruct, Qdrant, BGE-M3, encodeur CLIP multilingue, PyMuPDF et OCR local, PostgreSQL, MinIO, MLflow, Docker Compose.

## Contenu du ZIP `L1_MaintiDoc_FARIH-RAIS.zip`
| Élément | Contenu |
|---|---|
| `L1_MaintiDoc_FARIH-RAIS_Rapport.pdf` | Rapport du livrable 1 (parties 2.1 à 2.6 des consignes) |
| `L1_MaintiDoc_FARIH-RAIS_LienGitHub.txt` | URL du dépôt GitHub (et lien du corpus si celui-ci est hébergé à part) |
| `README.md` | Ce fichier |
| `L1_MaintiDoc_FARIH-RAIS_Corpus/` | `inventaire.csv`, `prompts_corpus.md`, `documents/famille_1/`, `documents/famille_2/`, `images/` |

## Structure du dépôt
```
maintidoc/
├── README.md
├── .gitignore                  # exclut .env, secrets, modèles, index
├── docs/
│   ├── table_reference.md      # référentiel : équipements, 20 codes d'alarme, conventions
│   ├── diagrammes/             # sources Mermaid : architecture, ingestion, requête, ticket
│   └── rapport/rapport_L1.html # source du rapport
├── scripts/
│   ├── corpus_gen/             # générateur des 39 documents synthétiques + contrôles de cohérence
│   ├── requirements-corpus.txt # pymupdf, pillow
│   ├── build_corpus_meta.py    # génère inventaire.csv et prompts_corpus.md
│   ├── build_rapport.py        # génère le PDF du rapport
│   └── assembler_livrable.py   # assemble le ZIP de dépôt
└── corpus/
    ├── inventaire.csv          # 40 documents (39 synthétiques, 1 photo publique), 20 colonnes, UTF-8
    ├── prompts_corpus.md       # prompts P01 à P38 (traçabilité de l'IA)
    ├── documents/famille_1/    # chambres froides
    ├── documents/famille_2/    # CTA
    └── images/                 # photos et maquettes d'afficheurs
```

## Régénérer les livrables
```bash
pip install -r scripts/requirements-corpus.txt
python scripts/build_corpus_meta.py     # inventaire et prompts
python scripts/corpus_gen/generer_corpus.py  # 33 PDF + 6 images synthétiques, contrôles de cohérence
python scripts/build_rapport.py         # rapport PDF (Chrome ou Edge requis)
python scripts/assembler_livrable.py    # dossier et ZIP L1_MaintiDoc_FARIH-RAIS
```
Aucun secret (clé d'API, mot de passe) ne doit être versionné : utiliser un fichier `.env` local, exclu par `.gitignore`.
