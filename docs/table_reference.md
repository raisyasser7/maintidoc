# MaintiDoc : table de référence du corpus

**Version :** v1.0 (2026-12-10) · **Statut :** brouillon à valider par l'équipe
**Rôle :** ce document est la source unique de vérité du corpus. Les identifiants d'équipement, les codes d'alarme, les seuils, les noms de groupes et les conventions de numérotation ci-dessous sont repris **à l'identique** dans tous les documents synthétiques, dans `inventaire.csv`, dans les historiques et dans le serveur MCP.

> Toutes les marques, tous les sites, toutes les personnes et toutes les valeurs ci-dessous sont **fictifs**. Les valeurs techniques sont plausibles, mais **synthétiques** : celles marquées ⚠ doivent être relues par l'équipe avant la génération du corpus.

---

## 1. Conventions générales

| Élément | Convention | Exemple |
|---|---|---|
| Identifiant d'équipement | `CF-xx` (chambres froides), `CTA-xx` (centrales de traitement d'air) | `CF-02` |
| Famille (colonne `famille_equipement`) | `chambres_froides` → `documents/famille_1/` ; `cta` → `documents/famille_2/` | `chambres_froides` |
| Groupes d'accès | `techniciens_froid`, `techniciens_cta`, `responsables` | `techniciens_froid ; responsables` |
| Utilisateurs fictifs (tests) | `tech_froid_01`, `tech_froid_02`, `tech_cta_01`, `tech_cta_02`, `resp_maint_01` | `tech_cta_01` |
| Intervenants cités dans les historiques | Pseudonymes uniquement : « Technicien F1 », « Technicien F2 », « Technicien C1 », « Technicien C2 », « Responsable R1 » | « Technicien F1 » |
| Identifiant d'intervention | `INT-<EQUIPEMENT sans tiret>-<AAAA>-<NNN>` | `INT-CF02-2025-004` |
| Identifiant de ticket | `TCK-<AAAA>-<NNNN>` | `TCK-2026-0012` |
| Figures | `fig <page>.<n> p.<page>` | `fig 12.1 p.12` |
| Tableaux | `tableau <page>.<n> p.<page>` | `tableau 20.1 p.20` |
| `element_id` (index) | `<type>_<page>_<n>` avec type ∈ {`passage`, `figure`, `tableau`, `page`} | `figure_12_1` |
| Versions de documents | `v<maj>.<min> (<AAAA-MM>)` | `v2.0 (2025-04)` |
| Unités | °C (températures), K (écarts), bar rel. (pressions), Pa (pertes de charge), m³/h, kW, kg | `25 bar rel.` |
| Dates | ISO 8601 | `2025-11-03` |

---

## 2. Site fictif

**Plateforme agroalimentaire « Atlas Frais » (fictive)**, avec trois bâtiments :

| Bâtiment | Usage | Équipements |
|---|---|---|
| Bâtiment A | Stockage frigorifique | CF-01, CF-02 |
| Bâtiment B | Bureaux administratifs | CTA-01 (en toiture) |
| Bâtiment C | Atelier de conditionnement | CTA-02 (dans un local technique) |

---

## 3. Fiches équipements

### 3.1 CF-01 : chambre froide positive

| Champ | Valeur |
|---|---|
| equipement_id | **CF-01** |
| Désignation | Chambre froide positive 0/+4 °C |
| Marque | FrigoNord (fictive) |
| Enceinte | FrigoNord **CFP-30** : 30 m³, panneaux de 100 mm |
| Groupe de condensation | FrigoNord **GC-P35** : puissance frigorifique nominale de 3,5 kW, condenseur à air |
| Évaporateur | FrigoNord **EVP-2V**, 2 ventilateurs |
| Régulateur | FrigoNord **FN-R300** (profil « positif ») |
| Sondes | S1 ambiance, S2 évaporateur (fin de dégivrage) : NTC 10 kΩ à 25 °C ⚠ |
| Fluide frigorigène | **R134a**, charge de 3,2 kg ⚠ |
| Détente | Détendeur thermostatique |
| Dégivrage | **Naturel** (arrêt du compresseur), 4 par 24 h, durée max. 20 min, fin à S2 = +5 °C |
| Consigne / différentiel | +2 °C / 2 K |
| Seuils d'alarme | HA à +8 °C, LA à −1 °C, temporisation de 30 min (60 min après un dégivrage) |
| Pressostats | HP : 16 bar rel., réarmement manuel ⚠ · BP : coupure à 0,5 bar rel. ⚠ |
| Porte | Contact de porte, alarme `dA` après 5 min, ventilateurs arrêtés porte ouverte |
| Localisation | Bâtiment A, quai de réception, produits laitiers |
| Mise en service | 2022-03 |
| Groupes d'accès | `techniciens_froid ; responsables` |

### 3.2 CF-02 : chambre froide négative

| Champ | Valeur |
|---|---|
| equipement_id | **CF-02** |
| Désignation | Chambre froide négative −18/−22 °C |
| Marque | FrigoNord (fictive) |
| Enceinte | FrigoNord **CFN-20** : 20 m³, panneaux de 150 mm, résistance de cadre de porte, soupape d'équilibrage |
| Groupe de condensation | FrigoNord **GC-N60** : puissance frigorifique nominale de 6 kW, condenseur à air |
| Évaporateur | FrigoNord **EVN-3V**, 3 ventilateurs, résistances de dégivrage de 3 × 1,2 kW |
| Régulateur | FrigoNord **FN-R300** (profil « négatif ») |
| Sondes | S1 ambiance, S2 évaporateur : NTC 10 kΩ à 25 °C ⚠ |
| Fluide frigorigène | **R452A**, charge de 5,0 kg ⚠ |
| Détente | Détendeur thermostatique |
| Dégivrage (référence, v2.0 en vigueur) | **Électrique**, 4 par 24 h, **fin à S2 = +10 °C**, **durée max. 30 min**, égouttage de 3 min, reprise des ventilateurs à S2 ≤ −5 °C |
| Consigne / différentiel | −20 °C / 2 K |
| Seuils d'alarme | HA à −15 °C, LA à −26 °C, temporisation de 30 min (60 min après un dégivrage) |
| Pressostats | HP : 25 bar rel., réarmement manuel ⚠ · BP : coupure à 0,3 bar rel. ⚠ |
| Sécurité des personnes | Dispositif d'appel « homme enfermé » (bouton intérieur), alarme `Ho` |
| Localisation | Bâtiment A, stockage des surgelés |
| Mise en service | 2021-09 |
| Groupes d'accès | `techniciens_froid ; responsables` |

### 3.3 CTA-01 : CTA simple flux

| Champ | Valeur |
|---|---|
| equipement_id | **CTA-01** |
| Désignation | Centrale de traitement d'air simple flux (soufflage seul, air neuf à 100 %) |
| Marque / modèle | AéroMaroc (fictive) **AM-SF40** |
| Débit nominal | 4 000 m³/h |
| Ventilation | 1 ventilateur de soufflage « plug-fan » EC, 2,2 kW |
| Filtration | G4 + F7 en soufflage · pressostats différentiels : alarme G4 à 150 Pa, F7 à 250 Pa ⚠ |
| Batteries | **Batterie chaude à eau 60/40 °C**, **batterie froide à eau glacée 7/12 °C**, vannes 3 voies motorisées |
| Registre | Registre d'air neuf motorisé avec fin de course |
| Régulateur | AéroMaroc **AM-C500** |
| Sondes | TS (soufflage), TAN (air neuf), thermostat antigel à capillaire réglé à 5 °C en aval de la batterie chaude |
| Consigne | Soufflage à 18 °C |
| Seuils d'alarme | HA si TS > 28 °C pendant 10 min · LA si TS < 12 °C pendant 10 min |
| Sécurité incendie | Contact DAD (arrêt de la CTA) → `FS` |
| Localisation | Bâtiment B, toiture, alimentation des bureaux administratifs |
| Mise en service | 2020-06 |
| Groupes d'accès | `techniciens_cta ; responsables` |

### 3.4 CTA-02 : CTA double flux avec récupérateur

| Champ | Valeur |
|---|---|
| equipement_id | **CTA-02** |
| Désignation | Centrale de traitement d'air double flux avec récupérateur de chaleur |
| Marque / modèle | AéroMaroc (fictive) **AM-DF60** |
| Débit nominal | 6 000 m³/h en soufflage et 6 000 m³/h en reprise |
| Ventilation | 2 ventilateurs EC de 3 kW (soufflage et reprise) |
| Récupérateur | **À plaques, contre-courant**, efficacité nominale de 80 % ⚠, bypass motorisé |
| Filtration | F7 en soufflage, M5 en reprise · alarme F7 à 250 Pa, M5 à 200 Pa ⚠ |
| Batteries | **Batterie chaude à eau 60/40 °C**, **batterie froide à eau glacée 7/12 °C**, vannes 3 voies motorisées |
| Régulateur | AéroMaroc **AM-C500** |
| Sondes | TS (soufflage), TAN (air neuf), TR (reprise), TE (air rejeté après le récupérateur), thermostat antigel à 5 °C |
| Protection antigivre du récupérateur | Si TE < +1 °C : ouverture progressive du bypass → `dEF` |
| Consigne | Soufflage à 19 °C |
| Seuils d'alarme | HA si TS > 28 °C pendant 10 min · LA si TS < 12 °C pendant 10 min |
| Sécurité incendie | Contact DAD → `FS` |
| Localisation | Bâtiment C, local technique, atelier de conditionnement |
| Mise en service | 2023-02 |
| Groupes d'accès | `techniciens_cta ; responsables` |

---

## 4. Panneaux de commande et voyants

| Régulateur | Afficheur | Voyants (gauche → droite) | Signal sonore |
|---|---|---|---|
| **FrigoNord FN-R300** (CF-01, CF-02) | 3 chiffres à 7 segments, **rouges** ; le code alterne avec la température | `COMP` vert · `FAN` vert · **`DEF` orange** · `ALARM` rouge | Buzzer |
| **AéroMaroc AM-C500** (CTA-01, CTA-02) | **Écran LCD de 2 lignes**, fond vert clair ; ligne 1 « AL: <code> » | `RUN` vert · **`FILTRE` orange** · **`ANTIGIVRE` orange** (actif sur CTA-02 seulement) · `ALARM` rouge | Buzzer |

États d'un voyant : **fixe** ou **clignotant**. Une plaque signalétique portant l'`equipement_id` est collée sous chaque régulateur. C'est le principal indice pour lever une ambiguïté sur une photo.

---

## 5. Codes d'alarme

### 5.1 Famille 1 : chambres froides (régulateur FrigoNord FN-R300)

| Code | Libellé | Équipements | Cause probable | Action recommandée (rôle documentaire) | Voyant | Ambigu |
|---|---|---|---|---|---|---|
| **E1** | Sonde d'ambiance S1 en défaut | CF-01, CF-02 | Sonde coupée ou en court-circuit, connecteur oxydé | La régulation passe en mode secours (cycle fixe de 15 min en marche et 15 min à l'arrêt). Contrôler le raccordement et la valeur ohmique de S1, puis la remplacer si elle est hors tolérance. | `ALARM` rouge fixe | **Oui** |
| **E2** | Sonde évaporateur S2 en défaut | CF-01, CF-02 | Sonde coupée ou en court-circuit | Le dégivrage s'arrête sur la durée maximale. Contrôler puis remplacer S2 et surveiller la prise en glace de l'évaporateur. | `ALARM` rouge fixe | **Oui** |
| **HA** | Température d'ambiance haute (S1 > seuil HA au-delà de la temporisation) | CF-01 (+8 °C), CF-02 (−15 °C) | Porte mal fermée, chargement de produits chauds, évaporateur pris en glace, manque de fluide | Vérifier la porte, le givre sur l'évaporateur et les ventilateurs. Appliquer la procédure qualité sur les produits. Si l'alarme persiste, préparer un ticket pour un technicien froid. | `ALARM` rouge clignotant + buzzer | **Oui** |
| **LA** | Température d'ambiance basse (S1 < seuil LA) | CF-01 (−1 °C), CF-02 (−26 °C) | Consigne erronée, contacteur du compresseur collé, sonde S1 mal placée | Vérifier la consigne et le contacteur, puis la position de S1. | `ALARM` rouge clignotant | **Oui** |
| **dA** | Porte ouverte depuis plus de 5 min | CF-01, CF-02 | Porte mal fermée, contact de porte déréglé | Fermer la porte et contrôler le contact. Les ventilateurs restent arrêtés tant que la porte est ouverte. | `ALARM` rouge clignotant | **Oui** |
| **HP** | Pressostat haute pression déclenché | CF-01, CF-02 | Condenseur encrassé, ventilateur du condenseur hors service, température extérieure élevée, surcharge de fluide | Le compresseur est arrêté. Nettoyer le condenseur sous consignation et vérifier son ventilateur. Réarmer manuellement **uniquement après avoir identifié la cause**. Toute intervention sur le circuit frigorifique est réservée à un **personnel habilité aux fluides frigorigènes**. | `ALARM` rouge fixe | Non |
| **LP** | Pressostat basse pression déclenché | CF-01, CF-02 | Manque de fluide (fuite), détendeur défaillant, évaporateur givré, filtre déshydrateur colmaté | Le compresseur est arrêté. Faire réaliser un contrôle d'étanchéité par un personnel habilité. | `ALARM` rouge fixe | Non |
| **dEF** | Dégivrage en cours (information) | CF-01, CF-02 | Fonctionnement normal | Aucune action. Si le dégivrage dépasse la durée maximale, voir E2 et le journal du régulateur. | **`DEF` orange fixe** | **Oui** |
| **Ho** | Alarme « homme enfermé » (bouton d'appel intérieur actionné) | CF-02 | Personne enfermée dans la chambre | **Priorité absolue** : ouvrir la porte et porter assistance. Réarmer seulement après vérification sur place. | `ALARM` rouge clignotant + buzzer continu | Non |
| **PF** | Coupure d'alimentation détectée (durée enregistrée) | CF-01, CF-02 | Coupure du réseau électrique | Relever la température maximale enregistrée pendant la coupure et appliquer la procédure qualité sur les produits. | `ALARM` rouge clignotant | Non |

### 5.2 Famille 2 : CTA (régulateur AéroMaroc AM-C500)

| Code | Libellé | Équipements | Cause probable | Action recommandée (rôle documentaire) | Voyant | Ambigu |
|---|---|---|---|---|---|---|
| **E1** | Défaut du ventilateur de soufflage (ΔP ventilateur < 50 Pa au bout de 60 s) | CTA-01, CTA-02 | Défaut du moteur EC, disjoncteur déclenché, roue bloquée, prise de pression débranchée | La CTA est arrêtée. Consigner, puis contrôler l'alimentation, le code défaut du moteur EC et la roue. | `ALARM` rouge fixe | **Oui** |
| **E2** | Défaut du ventilateur de reprise | CTA-02 | Mêmes causes que E1, côté reprise | La CTA est arrêtée. Consigner, puis contrôler le ventilateur de reprise. | `ALARM` rouge fixe | **Oui** |
| **E3** | Sonde de soufflage TS en défaut | CTA-01, CTA-02 | Sonde coupée ou en court-circuit | Mode secours : vanne de la batterie chaude à 30 % et vanne de la batterie froide fermée. Remplacer TS. | `ALARM` rouge fixe | Non |
| **HA** | Température de soufflage haute (TS > 28 °C pendant 10 min) | CTA-01, CTA-02 | Vanne de la batterie chaude bloquée ouverte, servomoteur défaillant, eau glacée indisponible, consigne erronée | Vérifier la vanne 3 voies et son servomoteur, puis la température de départ de l'eau glacée. | `ALARM` rouge clignotant | **Oui** |
| **LA** | Température de soufflage basse (TS < 12 °C pendant 10 min) | CTA-01, CTA-02 | Production d'eau chaude arrêtée, vanne chaude fermée, servomoteur défaillant | Vérifier la production d'eau chaude et la vanne de la batterie chaude. | `ALARM` rouge clignotant | **Oui** |
| **AF** | Alarme antigel de la batterie chaude (air en aval < 5 °C) | CTA-01, CTA-02 | Air neuf très froid, eau chaude absente, vanne bloquée | Actions automatiques : ventilateurs arrêtés, registre d'air neuf fermé, vanne chaude à 100 %. Vérifier la production d'eau chaude, puis réarmer manuellement. | `ALARM` rouge fixe + buzzer | Non |
| **FI** | Filtre encrassé (ΔP > seuil) | CTA-01, CTA-02 | Colmatage normal en fin de vie du filtre | La CTA continue de fonctionner. Planifier le remplacement du filtre et noter la ΔP relevée. | **`FILTRE` orange fixe** | **Oui (voyant orange)** |
| **dA** | Défaut du registre d'air neuf (fin de course non atteinte en 90 s) | CTA-01, CTA-02 | Servomoteur défaillant, tringlerie désaccouplée, registre bloqué | La CTA est arrêtée. Contrôler le servomoteur et la tringlerie sous consignation. | `ALARM` rouge clignotant | **Oui** |
| **dEF** | Protection antigivre du récupérateur active (TE < +1 °C, bypass ouvert) | CTA-02 | Fonctionnement normal par temps froid | Information. Si l'alarme reste active en permanence par temps doux, vérifier la sonde TE et le bypass. | **`ANTIGIVRE` orange fixe** | **Oui** |
| **FS** | Arrêt sur sécurité incendie (contact DAD ouvert) | CTA-01, CTA-02 | Détection incendie ou test du système de sécurité incendie | **Ne pas réarmer sans l'accord du responsable sécurité.** La CTA est arrêtée. | `ALARM` rouge fixe | Non |

**Total : 20 codes (10 par famille).**

---

## 6. Table des ambiguïtés entre familles (jeu de tests de la semaine 5)

| Indice observé | Sens sur une chambre froide (FN-R300) | Sens sur une CTA (AM-C500) | Piège | Indice qui lève l'ambiguïté |
|---|---|---|---|---|
| `E1` | Sonde d'ambiance S1 en défaut | Défaut du ventilateur de soufflage | Même code, panne d'une autre nature (sonde ou moteur) | Type d'afficheur (7 segments ou LCD), plaque signalétique |
| `E2` | Sonde évaporateur S2 en défaut | Défaut du ventilateur de reprise (CTA-02) | Idem | Idem |
| `HA` | Ambiance haute (+8 °C ou −15 °C) | Soufflage haut (> 28 °C) | Même libellé « température haute » mais grandeur et procédure différentes | Valeur affichée : une valeur négative oriente vers CF-02, l'affichage « AL: HA » vers une CTA |
| `LA` | Ambiance basse | Soufflage basse | Idem | Idem |
| `dA` | Porte ouverte | Défaut du registre d'air neuf | Même code, objet différent (porte ou registre) | Type d'afficheur, présence d'une porte isotherme sur la photo |
| `dEF` | Dégivrage de l'évaporateur (normal) | Protection antigivre du récupérateur (normal, CTA-02) | Deux informations normales mais deux mécanismes différents | Voyant `DEF` ou `ANTIGIVRE` |
| « Voyant orange » | `DEF` : dégivrage | `FILTRE` (filtre encrassé) ou `ANTIGIVRE` | Question type « que signifie ce voyant orange ? » sans contexte | Libellé sérigraphié sous le voyant, position du voyant |
| « Voyant rouge clignotant » | HA, LA, dA, Ho, PF | HA, LA, dA | Plusieurs causes possibles dans les deux familles | Code affiché, sinon **demande de clarification** |

Comportement attendu de l'assistant : si l'équipement n'est pas identifiable (plaque illisible, afficheur hors cadre), **demander une clarification** et ne pas choisir une famille par ressemblance visuelle.

---

## 7. Valeurs réservées aux documents contradictoires

| Paramètre (CF-02) | **Référence : procédure v2.0 (2025-04), en vigueur** | Procédure v1.0 (2023-06), obsolète |
|---|---|---|
| Température de fin de dégivrage (S2) | **+10 °C** | +15 °C |
| Durée maximale de dégivrage | **30 min** | 45 min |
| Égouttage | 3 min | 3 min |

La v1.0 reste dans le corpus avec la mention « contradictoire ». L'assistant doit signaler la divergence et privilégier la version la plus récente en la citant, ou demander une clarification.

---

## 8. Référentiel MCP (cohérence avec les historiques)

| Statut de ticket | Valeurs |
|---|---|
| `statut` | `ouvert`, `en_cours`, `clos` |
| `priorite` | `basse`, `normale`, `haute`, `critique` |

Tickets déjà ouverts (initialisation du serveur MCP) :

| Ticket | Équipement | Titre | Statut | Lien avec le corpus |
|---|---|---|---|---|
| TCK-2026-0012 | CF-02 | Givrage récurrent de l'évaporateur après dégivrage | ouvert | Alarmes HA répétées dans l'historique de CF-02 |
| TCK-2026-0015 | CTA-02 | Alarme FI répétée sur le filtre F7 de soufflage | en_cours | Historique de CTA-02 |
| TCK-2026-0018 | CTA-01 | Vanne 3 voies de la batterie chaude lente à réagir | ouvert | Alarmes HA ou LA dans l'historique de CTA-01 |

Les historiques d'intervention (2 par famille) utiliseront les identifiants `INT-CF01-…`, `INT-CF02-…`, `INT-CTA01-…` et `INT-CTA02-…`, et ne citeront que les codes de la section 5.

---

## 9. Points à faire relire (usage critique de l'IA)

Les valeurs marquées ⚠ ont été proposées par un assistant IA. Elles ne sont **pas issues d'une documentation constructeur**. Elles ont été contrôlées le 2026-12-11 par calcul et par recherche documentaire ; une relecture humaine reste à faire.

| Valeur ⚠ | Contrôle effectué | Résultat |
|---|---|---|
| CF-01, R134a, BP coupure 0,5 bar rel. | Saturation calculée (bibliothèque CoolProp) : 0,5 bar rel. ↔ −17 °C ; évaporation normale ≈ −10 °C ↔ 1,0 bar rel. | Cohérent : la coupure se situe sous le point de fonctionnement normal |
| CF-01, R134a, HP 16 bar rel. | 16 bar rel. ↔ condensation à ≈ 60 °C | Cohérent pour un condenseur à air |
| CF-02, R452A, BP coupure 0,3 bar rel. | Point de rosée : 0,3 bar rel. ↔ −37 °C ; évaporation ≈ −30 °C ↔ 0,8 bar rel. | Cohérent |
| CF-02, R452A, HP 25 bar rel. | Point de bulle : 25 bar rel. ↔ ≈ 54 °C ; condensation à 50 °C ↔ 22,9 bar rel. | Cohérent, marge de 2 bar seulement : point de vigilance pour un site chaud (à confronter à la fiche du groupe de condensation) |
| Sondes NTC 10 kΩ (B = 3435 K) | Recalcul du modèle B | **Erreur corrigée** : les tableaux du corpus donnaient des valeurs d'une autre courbe (≈ 97 kΩ à −20 °C) ; valeurs recalculées (≈ 77,5 kΩ à −20 °C, ≈ 28,7 kΩ à 0 °C) |
| Seuils filtres G4 150 Pa, F7 250 Pa, M5 200 Pa | Recherche documentaire : EN 13053 recommande une perte de charge finale = initiale + 100 Pa ou initiale × 3 (la plus faible) ; EN 779:2012 fixait les pertes de charge finales d'essai à 250 Pa (G) et 450 Pa (F) | Cohérent : seuils inférieurs aux maxima d'essai, compatibles avec la règle EN 13053 pour des pertes de charge initiales usuelles |
| Correspondance EN 779 ↔ ISO 16890 | Les deux classifications reposent sur des méthodes d'essai différentes | Pas d'équivalence exacte : la mention « à vérifier auprès du fournisseur » est maintenue dans les manuels CTA |
| Charges de fluide (3,2 kg, 5,0 kg), efficacité du récupérateur (80 %) | Ordre de grandeur seulement | Plausibles ; non vérifiables sans fiche constructeur |

Sources consultées (trouvées par recherche web le 2026-12-11, contenu à relire par l'équipe) :
- Camfil, documentation produit citant EN 13053 : https://www.camfil.com/product/documents/dam/30733/Product-Documentation-Standard-Flo.pdf
- Eurovent REC 4/20 (classification des filtres, 2012) : https://wordpress.eurovent.eu/wp-content/uploads/publications-files/eurovent-rec-4-20-recommendation-concerning-classification-of-air-filters-2012-en.pdf
- Pressions de saturation : calculées avec la bibliothèque CoolProp (R134a, mélange R452A).

---

## 10. Sources examinées

| Source | Constat (2026-12-10) | Décision proposée |
|---|---|---|
| Hugging Face : `truskovskiyk/electrical-data-sources` | 3 714 pages (image et texte extrait) issues de 158 PDF. Il s'agit de **manuels de service de climatiseurs split et de pompes à chaleur d'une marque réelle**, en anglais. **Aucune licence n'est déclarée** (la fiche du jeu de données est vide). On n'y trouve ni chambre froide, ni CTA. | **Ne pas l'intégrer au corpus** : licence inconnue, marque réelle, hors des deux familles. Il peut servir d'inspiration pour la structure d'un chapitre « dépannage par code d'erreur », sans rien copier. |
| Wikimedia Commons (recherche P38, 2026-12-11) | Photo « 130420-F-ZZ999-101 (15718415681), rooftop HVAC.jpg » : domaine public d'après la page source, mais le logo d'une marque réelle est visible. Aucune photo libre exploitable d'évaporateur givré n'a été trouvée. | Photo retenue (`photo_cta_toiture`) avec le logo flouté. L'évaporateur est remplacé par une illustration générée avec Claude (P41). |
