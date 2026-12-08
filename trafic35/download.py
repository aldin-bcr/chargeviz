"""Téléchargement simple, avec cache local.

Un fichier déjà présent dans data/raw/ n'est pas retéléchargé, sauf avec --refresh.
Uniquement la bibliothèque standard : rien à installer.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from datetime import datetime, timezone

USER_AGENT = "trafic35-pipeline/1.0"
TIMEOUT_S = 300


def get_json(url: str) -> dict:
    """Lit une réponse JSON (petite) : sert à interroger l'API d'un portail."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
        return json.load(resp)


def sha256_of(path: str) -> str:
    """Empreinte du fichier : permet de savoir exactement quelles données ont servi."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def download(url: str, dest: str, refresh: bool = False) -> dict:
    """Télécharge `url` vers `dest` (sauf si `dest` existe déjà). Retourne des infos de provenance."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    from_cache = os.path.exists(dest) and not refresh
    if not from_cache:
        tmp = dest + ".part"  # on écrit dans un fichier temporaire : pas de fichier à moitié téléchargé
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp, open(tmp, "wb") as out:
            while True:
                block = resp.read(1024 * 1024)
                if not block:
                    break
                out.write(block)
        os.replace(tmp, dest)
    mtime = datetime.fromtimestamp(os.path.getmtime(dest), timezone.utc)
    return {
        "fichier_local": dest,
        "taille_octets": os.path.getsize(dest),
        "sha256": sha256_of(dest),
        "fichier_local_date": mtime.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "depuis_le_cache": from_cache,
    }
