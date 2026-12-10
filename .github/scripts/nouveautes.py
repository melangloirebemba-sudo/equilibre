"""Met à jour index.html d'après la dernière release : version, taille, date et nouveautés.

Usage : python nouveautes.py release.json index.html
release.json est la réponse de l'API GitHub « releases/latest ».
Seuls les passages placés entre les repères <!-- auto:... --> sont réécrits.
"""

import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone

MOIS = ("janvier février mars avril mai juin juillet août septembre octobre novembre décembre").split()

# Parties de la description qui ne sont pas des nouveautés.
HORS_SUJET = re.compile(r"^(quel fichier|installation|besoin d.aide|contact|comment (installer|mettre))", re.I)
CORRECTIONS = re.compile(r"^(corrections?|bugs?|problèmes? corrigés?)\b", re.I)

# Première icône dont un mot apparaît dans le titre, sinon dans le texte.
ICONES = [
    (r"frais|pourcentage|taux", '<circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/><path d="M19 5 5 19"/>'),
    (r"envoyer|envoi", '<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4Z"/>'),
    (r"rappel|notification|alerte", '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a2 2 0 0 0 3.4 0"/>'),
    (r"mot de passe|protég|sécurit|\bpin\b|chiffr", '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>'),
    (r"mises? à jour|télécharge|export|import|sauvegarde", '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>'),
    (r"rapport|graphique|statistique", '<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/>'),
    (r"budget|objectif|épargne", '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1"/>'),
    (r"compte|solde|mobile money|banque", '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/><path d="M16 15h2"/>'),
    (r"dette|prêt|tontine|communauté|contact", '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2"/><path d="M16 3.1a4 4 0 0 1 0 7.8"/>'),
]
ICONE_PAR_DEFAUT = '<path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.8l-5.4 2.9 1.1-6.1L3.2 9.4l6.1-.8Z"/>'


def texte_simple(markdown):
    """Retire la mise en forme Markdown : le résultat sera échappé pour le HTML."""
    texte = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", markdown)
    return re.sub(r"\*\*|__|`", "", texte).strip()


def element(ligne):
    """« **Titre** : texte » donne (titre, texte) ; le titre est vide s'il n'y en a pas."""
    gras = re.match(r"^\*\*(.+?)\*\*\s*:?\s*(.*)$", ligne)
    if gras:
        titre, texte = gras.groups()
        # « **Vos 5 sauvegardes** sont conservées » : la phrase reste entière.
        if texte and texte[0].islower() and not re.match(r"^\*\*.+?\*\*\s*:", ligne):
            texte = f"{titre} {texte}"
    else:
        court = re.match(r"^([^:.]{3,60}?)\s*:\s+(.+)$", ligne)
        titre, texte = court.groups() if court else ("", ligne)
    titre, texte = texte_simple(titre).rstrip(" :"), texte_simple(texte)
    return titre, texte[:1].upper() + texte[1:]


def lire_notes(notes):
    """Sépare la description en (nouveautés, corrections)."""
    listes = {"nouveautes": [], "corrections": []}
    paragraphes = []
    partie = "nouveautes"
    for brute in notes.replace("\r\n", "\n").split("\n"):
        ligne = brute.strip()
        if not ligne or ligne.startswith(">"):
            continue
        puce = re.match(r"^[-*+]\s+(.*)$", ligne)
        if puce:
            if partie:
                listes[partie].append(element(puce.group(1)))
            continue
        titre = texte_simple(ligne.lstrip("#")).rstrip(" :?")
        # Un intertitre est court et n'est pas suivi d'un texte sur la même ligne.
        intertitre = len(titre) < 40 and " : " not in titre
        if intertitre and HORS_SUJET.match(titre):
            partie = None
        elif intertitre and CORRECTIONS.match(titre):
            partie = "corrections"
        elif ligne.startswith("#"):
            partie = "nouveautes"
        elif partie == "nouveautes":
            paragraphes.append(element(ligne))
    # Description sans liste à puces : on prend les paragraphes « Titre : texte ».
    if not listes["nouveautes"] and not listes["corrections"]:
        listes["nouveautes"] = [e for e in paragraphes if e[0]]
    return listes["nouveautes"], listes["corrections"]


def icone(titre, texte):
    for source in (titre, texte):
        for mots, dessin in ICONES:
            if re.search(mots, source, re.I):
                return dessin
    return ICONE_PAR_DEFAUT


def carte(titre, texte):
    lignes = [
        '      <div class="card">',
        '        <div class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round">{icone(titre, texte)}</svg></div>',
    ]
    if titre:
        lignes.append(f"        <h3>{html.escape(titre)}</h3>")
    if texte:
        lignes.append(f"        <p>{html.escape(texte)}</p>")
    return "\n".join(lignes + ["      </div>"])


def section(version, date, lien, notes):
    nouveautes, corrections = lire_notes(notes)
    lignes = [
        f"    <h2>Nouveautés de la version {html.escape(version)}</h2>",
        f'    <p class="lead">Publiée le {date}.</p>',
    ]
    if nouveautes:
        lignes += ['    <div class="grid">', *(carte(*e) for e in nouveautes), "    </div>"]
    if corrections:
        lignes += [
            # Sans nouveauté, les corrections sont l'essentiel : on les montre d'emblée.
            f'    <details class="fixes"{"" if nouveautes else " open"}>',
            "      <summary>Corrections de cette version</summary>",
            "      <ul>",
            *(
                f"        <li>{f'<b>{html.escape(t)}</b> : ' if t and not x.startswith(t) else ''}{html.escape(x)}</li>"
                for t, x in corrections
            ),
            "      </ul>",
            "    </details>",
        ]
    lignes.append(f'    <p class="more"><a href="{html.escape(lien)}">Lire la description complète de la version</a></p>')
    return "\n".join(lignes)


def remplacer(page, nom, contenu):
    motif = re.compile(rf"(<!-- auto:{nom} -->).*?(<!-- /auto:{nom} -->)", re.S)
    page, nombre = motif.subn(lambda m: m.group(1) + contenu + m.group(2), page)
    if nombre != 1:
        sys.exit(f"Repère « auto:{nom} » introuvable ou en double dans la page.")
    return page


def mettre_a_jour(release, page):
    version = re.sub(r"^[vV]", "", release["tag_name"])
    apk = next((a for a in release.get("assets", []) if a["name"].lower() == "equilibre.apk"), None)
    if apk is None:
        sys.exit("La release ne contient pas equilibre.apk : le site n'est pas modifié.")
    # Heure de Brazzaville (UTC+1).
    jour = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00")).astimezone(
        timezone(timedelta(hours=1))
    )
    date = f"{'1er' if jour.day == 1 else jour.day} {MOIS[jour.month - 1]} {jour.year}"
    page = remplacer(
        page,
        "version",
        f"Version {html.escape(version)}, {apk['size'] / 1048576:.0f} Mo, publiée le {date}, "
        "Android 7.0 ou plus récent",
    )
    return remplacer(
        page, "nouveautes", "\n" + section(version, date, release["html_url"], release.get("body") or "") + "\n    "
    )


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fichier:
        derniere = json.load(fichier)
    with open(sys.argv[2], encoding="utf-8", newline="") as fichier:
        origine = fichier.read()
    fin_de_ligne = "\r\n" if "\r\n" in origine else "\n"
    resultat = mettre_a_jour(derniere, origine.replace("\r\n", "\n"))
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as fichier:
        fichier.write(resultat.replace("\n", fin_de_ligne))
    print(f"Page à jour pour {derniere['tag_name']}.")
