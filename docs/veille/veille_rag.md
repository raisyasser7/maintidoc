# Veille sur les bonnes pratiques RAG multimodal — MaintiDoc (livrable 2)

Équipe FARIH-RAIS · période de veille : semaine 2 (décembre 2026) · sources : `docs/veille/sources_veille.csv`

## 1. Méthode

**Questions posées.** Comment découper des manuels techniques structurés pour obtenir des citations exactes (page, figure) ? Une question en français peut-elle retrouver une figure ou une photo d'afficheur ? Où appliquer le contrôle d'accès pour qu'un document interdit ne sorte jamais ? Comment fusionner plusieurs listes de résultats ? Comment évaluer une première version de la recherche ?

**Outils.** Documentation officielle des outils retenus (Qdrant, Microsoft Azure AI Search), articles scientifiques sur arXiv, référentiel OWASP pour les applications LLM, et un assistant IA pour proposer des pistes. Chaque source retenue a été ouverte et ses passages utiles relevés ; une source proposée par l'assistant mais non vérifiée n'est pas comptée. La colonne `verifie_par` de `sources_veille.csv` indique le membre qui a relu la source.

**Critère de sélection.** Sources publiées ou mises à jour depuis 2023, sauf l'article fondateur de RRF [S3] (2009), conservé parce qu'il fixe la constante k = 60 que nous utilisons.

## 2. Fiches thématiques

### Fiche 1 — Découpage des documents

- **Problème.** Un passage trop long dilue le sens et rend la citation imprécise ; un passage trop court perd le contexte (« le seuil est de 8 °C » sans savoir de quel équipement il s'agit).
- **Approches courantes.** Blocs de taille fixe avec chevauchement ; découpage selon la structure (titres, tableaux, figures) ; enrichissement du passage par un contexte : Anthropic ajoute à chaque bloc un court contexte généré par un modèle avant l'indexation (*Contextual Embeddings*) et rapporte 35 % d'échecs de récupération en moins, 49 % en y ajoutant une recherche lexicale (*Contextual BM25*), 67 % avec en plus un reranker [S7]. BGE-M3 accepte jusqu'à 8 192 jetons [S4], la limite technique n'est donc pas la contrainte principale.
- **Avantages et limites.** La taille fixe est simple mais coupe les tableaux et les procédures numérotées. La structure suit la logique du document mais dépend de la qualité d'extraction (mauvaise sur un scan). Le contexte généré par un LLM coûte un appel par bloc.
- **Retenu pour MaintiDoc.** Découpage par **section**, sans franchir une page (la citation reste exacte), fenêtres de ~180 mots avec 30 mots de chevauchement pour les sections longues ; **tableaux et figures isolés** grâce à leur légende numérotée (« Tableau 12.1 ») ; **en-tête contextuel sans LLM** : titre du document + titre de section préfixés au texte indexé, ce qui distingue « HA » d'une chambre froide de « HA » d'une CTA.

### Fiche 2 — Recherche hybride et fusion des résultats

- **Problème.** La recherche dense capte le sens mais rate parfois les correspondances exactes (codes « E1 », « dEF », références) ; plusieurs index (texte, image, photo) produisent des listes aux scores incomparables.
- **Approches courantes.** Combiner une recherche lexicale (BM25 ou vecteurs creux) et dense [S7] ; BGE-M3 produit à la fois des vecteurs denses, creux et multi-vecteurs [S4]. Fusion par rang plutôt que par score : **Reciprocal Rank Fusion**, score = Σ 1/(k + rang), avec k = 60 fixé par les auteurs [S3] ; Qdrant propose RRF et DBSF nativement [S2].
- **Avantages et limites.** RRF est sans paramètre appris et robuste à des échelles de scores différentes ; il ignore l'écart de confiance entre deux rangs. L'hybride lexical ajoute un index et un réglage.
- **Retenu pour MaintiDoc.** **RRF pondérée (k = 60)** pour fusionner texte, image-par-question et image-par-photo (appliqué) : poids 1 pour la liste texte, 0,5 pour la liste photo, 0 pour la liste question → image. À poids égaux, notre évaluation montre que les listes image font remonter des photos et faces avant de régulateurs devant les bonnes pages (Recall@5 et MRR@10 en baisse) ; la pondération par liste est une option documentée de Qdrant [S2]. Poids choisis sur nos 18 questions : risque de surapprentissage, à revalider sur un jeu distinct en semaine 5. **Hybride lexical reporté en semaine 5** : à évaluer précisément sur les questions de codes d'alarme, où il devrait aider.

### Fiche 3 — Recherche multimodale

- **Problème.** Une partie de l'information est dans les figures (face avant d'un régulateur, schémas) et dans les photos de terrain.
- **Approches courantes.** (a) Encodeur texte-image de type CLIP : images et questions dans le même espace ; SigLIP remplace la perte softmax par une perte sigmoïde par paire et se comporte mieux aux petits lots [S6]. (b) Description des images par un VLM, puis indexation textuelle. (c) Recherche directe sur l'image de la page : ColPali encode les pages avec un modèle vision-langage et évite une extraction « longue et fragile » [S5].
- **Avantages et limites.** (a) léger, mais lit mal le texte fin (codes sur un afficheur 7 segments). (b) précis mais coûteux (un appel VLM par image) et sujet aux hallucinations. (c) très bon sur les pages riches, mais index multi-vecteurs lourd et modèle de 3 milliards de paramètres, difficile sur notre GPU de 8 Go avec le VLM de la semaine 3.
- **Retenu pour MaintiDoc.** (a) avec **benchmark de deux encodeurs multilingues** (M-CLIP, SigLIP multilingue) : **SigLIP retenu** (18 requêtes sur 26 avec la bonne figure dans le top 5, contre 15 pour M-CLIP) ; figures découpées et pages scannées indexées comme images. (b) reportée (semaine 3, avec Qwen2.5-VL). (c) écartée pour ce livrable (mémoire GPU).

### Fiche 4 — Métadonnées et contrôle d'accès

- **Problème.** Dans un RAG, une fuite survient dès qu'un passage interdit entre dans le contexte ou s'affiche, même brièvement.
- **Approches courantes.** OWASP recommande des magasins de vecteurs « *permission-aware* » et un cloisonnement logique strict entre groupes d'utilisateurs [S8]. Le *security trimming* inscrit les identités autorisées dans un champ de l'index et ajoute un filtre à **chaque** requête ; l'application doit authentifier, appliquer le filtre et empêcher les contournements [S9]. Qdrant filtre pendant la recherche sur la charge utile (`match any`), et recommande un index de charge utile sur les champs filtrés [S1].
- **Avantages et limites.** Le filtre dans la requête évite le post-filtrage (qui renvoie moins de k résultats et peut fuir via les scores ou les miniatures) ; il suppose des métadonnées justes : l'inventaire devient une donnée de sécurité.
- **Retenu pour MaintiDoc.** `groupes_acces` copié de l'inventaire sur chaque point, **indexé** et filtré dans la requête Qdrant (C2) ; contrôle répété à l'ouverture d'une page ou d'une image (C3, HTTP 403) ; refus par défaut d'un utilisateur inconnu ; tests automatiques. Le document piégé est indexé comme **donnée**, réservé aux responsables.

### Fiche 5 — Évaluation

- **Problème.** Savoir si la recherche retrouve les bons éléments avant de brancher la génération, et comparer des réglages.
- **Approches courantes.** Mesures de recherche sur un jeu annoté : Recall@k, MRR, nDCG ; pour la réponse générée, mesures de fidélité et de pertinence du contexte, éventuellement sans annotation humaine (Ragas [S10]). Les revues sur le RAG distinguent l'évaluation du récupérateur et celle du générateur [S11].
- **Avantages et limites.** Recall@5 et MRR@10 sont simples et reproductibles mais exigent des réponses attendues annotées ; les métriques sans référence dépendent d'un LLM juge.
- **Retenu pour MaintiDoc.** 20 questions annotées (document + page), dont photos, cas ambigus, contradictoires et d'accès ; Recall@5 et MRR@10 par script, pour « texte seul » et « texte + images ». Ragas et nDCG@5 : semaine 5.

## 3. Tableau de synthèse

| Bonne pratique | Sources | Décision | Justification pour MaintiDoc |
|---|---|---|---|
| Découper selon la structure (sections, tableaux, figures), sans franchir une page | [S7] [S11] | Appliquée (`src/ingestion/extraction.py`) | Manuels organisés en sections et éléments numérotés ; citation à la page exacte |
| En-tête contextuel ajouté au texte indexé | [S7] | Appliquée (sans LLM : titre du document + section) | Distingue les codes homonymes des deux familles sans coût d'inférence |
| Filtrer les droits dans la requête vectorielle, champ indexé | [S1] [S8] [S9] | Appliquée (`src/acces/droits.py`, `index_qdrant.py`) | Aucun élément interdit ne peut entrer dans les candidats |
| Contrôler aussi l'ouverture des pages et images | [S8] [S9] | Appliquée (`src/api.py`, 403) | Une miniature est une fuite au même titre qu'un extrait |
| Fusionner les listes par RRF pondérée (k = 60 ; texte 1, photo 0,5, question → image 0) | [S2] [S3] | Appliquée (`src/recherche/moteur.py`) | Scores texte et image non comparables ; poids égaux dégradent le classement |
| Encodeur texte-image multilingue choisi par benchmark | [S6] | Appliquée (`scripts/benchmark_encodeurs.py`) | Questions en français ; licence et VRAM comptent |
| Recherche hybride lexicale + dense | [S4] [S7] | Reportée (semaine 5) | Utile pour les codes d'alarme exacts ; à mesurer |
| Reclassement (reranker) | [S7] [S11] | Reportée (semaine 5, reranker adapté du cahier des charges) | Hors périmètre du livrable 2 |
| Recherche sur l'image de la page (ColPali) | [S5] | Écartée pour l'instant | 8 Go de VRAM partagés avec le VLM ; figures déjà isolées |
| Évaluer la récupération séparément de la génération | [S10] [S11] | Appliquée (Recall@5, MRR@10) ; Ragas reporté (semaine 5) | La génération n'existe pas encore |

## 4. Sources

Voir `docs/veille/sources_veille.csv` (titre exact, auteur, type, date, URL, thèmes, date de consultation).

- [S1] Qdrant, *Filtering*, documentation. https://qdrant.tech/documentation/concepts/filtering/
- [S2] Qdrant, *Hybrid Queries*, documentation. https://qdrant.tech/documentation/concepts/hybrid-queries/
- [S3] Cormack, Clarke, Büttcher, *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods*, SIGIR 2009. https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
- [S4] Chen et al., *M3-Embedding*, arXiv:2402.03216, 2024. https://arxiv.org/abs/2402.03216
- [S5] Faysse et al., *ColPali*, arXiv:2407.01449, 2024. https://arxiv.org/abs/2407.01449
- [S6] Zhai et al., *Sigmoid Loss for Language Image Pre-Training*, arXiv:2303.15343, 2023. https://arxiv.org/abs/2303.15343
- [S7] Anthropic, *Introducing Contextual Retrieval*, 2024. https://www.anthropic.com/news/contextual-retrieval
- [S8] OWASP GenAI Security Project, *LLM08:2025 Vector and Embedding Weaknesses*, 2025. https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/
- [S9] Microsoft Learn, *Security filters for trimming results in Azure AI Search*. https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search
- [S10] Es et al., *Ragas: Automated Evaluation of Retrieval Augmented Generation*, arXiv:2309.15217, 2023. https://arxiv.org/abs/2309.15217
- [S11] Gao et al., *Retrieval-Augmented Generation for Large Language Models: A Survey*, arXiv:2312.10997, 2023. https://arxiv.org/abs/2312.10997
