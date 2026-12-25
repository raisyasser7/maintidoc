# MaintiDoc : assistant documentaire multimodal et agentique pour la maintenance

**Module :** IA générative multimodale, EMSI 2026 · **Version :** `v0.2-L2` (livrable 2 : RAG multimodal)
**Équipe FARIH-RAIS :** Mohamed Amine FARIH · Yasser RAIS

MaintiDoc aide les techniciens de maintenance des **chambres froides** (CF-01, CF-02) et des **centrales de traitement d'air** (CTA-01, CTA-02). Le livrable 2 fournit :
- l'ingestion du corpus (texte, tableaux, figures, OCR des scans) ;
- un index texte (BGE-M3) et un index image (SigLIP multilingue, retenu après benchmark contre M-CLIP) dans Qdrant ;
- une recherche par question et/ou photo, avec fusion RRF pondérée ;
- un **contrôle d'accès par groupe** appliqué avant la recherche et à l'ouverture des pages et des images.

Aucune réponse n'est générée à ce stade : le modèle vision-langage arrive en semaine 3. Les marques, les utilisateurs, les tickets et les historiques sont **fictifs**.

## 1. Installation (depuis un clone neuf)

Prérequis : Python 3.11, Docker Desktop et, si possible, un GPU NVIDIA. Tesseract 5 n'est utile que pour rejouer le benchmark OCR (`--ocr tesseract`) : l'OCR retenu est EasyOCR, installé par `requirements.txt`. La machine de référence et les licences sont décrites dans [docs/outils_L2.md](docs/outils_L2.md).

```bash
git clone https://github.com/raisyasser7/maintidoc.git && cd maintidoc
python -m venv .venv && .venv\Scripts\activate          # Linux/macOS : source .venv/bin/activate
pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126   # sans GPU : sans --index-url
pip install -r requirements.txt

# Facultatif (benchmark OCR) : Tesseract 5 (Windows : winget install UB-Mannheim.TesseractOCR) + modèle français
mkdir .cache\tessdata
curl -L -o .cache/tessdata/fra.traineddata https://github.com/tesseract-ocr/tessdata_fast/raw/main/fra.traineddata
curl -L -o .cache/tessdata/osd.traineddata https://github.com/tesseract-ocr/tessdata_fast/raw/main/osd.traineddata

# Services : copier .env.example en .env et choisir deux mots de passe locaux
copy .env.example .env                                   # puis éditer POSTGRES_PASSWORD et MINIO_ROOT_PASSWORD
docker compose up -d                                     # Qdrant 1.20.3, PostgreSQL 16.4, MinIO
```

Les modèles (environ 4 Go : BGE-M3, M-CLIP, SigLIP, EasyOCR) sont téléchargés au premier lancement dans `.cache/`.

## 2. Commandes

| Étape | Commande | Résultat |
|---|---|---|
| Ingestion complète | `python scripts/ingest.py --corpus corpus/` | Éléments dans PostgreSQL, images dans MinIO, index Qdrant. Résumé dans `data/ingestion_resume.json` |
| Ingestion d'un sous-ensemble | `python scripts/ingest.py --corpus corpus/ --docs manuel_cf01 manuel_cta01` | Vérification rapide |
| Tests d'accès | `pytest tests/` | Tests autonomes : index en mémoire, sans GPU ni Docker |
| API | `uvicorn src.api:app --port 8000` | `POST /search`, `GET /elements/{doc}/{element}/image`, `GET /documents/{doc}/pages/{n}` |
| Page de test | `streamlit run app/streamlit_app.py` | Choix de l'utilisateur fictif, question, photo, ouverture d'une page |
| Évaluation | `python scripts/evaluer_recherche.py` | `eval/resultats_evaluation.csv`, `eval/metriques.json` (Recall@5, MRR@10) |
| Benchmark OCR | `python scripts/benchmark_ocr.py` | Lignes OCR de `eval/benchmark_outils.csv` |
| Benchmark encodeurs | `python scripts/benchmark_encodeurs.py` | Lignes « encodeur texte-image » de `eval/benchmark_outils.csv` |

Exemple d'appel de l'API (l'authentification est simulée par l'en-tête `X-Utilisateur`) :
```bash
curl -X POST 127.0.0.1:8000/search -H "X-Utilisateur: tech_froid_01" -F "question=Que signifie l'alarme HA ?" -F "photo=@eval/photos/q_fnr300_ha_cf02.jpg"
```

## 3. Modèles utilisés et temps d'indexation

| Rôle | Modèle (révision figée dans `src/indexation/encodeurs.py`) | Licence |
|---|---|---|
| Encodeur texte | `BAAI/bge-m3` (1024 dimensions, FP16) | MIT |
| Encodeur texte-image (retenu) | `google/siglip-base-patch16-256-multilingual` (768 dimensions) | Apache 2.0 |
| Encodeur texte-image (comparé, écarté) | `sentence-transformers/clip-ViT-B-32-multilingual-v1` + `clip-ViT-B-32` | Apache 2.0 / non déclarée |
| OCR (retenu) | EasyOCR 1.7.2, modèle français, GPU | Apache 2.0 |
| OCR (comparé, écarté) | Tesseract 5.4.0, `fra` tessdata_fast | Apache 2.0 |

Benchmarks : [eval/benchmark_outils.csv](eval/benchmark_outils.csv). Fusion retenue : RRF pondérée, k = 60 (texte 1, photo → image 0,5, question → image 0) ; mesure des poids dans [eval/balayage_poids_rrf.csv](eval/balayage_poids_rrf.csv).

Temps mesurés sur la machine de référence (RTX 4060 Laptop 8 Go, i7-13650HX, 16 Go), corpus de 40 documents, 287 éléments :

| Étape | Durée |
|---|---|
| Extraction + OCR (EasyOCR) | 453.2 s |
| Stockage (PostgreSQL + MinIO, 194 images) | 4.8 s |
| Index texte (280 points) | 6.3 s |
| Index image (54 points) | 4.3 s |
| **Total** (modèles déjà téléchargés) | **496.3 s** |

Mesure du 2026-12-25, PC portable en mode d'alimentation silencieux avec d'autres programmes ouverts. Le 2026-12-11, la même commande avait pris 181.6 s.

## 4. Utilisateurs fictifs ([config/utilisateurs.yaml](config/utilisateurs.yaml))

| Utilisateur | Groupe | Documents visibles |
|---|---|---|
| `tech_froid_01`, `tech_froid_02` | `techniciens_froid` | 20 documents des chambres froides |
| `tech_cta_01`, `tech_cta_02` | `techniciens_cta` | 19 documents des CTA (la note de service piégée est exclue) |
| `resp_maint_01` | `responsables` | Les 40 documents |

## 5. Structure du dépôt

```
maintidoc/
├── README.md · requirements.txt · docker-compose.yml · .env.example · .gitignore
├── config/utilisateurs.yaml       # utilisateurs et groupes fictifs
├── src/
│   ├── ingestion/                 # inventaire, extraction PyMuPDF, OCR, découpage
│   ├── indexation/                # encodeurs, collections Qdrant
│   ├── recherche/                 # recherche multimodale, fusion RRF
│   ├── acces/                     # droits, filtre Qdrant, contrôle d'affichage
│   ├── stockage/                  # MinIO et PostgreSQL
│   └── api.py                     # FastAPI
├── app/streamlit_app.py           # page de test
├── scripts/                       # ingest.py, evaluer_recherche.py, benchmarks, outils du livrable 1
├── tests/                         # test_acces.py (contrôle d'accès), test_encodeurs.py (chemins accentués), test_api_photo.py
├── eval/                          # questions_test.csv, benchmark_outils.csv, photos de requête, résultats
├── docs/
│   ├── outils_L2.md               # outils, versions, licences
│   ├── table_reference.md         # référentiel des équipements et des codes (livrable 1)
│   ├── diagrammes/                # sources Mermaid
│   └── veille/                    # veille_rag.md, sources_veille.csv
├── corpus/                        # 40 documents, inventaire.csv, prompts_corpus.md (livrable 1)
├── Livrable_1/                    # rendu du livrable 1 (ZIP + dossier)
└── Livrable_2/                    # rendu du livrable 2 (ZIP + dossier)
```

Aucun secret n'est versionné. Les mots de passe locaux se trouvent dans `.env`, qui est exclu par `.gitignore`.
