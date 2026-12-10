"""Crée version.json, que l'application lit pour savoir si une mise à jour existe.

Usage : python version_json.py release.json version.json [version.json déjà publié]
release.json est la réponse de l'API GitHub « releases/latest ».
N'écrit rien si le fichier déjà publié est à jour.
"""

import json
import os
import sys

# L'application propose le premier, ou le deuxième sur les téléphones 32 bits.
OBLIGATOIRES = ("equilibre.apk", "equilibre-32bits.apk")


def contenu(release):
    apks = [
        {cle: fichier.get(cle) for cle in ("name", "size", "digest", "browser_download_url")}
        for fichier in release.get("assets", [])
        if fichier["name"].endswith(".apk") and fichier.get("state") == "uploaded"
    ]
    manquants = [nom for nom in OBLIGATOIRES if nom not in {apk["name"] for apk in apks}]
    if manquants:
        sys.exit(
            f"::error::Fichier absent de la release {release['tag_name']} : {', '.join(manquants)}. "
            "Ajoutez-le, puis relancez « Nouveautés du site » depuis l'onglet Actions."
        )
    return {
        "tag_name": release["tag_name"],
        "published_at": release["published_at"],
        "body": release.get("body") or "",
        "assets": sorted(apks, key=lambda apk: apk["name"]),
    }


def lire(chemin):
    try:
        with open(chemin, encoding="utf-8") as fichier:
            return json.load(fichier)
    except (OSError, ValueError):
        return None


if __name__ == "__main__":
    nouveau = contenu(lire(sys.argv[1]))
    if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) and lire(sys.argv[3]) == nouveau:
        print("version.json est déjà à jour.")
    else:
        with open(sys.argv[2], "w", encoding="utf-8") as fichier:
            json.dump(nouveau, fichier, ensure_ascii=False, indent=2)
        print(f"version.json créé pour {nouveau['tag_name']}.")
