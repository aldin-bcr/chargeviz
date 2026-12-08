#!/usr/bin/env python3
"""Construit le fichier GeoJSON de trafic routier d'Ille-et-Vilaine.

Usage :
    python3 build.py             # télécharge (ou réutilise data/raw/), puis construit out/
    python3 build.py --refresh   # force le retéléchargement des sources

Python 3.9 ou plus. Aucune dépendance à installer (bibliothèque standard seulement).

Étapes : 1. télécharger  2. normaliser chaque source au même schéma  3. repérer les stations
qui recoupent une route du Département  4. écrire le GeoJSON  5. relire le fichier et le valider.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone

from trafic35 import cd35, rennes
from trafic35.geo import SegmentIndex
from trafic35.schema import CHAMPS
from trafic35.validate import validate

BASE = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE, "data", "raw")
OUT_DIR = os.path.join(BASE, "out")
SORTIE = os.path.join(OUT_DIR, "trafic_ille_et_vilaine.geojson")
RESUME = os.path.join(OUT_DIR, "summary.json")
SEUIL_RECOUPEMENT_M = 25.0   # une station à 25 m ou moins d'une route du Département est dite « recoupante »

CLES_SOURCE = ("id", "nom", "page", "url_fichier", "licence", "attribution",
               "taille_octets", "sha256", "fichier_local_date")


def decrire_source(info: dict, nb_objets: int) -> dict:
    """Provenance d'une source, sans chemin de la machine locale."""
    d = {cle: info.get(cle) for cle in CLES_SOURCE}
    d["objets"] = nb_objets
    return d


def ecrire_geojson(collection: dict, chemin: str) -> None:
    """Écrit le GeoJSON de façon lisible, sans l'alourdir.

    - l'en-tête (name, description, sources, champs) est indenté : il se lit comme un document ;
    - chaque objet géographique tient sur UNE ligne : on peut les parcourir, les compter (une ligne =
      un objet) et comparer deux versions du fichier ligne à ligne.
    Le contenu est exactement le même qu'avec un json.dump compact : seuls les retours à la ligne changent.
    """
    def compact(valeur) -> str:
        return json.dumps(valeur, ensure_ascii=False, separators=(",", ":"), allow_nan=False)

    entete = {cle: valeur for cle, valeur in collection.items() if cle != "features"}
    texte_entete = json.dumps(entete, ensure_ascii=False, indent=2, allow_nan=False)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(texte_entete[:-2])                      # on retire le "\n}" final : on continue l'objet
        f.write(',\n  "features": [\n')
        f.write(",\n".join("    " + compact(objet) for objet in collection["features"]))
        f.write("\n  ]\n}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Construit le GeoJSON de trafic routier d'Ille-et-Vilaine.")
    parser.add_argument("--refresh", action="store_true", help="retélécharge les sources même si elles sont en cache")
    args = parser.parse_args()
    debut = time.time()

    print("1/5 Sources (téléchargement ou cache)")
    info_cd35 = cd35.fetch(RAW_DIR, args.refresh)
    info_rm = rennes.fetch(RAW_DIR, args.refresh)
    for info in (info_cd35, info_rm):
        origine = "cache" if info["depuis_le_cache"] else "téléchargé"
        print(f"  {info['id']}: {info['taille_octets']:,} octets ({origine})".replace(",", " "))

    print("2/5 Normalisation au schéma commun")
    sections, stats_cd35 = cd35.load(info_cd35["fichier_local"])
    stations, stats_rm = rennes.load(info_rm["fichier_local"])
    print(f"  {len(sections)} sections (Département), {len(stations)} stations (Rennes Métropole)")

    print(f"3/5 Recoupement : stations à {SEUIL_RECOUPEMENT_M:.0f} m ou moins d'une section du Département")
    index = SegmentIndex()
    for section in sections:
        index.add_geometry(section["geometry"])
    for station in stations:
        lon, lat = station["geometry"]["coordinates"]
        distance = index.nearest_distance_m(lon, lat)
        station["properties"]["recoupe_cd35"] = distance is not None and distance <= SEUIL_RECOUPEMENT_M

    print("4/5 Écriture")
    os.makedirs(OUT_DIR, exist_ok=True)
    collection = {
        "type": "FeatureCollection",
        "name": "trafic_ille_et_vilaine",
        "genere_le": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "description": ("Trafic routier en Ille-et-Vilaine : TMJA (trafic moyen journalier annuel) par section "
                        "de route (lignes, Département) et par station de comptage (points, Rennes Métropole). "
                        "Valeur vide = information non fournie par la source."),
        "sources": [decrire_source(info_cd35, len(sections)), decrire_source(info_rm, len(stations))],
        "champs": CHAMPS,
        "features": sections + stations,
    }
    ecrire_geojson(collection, SORTIE)
    taille = os.path.getsize(SORTIE)
    print(f"  {os.path.relpath(SORTIE, BASE)} : {taille:,} octets".replace(",", " "))

    print("5/5 Validation (relecture du fichier écrit)")
    with open(SORTIE, encoding="utf-8") as f:
        rapport = validate(json.load(f))

    resume = {
        "genere_le": collection["genere_le"],
        "duree_s": round(time.time() - debut, 1),
        "fichier": {"chemin": os.path.relpath(SORTIE, BASE), "taille_octets": taille},
        "seuil_recoupement_m": SEUIL_RECOUPEMENT_M,
        "sources": [dict(decrire_source(i, n), depuis_le_cache=i["depuis_le_cache"])
                    for i, n in ((info_cd35, len(sections)), (info_rm, len(stations)))],
        "stats_cd35": stats_cd35,
        "stats_rennes": stats_rm,
        "validation": rapport,
    }
    with open(RESUME, "w", encoding="utf-8") as f:
        json.dump(resume, f, ensure_ascii=False, indent=2)

    print(f"  objets : {rapport['objets']} {rapport['par_type_objet']}")
    print(f"  km de lignes : {rapport['km_lignes_total']} {rapport['km_lignes_par_classe_de_route']}")
    print(f"  stations recoupant le Département : {rapport['stations_recoupant_cd35']}")
    for avertissement in rapport["avertissements"]:
        print(f"  avertissement : {avertissement}")
    for erreur in rapport["erreurs"]:
        print(f"  ERREUR : {erreur}")
    print(f"  détail complet : {os.path.relpath(RESUME, BASE)}")
    print("OK" if rapport["ok"] else f"ECHEC : {rapport['nb_erreurs']} erreur(s)")
    return 0 if rapport["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
