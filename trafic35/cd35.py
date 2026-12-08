"""Source 1 : Département d'Ille-et-Vilaine, jeu « Trafic routier » (lignes).

Un objet par section de route comptée. Le fichier ne précise pas le sens de circulation :
on suppose, comme dans la définition usuelle du TMJA, que la valeur cumule les deux sens.
"""
from __future__ import annotations

import json
import os
from collections import Counter

from .download import download, get_json
from .geo import round_coords
from .schema import proprietes_vides

SOURCE_ID = "cd35_trafic_routier"
NOM = "Département d'Ille-et-Vilaine, Trafic routier"
PAGE = "https://data.ille-et-vilaine.fr/dataset/trafic-routier"
API = "https://data.ille-et-vilaine.fr/api/3/action/package_show?id=trafic-routier"
LICENCE = "LO-2.0"
FICHIER = "cd35_trafic_routier.geojson"


def resolve_url() -> str:
    """Retrouve l'URL du fichier GeoJSON actuel.

    Le nom du fichier contient la date de publication (ex. trafic_routier_35_01-06-2025.geojson) :
    l'URL change à chaque mise à jour annuelle, donc on la demande à l'API du portail.
    """
    meta = get_json(API)
    for ressource in meta["result"]["resources"]:
        if (ressource.get("format") or "").lower() == "geojson":
            return ressource["url"]
    raise RuntimeError("aucune ressource GeoJSON dans la fiche du jeu de données")


def fetch(raw_dir: str, refresh: bool = False) -> dict:
    dest = os.path.join(raw_dir, FICHIER)
    url = None
    try:
        url = resolve_url()
    except OSError as err:  # portail injoignable
        if refresh or not os.path.exists(dest):
            raise
        print(f"  (API du Département injoignable, on utilise le fichier déjà téléchargé : {err})")
    info = download(url or "", dest, refresh)
    info.update(id=SOURCE_ID, nom=NOM, page=PAGE, url_fichier=url, licence=LICENCE,
                attribution="Département d'Ille-et-Vilaine")
    return info


def _entier(valeur, minimum: int):
    """Entier si la valeur est un nombre >= minimum, sinon None."""
    if isinstance(valeur, (int, float)) and valeur >= minimum:
        return int(round(valeur))
    return None


def _nombre(valeur, decimales: int):
    return round(valeur, decimales) if isinstance(valeur, (int, float)) else None


def load(path: str):
    """Lit le fichier du Département et retourne (liste d'objets au schéma commun, statistiques)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    objets = []
    stats = Counter()
    for feat in data["features"]:
        stats["lues"] += 1
        geom = feat.get("geometry")
        if not geom or geom.get("type") not in ("LineString", "MultiLineString"):
            stats["ecartees_geometrie"] += 1
            continue
        p = feat["properties"]
        props = proprietes_vides()
        props.update(
            type_objet="section",
            id="cd35:" + str(p["IDENTIFIAN"]),
            source=SOURCE_ID,
            route=p.get("AXE"),
            libelle=p.get("LIBELLE"),
            commune=p.get("NOM_COM"),
            annee=p.get("ANNEE_N"),
            derniere_annee_comptage=p.get("DERNANCPT"),
            tmja_tv=_entier(p.get("MJATVTCJN"), 1),   # 0 ou vide = valeur inutilisable
            tmja_pl=_entier(p.get("MJAPLTCJN"), 0),
            pl_pct=_nombre(p.get("MJAPPLTCJN"), 2),
            type_comptage=(p.get("TYPE_CPT") or "").lower() or None,
            v85_tv=_nombre(p.get("VITMOYJN85"), 1),
            v_moy_tv=_nombre(p.get("VITMOYJN"), 1),
            licence=LICENCE,
        )
        if props["tmja_tv"] is None:
            stats["tmja_tv_inutilisable"] += 1
        objets.append({
            "type": "Feature",
            "geometry": {"type": geom["type"], "coordinates": round_coords(geom["coordinates"])},
            "properties": props,
        })
        stats["retenues"] += 1
    return objets, dict(stats)
