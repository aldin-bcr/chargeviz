"""Contrôles du fichier final. Les erreurs bloquent (code de sortie 1), les avertissements informent.

Le rapport est aussi enregistré dans out/summary.json : les chiffres du README peuvent venir de là.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict

from .geo import geometry_length_km
from .schema import ORDRE

# Boîte large autour de l'Ille-et-Vilaine : un point hors de cette boîte est forcément une erreur.
BBOX = (-2.5, 47.5, -0.8, 48.95)  # lon min, lat min, lon max, lat max


def _positions(geometry: dict):
    t, c = geometry["type"], geometry["coordinates"]
    if t == "Point":
        yield c
    elif t == "LineString":
        yield from c
    elif t == "MultiLineString":
        for ligne in c:
            yield from ligne


def validate(collection: dict) -> dict:
    erreurs, avertissements = [], []
    feats = collection["features"]

    ids = Counter(f["properties"].get("id") for f in feats)
    doublons = [i for i, n in ids.items() if n > 1]
    if doublons:
        erreurs.append(f"{len(doublons)} identifiants en double, par exemple {doublons[:3]}")

    par_type = Counter()
    par_source = Counter()
    km_par_classe = defaultdict(float)
    nulls = defaultdict(Counter)
    recoupe = Counter()
    pl_sup_tv = pl_pct_hors_borne = 0

    for f in feats:
        p, g = f["properties"], f.get("geometry")
        if list(p.keys()) != ORDRE:
            erreurs.append(f"{p.get('id')} : champs différents du schéma")
            continue
        t = p["type_objet"]
        par_type[t] += 1
        par_source[p["source"]] += 1
        for nom in ORDRE:
            if p[nom] is None:
                nulls[t][nom] += 1

        # géométrie
        if not g:
            erreurs.append(f"{p['id']} : pas de géométrie")
            continue
        attendu = ("LineString", "MultiLineString") if t == "section" else ("Point",)
        if g["type"] not in attendu:
            erreurs.append(f"{p['id']} : géométrie {g['type']} pour un objet {t}")
            continue
        parties = g["coordinates"] if g["type"] == "MultiLineString" else ([g["coordinates"]] if g["type"] == "LineString" else [])
        if any(len(ligne) < 2 for ligne in parties):
            erreurs.append(f"{p['id']} : ligne de moins de 2 points")
        for lon, lat in (pos[:2] for pos in _positions(g)):
            if not (math.isfinite(lon) and math.isfinite(lat)) or not (BBOX[0] <= lon <= BBOX[2] and BBOX[1] <= lat <= BBOX[3]):
                erreurs.append(f"{p['id']} : coordonnée hors de l'Ille-et-Vilaine ({lon}, {lat})")
                break
        if t == "section":
            classe = (p["route"] or "?")[0]
            km_par_classe[classe] += geometry_length_km(g)
        else:
            recoupe[bool(p["recoupe_cd35"])] += 1

        # valeurs
        if p["tmja_tv"] is not None and p["tmja_tv"] <= 0:
            erreurs.append(f"{p['id']} : tmja_tv <= 0")
        if p["tmja_tv"] is not None and p["tmja_pl"] is not None and p["tmja_pl"] > p["tmja_tv"]:
            pl_sup_tv += 1
        if p["pl_pct"] is not None and not (0 <= p["pl_pct"] <= 100):
            pl_pct_hors_borne += 1
        if p["fiabilite_classe"] not in (None, 1, 2, 3, 4):
            erreurs.append(f"{p['id']} : fiabilite_classe inattendue {p['fiabilite_classe']}")

    if pl_sup_tv:
        avertissements.append(f"{pl_sup_tv} objets avec plus de poids lourds que de véhicules au total")
    if pl_pct_hors_borne:
        avertissements.append(f"{pl_pct_hors_borne} objets avec une part de poids lourds hors de 0-100 %")

    km_lignes = sum(km_par_classe.values())
    return {
        "ok": not erreurs,
        "objets": len(feats),
        "par_type_objet": dict(par_type),
        "par_source": dict(par_source),
        "km_lignes_total": round(km_lignes, 1),
        "km_lignes_par_classe_de_route": {k: round(v, 1) for k, v in sorted(km_par_classe.items())},
        "stations_recoupant_cd35": {"oui": recoupe[True], "non": recoupe[False]},
        "valeurs_vides_par_type_objet": {t: dict(c) for t, c in nulls.items()},
        "erreurs": erreurs[:20],
        "nb_erreurs": len(erreurs),
        "avertissements": avertissements,
    }
