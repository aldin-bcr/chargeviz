# Notes d'exploration faites avec Claude (LLM)

> **Ce fichier n'est PAS le README du rendu.** Le brief impose un README écrit à la main.
> Ici : des faits, des chiffres et des options, pour t'aider à écrire le tien avec tes propres mots.
> Rédigé le 2026-12-06 vers 23:05. Ton chrono (noté dans `README.md`) a démarré à 22:25.
> Les chiffres viennent de petits scripts d'exploration (section 9). **Recalcule-les avec ton script final** avant de les citer.

Niveaux de confiance utilisés plus bas :
**[vérifié]** = fichier téléchargé et analysé. **[lu]** = métadonnées ou API consultées, fichier non analysé. **[à vérifier]** = déduction ou hypothèse.

---

## 1. Sources retenues

### 1.1 Département 35, jeu « Trafic routier » : source principale (lignes)

- Page : https://data.ille-et-vilaine.fr/dataset/trafic-routier
- Producteur : Direction de la Gestion des Routes Départementales. Licence : **Licence Ouverte 2.0** [vérifié : fiche xlsx + API]. Mise à jour annuelle, le fichier est remplacé à chaque publication. Dernière modification : 2025-06-01.
- Fichier : `trafic_routier_35_01-06-2025.geojson`, 7 131 189 octets.
  **Le nom contient la date**, donc l'URL change à chaque mise à jour. Pour retrouver l'URL courante par script, interroger l'API du portail (CKAN) :
  `https://data.ille-et-vilaine.fr/api/3/action/package_show?id=trafic-routier`
  puis prendre la ressource de format `GeoJSON` dans `result.resources[].url` [vérifié].
- URL de la version actuelle :
  `https://data.ille-et-vilaine.fr/dataset/6105d2e7-84dd-495b-b5de-7d33a4d374eb/resource/5a1acddd-4a72-4caf-9dcc-e70a04dfba56/download/trafic_routier_35_01-06-2025.geojson`

**Ce que contient le fichier [vérifié] :**

| Élément | Valeur |
|---|---|
| Objets | 1 022 tronçons : 662 `LineString` + 360 `MultiLineString` (2 à 9 parties) |
| Identifiant `IDENTIFIAN` | unique (aucun doublon) |
| Coordonnées | lon/lat plausibles pour l'Ille-et-Vilaine (lon -2,284 à -1,021, lat 47,634 à 48,707). **Aucun CRS déclaré** dans le fichier. Les champs `X_*`/`Y_*` sont en Lambert-93, pas la géométrie. |
| Longueur | environ **5 354 km** (somme des longueurs de géométrie, calcul approché sur sphère). Contrôle : somme des plages `CUMULF - CUMULD` = 5 359 km, avec 1,6 km de chevauchement (axe D31 seulement). Pas de double comptage notable. |
| Routes | 269 axes, 309 communes |
| Par type d'axe | D : 970 tronçons (≈ 5 024 km) · N : 41 (≈ 259 km : N12, N24, N136, N137, N157, N164, N176, N1012) · A84 : 6 (≈ 49 km) · C212, C300, C301, C584, C666 : 5 (≈ 22 km, nature à vérifier) |
| Année | `ANNEE_N` = 2022 pour les 1 022 lignes |
| TMJA tous véhicules `MJATVTCJN` | de 71 à 110 435 véhicules/jour, jamais vide |
| Poids lourds `MJAPLTCJN` | jamais vide |
| `TYPE_CPT` | 131 `Permanent` (médiane 21 425) et 891 `Temporaire` (médiane 1 339) |
| `DERNANCPT` (dernier comptage) | de 2013 à 2022 : 290 tronçons en 2022, 170 en 2019, etc. |
| Cohérence interne | `EVOL_TMJA` = (N / N-1 - 1) pour 1 022 / 1 022 lignes |

**Écarts entre la fiche et le fichier réel [vérifié]** (à noter dans les limites) :
- La fiche annonce « 10 années glissantes » (champs N à N-10, valeurs mensuelles). Le fichier n'a que `MJATVTCJN`, `MJATVTCJN1`, `MJATVTCJN2` et `MJAPLTCJN` pour l'année N.
- Noms différents : fiche `ABSDEBUT`, `CUMULDEBUT`, `PLODEBUT`, fichier `ABS_DEBUT`, `CUMULD`, `PLO_DEBUT`.
- Valeurs de `TYPE_CPT` : `Tmp`/`Per` dans la fiche, `Temporaire`/`Permanent` dans le fichier.
- Absents du fichier : `SENS_AXE`, `TYPE_TV` (Estimation ou Comptage), `CATEGORIE`, `AGENCE`.
- Présents dans le fichier mais **non documentés** : `CODE_DEPT`, `NOM_COM`, `DATE_CREAT`, `EVOL_TMJA`, `NB_VH01N`, `NB_VH01N1`, `VITMOYJN`, `VITMOYJN85`.
  `VITMOYJN` et `VITMOYJN85` semblent être la vitesse moyenne et la V85 (comme `MJAVMTVTCJN` et `MJAV85TVTCJN` dans la fiche) [à vérifier].
- **Le sens de circulation n'est pas indiqué.** Hypothèse possible : les deux sens cumulés, comme la définition nationale du TMJA [à vérifier].

### 1.2 Rennes Métropole, jeu « Comptages routiers à la station » : 2e source (points)

- Page : https://data.rennesmetropole.fr/explore/dataset/comptages-routiers-station/ (aussi sur data.gouv.fr).
- Producteur : Rennes Métropole, Direction de la Voirie. Licence : **ODbL 1.0** [lu : API]. Métadonnées indiquant une mise à jour le 2026-12-06.
- Export direct (GeoJSON, 13 542 979 octets le 2026-12-06 à 22:50) :
  `https://data.rennesmetropole.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-station/exports/geojson`
- Métadonnées (JSON) : `https://data.rennesmetropole.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-station`
- Les données brutes viennent, selon la description : de stations automatiques (réseau SIREDO), de campagnes annuelles, de campagnes ponctuelles et de mesures ponctuelles à la demande des habitants [lu].

**Ce que contient le fichier [vérifié] :**

| Élément | Valeur |
|---|---|
| Lignes | 15 270 = une par (station, année, sens). Aucun doublon sur `(code_rm, annee, sens)`. |
| Stations | 2 323 (`code_rm`) |
| Années | de 1995 à 2026 |
| Géométrie | 15 254 `Point`, **16 lignes sans géométrie** (4 stations). Non récupérables dans ce fichier. |
| `sens` | `Sens cumulés` 6 587 · `Nord-Sud / Ouest-Est` 4 366 · `Sud-Nord / Est-Ouest` 4 190 · `Voie 1` 64 · `Voie 2` 63 (sens des voies non documenté) |
| Propriétés | 34, dont beaucoup de copies : `*_formate` (texte), `*_carto` (valeur d'affichage), `geo_point_2d` et `geo_shape` (copies de la géométrie), `wms_time` (toujours vide) |
| `tmja_tv` | médiane 3 185, max 59 054, **29 lignes à 0** |
| `tmja_pl` | renseigné pour 6 722 lignes sur 15 270 seulement |

**Le champ `fiabilite` est un code couleur, pas une note [vérifié].** Il suit la durée de comptage `nb_semaines` (0,1 = une journée) :

| Code | `nb_semaines` | Lignes |
|---|---|---|
| `#a5acb1` | 0,1 à 1,0 | 7 219 |
| `#9dc2e4` | 1,1 à 18 | 5 236 |
| `#549deb` | 18,1 à 35 | 539 |
| `#29517e` | 35,1 à 52,3 | 2 276 |

**Stations récentes** (lignes `Sens cumulés`, dernière année par station) [vérifié] :
- 2 317 stations ont au moins une ligne `Sens cumulés` (6 n'ont que des lignes par sens ou par voie).
- Dernière mesure en 2022 ou après : 1 216 stations.
- Parmi elles, avec au moins une semaine de comptage : 605.

Indicateurs disponibles (descriptions du producteur [lu]) : `tmja_tv` et `tmja_pl` (le producteur écrit « Taux » au lieu de « Trafic », c'est une coquille), `v85_*`, `v_moyenne_*`, `debit_hpm_*` (heure pleine du matin 8h à 9h, hors week-end), `debit_hps_*` (heure pleine du soir 17h à 18h, hors week-end).

---

## 2. Recoupement des deux sources (indicatif)

Méthode : projection plane autour de 48,1° N, distance de chaque station (ligne `Sens cumulés`) au segment le plus proche du fichier du Département, grille de 150 m. Appariement des valeurs : stations à 25 m ou moins, mesure de 2021 à 2023.
Cela reste **approximatif** : un appariement par proximité peut se tromper près des carrefours.

| Distance station → route du Département | Toutes stations (2 313) | Stations mesurées en 2022 ou après (1 215) |
|---|---|---|
| 25 m ou moins | 503 | 319 |
| entre 25 et 100 m | 154 | 82 |
| plus de 100 m | 1 656 | 814 |

- **Lecture :** environ 72 % des stations de Rennes sont hors des routes du Département. Les sources sont donc surtout complémentaires.
- **Concordance des valeurs :** sur 258 paires comparables, le rapport Rennes / Département a pour médiane 1,09 (quartiles 0,87 et 1,41). Seulement 109 paires sur 258 (42 %) sont à ±20 %. En ne gardant que les comptages de plus d'une semaine : 78 paires sur 178 à ±20 %.
- **Conséquence possible :** ne pas fusionner silencieusement deux valeurs. Garder les deux avec leur `source`.

---

## 3. Sources écartées ou non retenues (avec la raison)

| Source | Raison | Niveau |
|---|---|---|
| Rennes, « Stations de comptages routiers » (data.gouv, 2020) | Seulement les emplacements des compteurs, pas de volumes. 2 256 stations, moins que les 2 323 du jeu de mesures. | [vérifié aperçu] |
| Département, « Point de comptage routier » (data.gouv, archivé, 2020) | Emplacements seulement, périmé. Le portail du Département en publie une version plus récente, non examinée. | [lu] |
| « Trafic moyen journalier annuel », Département de la **Lozère** (data.gouv) | Hors zone : c'est la Lozère (fichiers `cd48`). | [vérifié] |
| « TMJA réseau routier national », Ministère (data.gouv) | Pour 2022 à 2024 : 1 100 sections pour toute la France, quasi toutes concédées (1 091). **Aucune section dans le 35.** Les routes nationales et l'A84 du 35 sont déjà dans le fichier du Département. Les années jusqu'à 2019 (shapefile d'environ 5 Mo) ne couvrent pas l'année 2022 et n'ont pas été examinées. | [vérifié] |
| Rennes, « État du trafic en temps réel » (FCD, ODbL) | Un état instantané (fluide, bouchon) mis à jour toutes les 3 minutes. Ce n'est pas un volume, et le résultat change à chaque lancement, donc non reproductible. | [lu] |
| Rennes, « Tronçons du RVA supports FCD » | Réseau de 2 859 tronçons sans trafic, seulement Rennes Métropole. Certains tronçons sont dupliqués et **décalés** (suffixes `_D`/`_G`), ce qui fausserait un calcul de km. | [lu] |
| DDTM 35, « Sectionnement du réseau routier primaire » (plan de gestion du trafic, 2022, Licence Ouverte 2.0) | Réseau seul, sans volumes. Non téléchargé. | [lu] |
| Route 500 (IGN), OpenStreetMap | Réseau seul, sans trafic. Voir la décision 6 plus bas. | [non examiné] |
| « Circulation en temps réel, réseau non concédé » (transport.data.gouv.fr) | Flux national en temps réel, hors sujet pour un fichier de volumes. Non approfondi. | [non examiné] |
| Région Bretagne (data.bretagne.bzh) | Rien sur le trafic routier (ports, ferries, écluses). | [lu] |
| Saint-Malo, Fougères, Vitré, Redon | Aucun jeu de comptage routier trouvé sur data.gouv.fr. Recherche limitée. | [lu] |

---

## 4. Hypothèses possibles (à choisir et reformuler)

- « Trafic » = **volume moyen de véhicules par jour (TMJA)**, pas l'état du trafic en temps réel.
- TMJA tous sens confondus (non précisé par le Département, voir section 1.1) [à vérifier].
- Département : une valeur par tronçon, année `ANNEE_N` (2022), même si le dernier comptage `DERNANCPT` est plus ancien.
- Rennes : seulement les lignes `Sens cumulés`, une valeur par station (la dernière année) ou l'historique complet.
- Sortie en WGS84 (lon, lat). Le Département ne déclare pas de CRS, vérifié par la zone couverte.
- Une station de Rennes à 25 m ou moins d'une route du Département est signalée comme recoupant cette route.

---

## 5. Limites connues (matière pour le README)

- Beaucoup de TMJA viennent de **comptages courts** : 891 tronçons sur 1 022 sont `Temporaire` au Département, 7 219 lignes sur 15 270 ont une semaine de comptage ou moins à Rennes.
- L'année « 2022 » du Département n'est pas l'année du comptage : le dernier comptage va de 2013 à 2022.
- 29 lignes à 0 à Rennes, `tmja_pl` vide pour 56 % des lignes, 4 stations sans position.
- Les deux sources se recoupent (319 stations récentes sur 1 215 sont sur une route du Département) et leurs valeurs concordent mal.
- Lignes et points : seuls les tronçons du Département comptent dans les km.
- Couverture : routes départementales et nationales, plus les stations de Rennes Métropole. Pas de réseau communal hors de ces stations, rien pour le reste du département.
- Documentation du Département décalée par rapport à son fichier, champs non documentés.
- Licences mixtes (Licence Ouverte 2.0 et ODbL 1.0). L'ODbL demande l'attribution et un partage dans les mêmes conditions pour une base dérivée. À mentionner. Je ne suis pas juriste, vérifie ce que cela implique pour le fichier final.
- Aucune donnée en temps réel.

---

## 6. Schéma proposé (v0, à adapter)

Un seul `FeatureCollection`, deux types d'objets. Les champs sont communs, `null` quand une source ne fournit pas la valeur. **Ne rien inventer** (pas d'échelle de fiabilité commune artificielle).

| Champ | Département (ligne) | Rennes (point) |
|---|---|---|
| `type_objet` | `section` | `station` |
| `id` | `cd35:` + `IDENTIFIAN` | `rm:` + `code_rm` |
| `source` | `cd35_trafic_routier` | `rennes_comptages_station` |
| `route` | `AXE` | null |
| `libelle` | `LIBELLE` | null |
| `commune` | `NOM_COM` | null |
| `annee` | `ANNEE_N` | `annee` |
| `tmja_tv` | `MJATVTCJN` | `tmja_tv` |
| `tmja_pl` | `MJAPLTCJN` | `tmja_pl` |
| `pl_pct` | `MJAPPLTCJN` | calculé : `tmja_pl / tmja_tv * 100` (si les deux existent) |
| `type_comptage` | `TYPE_CPT` | null |
| `derniere_annee_comptage` | `DERNANCPT` | = `annee` |
| `duree_comptage_semaines` | null | `nb_semaines` |
| `fiabilite_classe` | null | `fiabilite` décodée en 4 classes (section 1.2) |
| `v85_tv` / `v_moy_tv` | `VITMOYJN85` / `VITMOYJN` [à vérifier] | `v85_tv` / `v_moyenne_tv` |
| `debit_pointe_matin_tv` / `..._soir_tv` | null | `debit_hpm_tv` / `debit_hps_tv` |
| `recoupe_cd35` | null | vrai si à 25 m ou moins d'un tronçon du Département |
| `licence` | `LO-2.0` | `ODbL-1.0` |

À ne pas reprendre : `*_formate`, `*_carto`, `geo_point_2d`, `geo_shape`, `wms_time` (Rennes) et les champs Lambert-93 `X_*`/`Y_*` (Département).
Géométrie : arrondir à 6 décimales pour alléger.
Racine du fichier : le GeoJSON accepte des champs en plus (`name`, `licence`, `sources`, date de génération), utiles pour la traçabilité.

---

## 7. Décisions ouvertes (ma recommandation entre parenthèses)

1. **Lignes et points dans le même fichier ?** (oui, avec `type_objet`, et le dire dans le README.)
2. **Rennes : tout garder ou filtrer sur la fiabilité ?** (garder, avec `fiabilite_classe`. Le filtrage est un choix de l'utilisateur du fichier.)
3. **Les 29 valeurs à 0.** (les mettre à `null` et les compter dans le README.)
4. **Les 4 stations sans position.** (les écarter et les compter. La couche « Stations » de 2020 pourrait les localiser, non testée.)
5. **Recoupement des deux sources.** (`recoupe_cd35`, sans supprimer ni fusionner.)
   Sans shapely ni pyproj dans l'environnement actuel (seulement `requests` et `numpy`), la méthode de la section 2 en Python pur fonctionne : projection plane, grille de cellules, distance point-segment.
6. **Gagner des km avec OpenStreetMap ou Route 500 ?** Le critère « km » est le dernier de la liste, et le fichier serait gonflé de routes sans trafic. (pas en version principale. Si tu le fais : valeurs `null` bien visibles et limite notée dans le README.)
7. **Rennes : dernière année par station ou historique ?** (dernière année pour un fichier lisible. L'historique triple la taille et complique le schéma.)
8. **Taille :** 7 Mo (Département) + environ 2 300 points. Gmail accepte 25 Mo en pièce jointe, donc le fichier devrait passer. Le brief demande de ne pas le mettre dans le dépôt.
9. **Date limite :** le mail dit le 14/12/2026 à 14h, le PDF dit 7 jours après réception (soit le 11/12). Viser le 11.

---

## 8. Pour reproduire

- Aucune étape manuelle nécessaire à ce stade : les deux sources ont une URL de téléchargement directe.
- Département : résoudre l'URL par l'API `package_show` (section 1.1), pas en dur. Elle change avec la date.
- Rennes : l'export GeoJSON (section 1.2) renvoie tout le jeu d'un coup.
- Les données brutes sont lourdes (7 Mo + 13,5 Mo) : ne pas les commiter, les retélécharger par script.
- Le script de validation pourrait afficher : nombre d'objets par source, km des lignes, nombre de `null` par champ, géométries invalides. Le README citerait **ces chiffres-là**, produits par le code et pas recopiés d'ici.

---

## 9. Journal des actions faites avec Claude (à signaler dans ton README)

Le brief demande de documenter les étapes faites avec un LLM. Ces étapes ont eu lieu pendant ton chrono.

- Lecture du mail et du brief PDF (aperçu Gmail, sans téléchargement).
- Recherche web et interrogation des catalogues data.gouv.fr, transport.data.gouv.fr, data.rennesmetropole.fr et data.bretagne.bzh pour repérer des sources.
- Lecture des pages et des métadonnées des sources (section 3).
- Téléchargement dans un dossier temporaire (heure de la machine) :
  - 22:36, fichier du Département (`trafic_routier_35_01-06-2025.geojson`). Tu en avais aussi un exemplaire dans `~/Downloads` à 22:35.
  - 22:50, `comptages-routiers-station.geojson` (Rennes).
  - 22:51, `fiche_traficroutier.xlsx` (fiche du Département, lue avec un petit script).
- Analyses avec de petits scripts Python (structure, longueurs, doublons, recoupement, concordance des valeurs). Ils sont dans le dossier temporaire de la session de Claude, **non copiés dans ce dépôt** :
  `/tmp/claude-1000/s/708589236115/scratchpad/` (`inspect_trafic.py`, `inspect_trafic2.py`, `dept_checks.py`, `rennes_inspect.py`, `overlap.py`, `dump_xlsx.py`). Ils peuvent disparaître. Demande à Claude de les copier si tu veux les réutiliser.
- Écriture du script avec Claude (entre 23:05 et 23:16 environ) : `build.py`, le paquet `trafic35/` (`download.py`, `geo.py`, `schema.py`, `cd35.py`, `rennes.py`, `validate.py`) et `.gitignore`. Premier test avec les deux fichiers déjà téléchargés, copiés à la main dans `data/raw/` (pas de retéléchargement). **À relire et à comprendre avant de commiter : ce code sera à expliquer en entretien.**
- Rédaction de ce fichier.

---

## 10. Checklist du README (une page maximum, à la main)

Les consignes du brief, sans rien rédiger à ta place :

- [ ] Sources retenues (section 1) et écartées (section 3), avec la raison.
- [ ] Hypothèses (section 4).
- [ ] Limites connues (section 5).
- [ ] Temps réellement passé : début 22:25, à toi de noter l'heure de fin. Ces explorations sont dans ton chrono.
- [ ] Ce que tu ferais avec 4 heures de plus.
- [ ] Les étapes faites avec un LLM (section 9).
- [ ] Licences et attributions des deux sources.

**Si le temps manque, ordre de coupe :** d'abord le champ `recoupe_cd35`, puis l'historique Rennes (garder la dernière année), puis les vitesses et débits. Garder le script de validation et le README : qualité, reproductibilité et clarté pèsent plus que la quantité.

---

## 11. Premier résultat du script (`python3 build.py`, vers 23:15)

- 3 335 objets : 1 022 sections + 2 313 stations. Fichier de sortie : 4,9 Mo. Durée : environ 1 seconde (avec les fichiers en cache).
- Km de lignes : 5 354,0 (A 48,9 · C 21,9 · D 5 024,5 · N 258,7), identique à l'analyse faite à la main.
- Stations à 25 m ou moins d'une section du Département : 503 sur 2 313, identique à l'analyse faite à la main.
- Rennes : 2 323 stations au total, 2 317 avec une ligne « Sens cumulés », 4 écartées faute de position, 2 313 retenues. Pour 1 213 d'entre elles, la dernière mesure date de 2022 ou après.
- 8 lignes « Sens cumulés » à 0 : pour 3 stations, le script a donc pris une année plus ancienne.
- 1 station avec plus de poids lourds que de véhicules au total (`rm:V6H35.7`, 2013, comptage d'une journée) : `tmja_pl` mis à vide.
- Département : les vitesses (`v85_tv`, `v_moy_tv`) sont vides pour 747 sections sur 1 022, donc renseignées pour 275 seulement.
- Validation : aucune erreur, aucun avertissement.
- **Pas encore testé : le téléchargement depuis zéro** (le cache a été copié à la main). Test à faire : supprimer le dossier `data/` puis relancer `python3 build.py`.
