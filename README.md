Start at 2026_12_06 22:25
End at 2026_12_07 00:10

Temps : 1h30

Lancer : `python3 build.py`
(Python3.9+) et rien a installer.
Le script télécharge les sources dans data/, écrit `out/trafic_ille_et_vilaine.geojson` et `out/summary.json`.
`data` et `out`, ne sont pas deans le git.
Résultat : 3 335 objets (1022 sections en lignes, 2313 stations en points), environ 5354 km de lignes.

## 1 Source retenues

### 1.1 Département 35, "Trafic routier" : source principale (lignes)
- Site : https://data.ille-et-vilaine.fr/dataset/trafic-routier
- Producteur : Direction de la gestion des routes départementales
- Licence : Licence Ouverte 2.0
- Mise à jour annuelle, 2025-06-01
- Fichier : `trafic_routier_35_01-06-2025.geojson`
- 1022 tronçons
- Ecart de fiche : champs renommés, valeurs différentes (`TYPE_CPT` : `Tmp`/`Per` dans la fiche, `Temporaire` / `Permanent` dans le fichier). Sens de circulation non indiqué.

### 1.2 Rennes Métropole, "Comptages routiers à la station"
- Site : https://data.rennesmetropole.fr/explore/dataset/comptages-routiers-station/
- Producteur : Rennes Métropole
- Licence : ODbL 1.0
- Fréquence non indiquée
- Fichier : export GeoJSON de l'API
- 15270 lignes (une par station, année et sens)
- `fiabilite` est un code couleur lié à la durée du comptage

## 2 Sources écartées
- Rennes "Stations de comptages" et département "Point de comptage": emplacement seulement, pas de volumes
- TMJA national, Ministère : aucune section dans le 35
- Rennes temps réel (FCD) : état instantané, non reproductible
- Réseaux sans trafic ("Réseau routier" du Département) : routes sans valeur de trafic

## 3 Hypothèses et choix
- Trafic = TMJA (moyenne annuelle) et sens cumulé (supposé pour le Département).
- Un seul fichier avec lignes et points
- Rennes : seulement "Sens cumulés", une valeur par station
- Valeurs impossibles : TMJA à 0 écarté et 4 stations sans position retirées.

## 4 Limites
- Beaucoup de comptages courts (891 tronçons temporaire)
- Les 2 sources concordent mal : 42 % des paires comparables sont à ±20 %
- Seuls les tronçons du département comptent dans les km

## 5 Avec 4 heures de plus
- Relancer avec la mise a jour 2024 avec l'option refresh ('--refresh')
- Ajouter la classe du "Réseau routier" et ses tronçons manquants (environ +260 km, sans trafic) puis les limites de vitesse de Rennes.
- Tests automatiques, et vérification visuelles dans QGIS

## 6 Etapes faites avec LLM et manuellement
- Claude : recherche et analyse des sources, écriture du script ('build.py') et "trafic35/"mise en forme du fichier
- Notes d'exploration générée par claude
- Etapes manuelle : amélioration du script décision forme de sortie du fichier geojson, agrégation de données, choix des 2 sources, rédaction du README et relecture du code, rédaction du gitignore et création du dépot