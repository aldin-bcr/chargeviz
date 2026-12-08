"""Source 2 : Rennes Métropole, jeu « Comptages routiers à la station » (points).

Le jeu contient une ligne par (station, année, sens de circulation), de 1995 à aujourd'hui.
Choix faits ici :
  - on ne garde que les lignes « Sens cumulés », pour être comparable au TMJA du Département ;
  - on garde, pour chaque station, la dernière année dont le TMJA est exploitable (supérieur à 0) ;
  - les stations sans position sont écartées (on ne peut pas les placer sur une carte).
"""
from __future__ import annotations

import json
import os
from collections import Counter, defaultdict

from .download import download
from .schema import proprietes_vides

SOURCE_ID = "rennes_comptages_station"
NOM = "Rennes Métropole, Comptages routiers à la station"
PAGE = "https://data.rennesmetropole.fr/explore/dataset/comptages-routiers-station/"
URL_EXPORT = ("https://data.rennesmetropole.fr/api/explore/v2.1/catalog/datasets/"
              "comptages-routiers-station/exports/geojson")
LICENCE = "ODbL-1.0"
FICHIER = "rennes_comptages_station.geojson"
SENS_RETENU = "Sens cumulés"

# Dans la source, la « fiabilité » est un code couleur (pour la carte). On a constaté qu'il suit
# la durée du comptage : 0,1 à 1,0 semaine, 1,1 à 18, 18,1 à 35, plus de 35.
FIABILITE_PAR_COULEUR = {"#a5acb1": 1, "#9dc2e4": 2, "#549deb": 3, "#29517e": 4}


def fetch(raw_dir: str, refresh: bool = False) -> dict:
    dest = os.path.join(raw_dir, FICHIER)
    info = download(URL_EXPORT, dest, refresh)
    info.update(id=SOURCE_ID, nom=NOM, page=PAGE, url_fichier=URL_EXPORT, licence=LICENCE,
                attribution="Rennes Métropole")
    return info


def _entier(valeur):
    return int(round(valeur)) if isinstance(valeur, (int, float)) else None


def _nombre(valeur, decimales: int):
    return round(valeur, decimales) if isinstance(valeur, (int, float)) else None


def load(path: str):
    """Lit l'export de Rennes Métropole et retourne (liste d'objets au schéma commun, statistiques)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    stats = Counter()
    stations = set()
    position = {}                  # code de la station -> [lon, lat]
    lignes = defaultdict(list)     # code de la station -> ses lignes « Sens cumulés »
    for feat in data["features"]:
        stats["lignes_lues"] += 1
        p = feat["properties"]
        code = p["code_rm"]
        stations.add(code)
        geom = feat.get("geometry")
        if geom and geom.get("type") == "Point":
            position[code] = geom["coordinates"]
        if p.get("sens") == SENS_RETENU:
            stats["lignes_sens_cumules"] += 1
            if p.get("tmja_tv") == 0:
                stats["lignes_tmja_zero"] += 1
            lignes[code].append(p)
    stats["stations_total"] = len(stations)
    stats["stations_avec_sens_cumules"] = len(lignes)

    objets = []
    for code in sorted(lignes):
        if code not in position:
            stats["stations_ecartees_sans_position"] += 1
            continue
        valides = [r for r in lignes[code] if isinstance(r.get("tmja_tv"), (int, float)) and r["tmja_tv"] > 0]
        if not valides:
            stats["stations_ecartees_sans_tmja_valide"] += 1
            continue
        r = max(valides, key=lambda ligne: ligne["annee"])   # dernière année exploitable
        tv = _entier(r["tmja_tv"])
        pl = _entier(r.get("tmja_pl"))
        if pl is not None and pl > tv:   # impossible : plus de poids lourds que de véhicules au total
            stats["stations_pl_superieur_au_total_ecarte"] += 1
            pl = None
        classe = FIABILITE_PAR_COULEUR.get(r.get("fiabilite"))
        if classe is None:
            stats["fiabilite_inconnue"] += 1
        props = proprietes_vides()
        props.update(
            type_objet="station",
            id="rm:" + code,
            source=SOURCE_ID,
            annee=r["annee"],
            derniere_annee_comptage=r["annee"],
            tmja_tv=tv,
            tmja_pl=pl,
            pl_pct=round(pl / tv * 100, 2) if pl is not None else None,
            duree_comptage_semaines=r.get("nb_semaines"),
            fiabilite_classe=classe,
            v85_tv=_nombre(r.get("v85_tv"), 1),
            v_moy_tv=_nombre(r.get("v_moyenne_tv"), 1),
            debit_pointe_matin_tv=_entier(r.get("debit_hpm_tv")),
            debit_pointe_soir_tv=_entier(r.get("debit_hps_tv")),
            licence=LICENCE,
        )
        lon, lat = position[code]
        objets.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]},
            "properties": props,
        })
        stats["stations_retenues"] += 1
        if r["annee"] >= 2022:
            stats["stations_retenues_annee_2022_ou_apres"] += 1
        if r["annee"] != max(x["annee"] for x in lignes[code]):
            stats["stations_annee_reculee_cause_valeur_zero"] += 1
    return objets, dict(stats)
