# Outils et prérequis du livrable 2

Référentiel des outils utilisés pour l'ingestion, l'indexation, la recherche et le contrôle d'accès.
Toutes les versions sont figées : bibliothèques Python dans `requirements.txt`, services dans
`docker-compose.yml` et modèles par révision Hugging Face dans `src/indexation/encodeurs.py`.
Les licences ont été lues sur la fiche ou le dépôt officiel de chaque outil le 2026-12-11.

## 1. Conformité au cahier des charges

| Composant | Imposé par le cahier des charges | Outil retenu | Version | Licence | Benchmark |
|---|---|---|---|---|---|
| Extraction des PDF | PyMuPDF | PyMuPDF | 2.2 | AGPL-3.0 (ou licence commerciale Artifex) | Non exigé |
| OCR | OCR local, outil non fixé | Tesseract (fra, tessdata_fast) ou **EasyOCR (fr) : retenu** | 5.4.0 / 1.7.2 | Apache 2.0 / Apache 2.0 | **Oui** : `scripts/benchmark_ocr.py` |
| Embeddings texte | BGE-M3 ou équivalent | BGE-M3 (`BAAI/bge-m3`, rév. `5617a9f6`) | dense 1024, FP16 | MIT | Non exigé (outil imposé) |
| Encodeur texte-image | CLIP multilingue, non fixé | M-CLIP ou **SigLIP multilingue : retenu** | voir § 3 | Apache 2.0 | **Oui** : `scripts/benchmark_encodeurs.py` |
| Base vectorielle | Qdrant | Qdrant (serveur) + qdrant-client | 1.20.3 / 1.20.1 | Apache 2.0 | Non exigé |
| Métadonnées | PostgreSQL | PostgreSQL | 16.4 (alpine) | PostgreSQL License | Non exigé |
| Fichiers | MinIO | MinIO (image Chainguard, voir § 4) | RELEASE.2026-12-10 | AGPL-3.0 | Non exigé (outil conservé) |
| API | FastAPI | FastAPI + Uvicorn | 0.167.0 / 0.56.0 | MIT / BSD-3 | Non exigé |
| Interface | Streamlit | Streamlit | 1.68.0 | Apache 2.0 | Non exigé |
| Déploiement | Docker Compose | Docker Compose (Docker Desktop 29.10) | — | Apache 2.0 (moteur) | Non exigé |

Aucun outil imposé n'a été remplacé. Les deux benchmarks exigés portent sur les composants que le
cahier des charges ne fixe pas (OCR et encodeur texte-image). Les résultats sont dans
`eval/benchmark_outils.csv`.

## 2. Environnement matériel et logiciel

| Élément | Valeur |
|---|---|
| Poste | PC portable, Windows 11, Intel Core i7-13650HX, 16 Go de RAM |
| GPU | NVIDIA GeForce RTX 4060 Laptop, 8 Go de VRAM (pilote 596.49) |
| Python | 3.11.9, environnement virtuel `.venv/` (non versionné) |
| PyTorch | 2.14.1 + CUDA 12.6 (`--index-url https://download.pytorch.org/whl/cu126`) |
| Tesseract | 5.4.0 (installeur UB Mannheim, `winget install UB-Mannheim.TesseractOCR`) ; modèle `fra.traineddata` de `tesseract-ocr/tessdata_fast` placé dans `.cache/tessdata/` |
| Docker | Docker Desktop, Docker 29.10.1 |

Charge GPU de la semaine 2 : BGE-M3 en FP16 (environ 1,1 Go de poids) et un encodeur CLIP
(moins de 1 Go). Tout tient dans 8 Go de VRAM. Le modèle vision-langage arrive en semaine 3.

## 3. Modèles (révisions figées)

| Rôle | Dépôt Hugging Face | Révision | Dimension | Licence (fiche du modèle) |
|---|---|---|---|---|
| Texte | `BAAI/bge-m3` | `5617a9f61b028005a4858fdac845db406aefb181` | 1024 | MIT |
| Image, candidat A (encodeur image) | `sentence-transformers/clip-ViT-B-32` | `327ab6726d33c0e22f920c83f2ff9e4bd38ca37f` | 512 | Non déclarée sur la fiche. Le dépôt d'origine OpenAI CLIP est sous MIT (à vérifier) |
| Image, candidat A (encodeur texte) | `sentence-transformers/clip-ViT-B-32-multilingual-v1` | `58edf8cada9e398793dca955574a48cbb7f18be2` | 512 | Apache 2.0 |
| Image, candidat B | `google/siglip-base-patch16-256-multilingual` | `8952a4eafcde3cb7ab46b1dd629b33f8784ca9c6` | 768 | Apache 2.0 |
| Écarté d'office | `jinaai/jina-clip-v2` | — | — | **CC BY-NC 4.0** (usage non commercial) |

Les modèles sont téléchargés au premier lancement dans `.cache/huggingface/` (non versionné).

## 4. Points d'attention

- **MinIO.** Depuis fin 2025, les images officielles `minio/minio` ne sont plus téléchargeables
  (Docker Hub : dépôt introuvable ; quay.io : accès refusé, constaté le 2026-12-11). Nous utilisons
  l'image gratuite de Chainguard, compilée depuis les sources de MinIO, **figée par son empreinte
  (digest)**. L'outil imposé est conservé : seule la provenance de l'image change.
- **Ports.** Qdrant (sans mot de passe), PostgreSQL et MinIO n'écoutent que sur `127.0.0.1`. Utiliser cette
  adresse et non `localhost` : sous Windows, `localhost` essaie d'abord IPv6 et perd environ 2 s par requête.
- **Qdrant.** La version du serveur suit celle du client (1.20.x) pour éviter les incompatibilités
  d'API. La télémétrie est désactivée (`QDRANT__TELEMETRY_DISABLED`).
- **PyMuPDF** est sous licence AGPL-3.0, compatible avec un dépôt public de projet académique. Un
  usage commercial fermé demanderait une licence Artifex.
- **Secrets.** Les mots de passe de PostgreSQL et de MinIO sont lus dans `.env`, qui n'est pas
  versionné. `.env.example` n'en contient aucun.

## 5. Arborescence du code

```
src/config.py            chemins, lecture de .env, version d'index
src/acces/droits.py      utilisateurs et groupes, filtre Qdrant (C2), contrôle d'affichage (C3)
src/ingestion/           inventaire -> extraction PyMuPDF, OCR, découpage -> éléments
src/stockage/            MinIO (fichiers) et PostgreSQL (métadonnées), équivalents locaux pour les tests
src/indexation/          encodeurs (BGE-M3, M-CLIP, SigLIP) et collections Qdrant
src/recherche/moteur.py  recherche texte + image + photo, fusion RRF, top 5
src/api.py               FastAPI : POST /search, GET des images et des pages (403 si interdit)
app/streamlit_app.py     page de test
scripts/                 ingest.py, evaluer_recherche.py, benchmark_ocr.py, benchmark_encodeurs.py
tests/test_acces.py      tests automatiques du contrôle d'accès
```
