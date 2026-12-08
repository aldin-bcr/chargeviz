"""Petites fonctions géographiques en Python pur (pas de shapely ni pyproj dans l'environnement).

Les calculs de distance utilisent une projection plane centrée sur le département
(erreur de l'ordre de 1 % à l'échelle de l'Ille-et-Vilaine, sans effet sur un seuil de 25 m).
"""
from __future__ import annotations

import math
from collections import defaultdict

R_TERRE_KM = 6371.0088
LAT0 = 48.1  # latitude de référence (centre du département)
M_PAR_DEGRE_LON = 111320.0 * math.cos(math.radians(LAT0))
M_PAR_DEGRE_LAT = 111132.0


def round_coords(coords, ndigits: int = 6):
    """Arrondit récursivement des coordonnées GeoJSON (6 décimales = environ 10 cm)."""
    if isinstance(coords[0], (int, float)):
        return [round(c, ndigits) for c in coords]
    return [round_coords(c, ndigits) for c in coords]


def lines_of(geometry: dict) -> list:
    """Liste des lignes (listes de positions) d'une LineString ou d'une MultiLineString."""
    if geometry["type"] == "LineString":
        return [geometry["coordinates"]]
    if geometry["type"] == "MultiLineString":
        return geometry["coordinates"]
    return []


def line_length_km(line: list) -> float:
    total = 0.0
    for a, b in zip(line, line[1:]):
        lat = math.radians((a[1] + b[1]) / 2)
        dx = math.radians(b[0] - a[0]) * math.cos(lat)
        dy = math.radians(b[1] - a[1])
        total += math.hypot(dx, dy) * R_TERRE_KM
    return total


def geometry_length_km(geometry: dict) -> float:
    return sum(line_length_km(line) for line in lines_of(geometry))


def _to_xy(lon: float, lat: float):
    """Projection plane approchée, en mètres."""
    return lon * M_PAR_DEGRE_LON, lat * M_PAR_DEGRE_LAT


def _distance_point_segment(px: float, py: float, seg) -> float:
    x1, y1, x2, y2 = seg
    dx, dy = x2 - x1, y2 - y1
    longueur2 = dx * dx + dy * dy
    t = 0.0 if longueur2 == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / longueur2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


class SegmentIndex:
    """Index en grille de segments, pour trouver vite le segment le plus proche d'un point.

    Chaque segment est rangé dans toutes les cellules (150 m de côté) que sa boîte englobante touche.
    Pour un point, on ne regarde que sa cellule et les 8 voisines : tout segment à moins de 150 m
    s'y trouve forcément.
    """

    def __init__(self, cell_m: float = 150.0):
        self.cell = cell_m
        self.segments: list = []
        self.grid = defaultdict(list)

    def add_geometry(self, geometry: dict) -> None:
        for line in lines_of(geometry):
            pts = [_to_xy(p[0], p[1]) for p in line]
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                idx = len(self.segments)
                self.segments.append((x1, y1, x2, y2))
                for cx in range(int(min(x1, x2) // self.cell), int(max(x1, x2) // self.cell) + 1):
                    for cy in range(int(min(y1, y2) // self.cell), int(max(y1, y2) // self.cell) + 1):
                        self.grid[(cx, cy)].append(idx)

    def nearest_distance_m(self, lon: float, lat: float):
        """Distance en mètres au segment le plus proche, ou None s'il n'y en a aucun à moins de 150 m."""
        px, py = _to_xy(lon, lat)
        cx, cy = int(px // self.cell), int(py // self.cell)
        best = None
        vus = set()
        for ix in (cx - 1, cx, cx + 1):
            for iy in (cy - 1, cy, cy + 1):
                for idx in self.grid.get((ix, iy), ()):
                    if idx in vus:
                        continue
                    vus.add(idx)
                    d = _distance_point_segment(px, py, self.segments[idx])
                    if best is None or d < best:
                        best = d
        return best
