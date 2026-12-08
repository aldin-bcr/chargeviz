"""Schéma commun du fichier final : une seule liste de champs pour toutes les sources.

Quand une source ne fournit pas une valeur, le champ vaut None (null dans le GeoJSON).
Rien n'est inventé ni estimé.
"""
from __future__ import annotations

# Ordre des champs dans chaque objet du fichier.
ORDRE = [
    "type_objet", "id", "source",
    "route", "libelle", "commune",
    "annee", "derniere_annee_comptage",
    "tmja_tv", "tmja_pl", "pl_pct",
    "type_comptage", "duree_comptage_semaines", "fiabilite_classe",
    "v85_tv", "v_moy_tv",
    "debit_pointe_matin_tv", "debit_pointe_soir_tv",
    "recoupe_cd35",
    "licence",
]

# Explication de chaque champ, recopiée dans le fichier final (bloc "champs").
CHAMPS = {
    "type_objet": "section (ligne : tronçon de route du Département) ou station (point : compteur de Rennes Métropole)",
    "id": "identifiant unique : préfixe de la source + identifiant d'origine",
    "source": "identifiant de la source (voir le bloc 'sources')",
    "route": "nom de la route (ex. D82, N12), sections seulement",
    "libelle": "début et fin de la section, sections seulement",
    "commune": "commune indiquée par la source, sections seulement",
    "annee": "année de référence de la valeur de trafic",
    "derniere_annee_comptage": "année du dernier comptage réel (peut être plus ancienne que 'annee' pour les sections)",
    "tmja_tv": "trafic moyen journalier annuel, tous véhicules (véhicules par jour)",
    "tmja_pl": "trafic moyen journalier annuel, poids lourds (véhicules par jour)",
    "pl_pct": "part des poids lourds en % (fournie pour les sections, calculée pour les stations)",
    "type_comptage": "permanent ou temporaire, sections seulement",
    "duree_comptage_semaines": "durée du comptage en semaines (0,1 = une journée), stations seulement",
    "fiabilite_classe": "d'après la durée du comptage : 1 = 1 semaine ou moins, 2 = de 1 à 18 semaines, 3 = de 18 à 35 semaines, 4 = plus de 35 semaines. Stations seulement",
    "v85_tv": "vitesse sous laquelle roulent 85 % des véhicules, km/h (pour les sections : déduit du nom du champ source, non documenté)",
    "v_moy_tv": "vitesse moyenne, km/h (pour les sections : déduit du nom du champ source, non documenté)",
    "debit_pointe_matin_tv": "débit moyen en heure pleine du matin (8h-9h, hors week-end), véhicules par heure, stations seulement",
    "debit_pointe_soir_tv": "débit moyen en heure pleine du soir (17h-18h, hors week-end), véhicules par heure, stations seulement",
    "recoupe_cd35": "vrai si la station est à 25 m ou moins d'un tronçon du Département : les deux sources se recoupent. Stations seulement",
    "licence": "licence de la source : LO-2.0 (Licence Ouverte 2.0) ou ODbL-1.0",
}


def proprietes_vides() -> dict:
    return {nom: None for nom in ORDRE}
