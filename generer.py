#!/usr/bin/env python3
"""Crée un PDF remplissable : image du document scanné + zones de texte.

Usage :
    python generer.py --images images/ --champs champs.json -o formulaire.pdf
"""

from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

A4_PORTRAIT = A4
A4_PAYSAGE = landscape(A4)


def charger_config(chemin: Path) -> dict:
    config = json.loads(chemin.read_text(encoding="utf-8"))
    if not isinstance(config.get("champs"), list):
        raise SystemExit("champs.json : clé 'champs' absente ou invalide.")
    return config


def taille_page(manifest: dict, numero: int) -> tuple[float, float]:
    """A4 portrait ou paysage selon l'orientation du scan."""
    page = manifest["pages"][numero - 1]
    return A4_PAYSAGE if page["largeur"] > page["hauteur"] else A4_PORTRAIT


def dessiner_fond(manifest: dict, dossier_images: Path) -> BytesIO:
    """PDF contenant uniquement les images du scan, une image par page."""
    tampon = BytesIO()
    document = canvas.Canvas(tampon, pagesize=A4_PORTRAIT)
    for numero, page in enumerate(manifest["pages"], start=1):
        largeur, hauteur = taille_page(manifest, numero)
        document.setPageSize((largeur, hauteur))
        document.drawImage(
            str(dossier_images / page["image"]),
            0, 0, width=largeur, height=hauteur,
            preserveAspectRatio=False,
        )
        document.showPage()
    document.save()
    tampon.seek(0)
    return tampon


def dessiner_champs(config: dict, manifest: dict) -> BytesIO:
    """PDF contenant uniquement les widgets AcroForm (le calque)."""
    tampon = BytesIO()
    document = canvas.Canvas(tampon, pagesize=A4_PORTRAIT)
    formulaire = document.acroForm
    noms_vus: set[str] = set()
    champs_par_page: dict[int, list[tuple[int, dict]]] = {
        numero: [] for numero in range(1, len(manifest["pages"]) + 1)
    }

    for rang, champ in enumerate(config["champs"], start=1):
        numero = int(champ.get("page", 1))
        if numero not in champs_par_page:
            raise SystemExit(f"Champ #{rang} : page {numero} inexistante.")
        nom = str(champ.get("nom") or f"champ_{rang}")
        if nom in noms_vus:
            raise SystemExit(f"Nom de champ dupliqué : {nom}")
        noms_vus.add(nom)
        champs_par_page[numero].append((rang, champ))

    for numero, champs in champs_par_page.items():
        page_largeur, page_hauteur = taille_page(manifest, numero)
        document.setPageSize((page_largeur, page_hauteur))
        for rang, champ in champs:
            nom = str(champ.get("nom") or f"champ_{rang}")
            x, y = float(champ["x"]), float(champ["y"])
            largeur, hauteur = float(champ["largeur"]), float(champ["hauteur"])
            if not (0 <= x and 0 <= y and x + largeur <= 1 and y + hauteur <= 1):
                raise SystemExit(
                    f"Champ '{nom}' : les coordonnées doivent rester dans la page "
                    "(x, y, largeur, hauteur entre 0 et 1)."
                )
            if largeur <= 0 or hauteur <= 0:
                raise SystemExit(f"Champ '{nom}' : largeur et hauteur doivent être > 0.")

            x_pdf = x * page_largeur
            y_pdf = page_hauteur - (y + hauteur) * page_hauteur
            w_pdf = largeur * page_largeur
            h_pdf = hauteur * page_hauteur
            taille_police = float(champ.get("taille_police") or max(8, h_pdf * 0.62))

            drapeaux = []
            if champ.get("type") == "multiline":
                drapeaux.append("multiline")
            if champ.get("obligatoire"):
                drapeaux.append("required")

            formulaire.textfield(
                name=nom,
                tooltip=str(champ.get("libelle") or nom),
                value=str(champ.get("valeur") or ""),
                x=x_pdf,
                y=y_pdf,
                width=w_pdf,
                height=h_pdf,
                borderStyle="solid",
                borderWidth=0,
                borderColor=None,
                fillColor=None,
                textColor=HexColor("#101820"),
                fontName="Helvetica",
                fontSize=taille_police,
                fieldFlags=" ".join(drapeaux),
                maxlen=2000,
                forceBorder=False,
                relative=False,
            )
        document.showPage()

    document.save()
    tampon.seek(0)
    return tampon


def generer(dossier_images: Path, chemin_champs: Path, sortie: Path) -> None:
    dossier_images = dossier_images.expanduser().resolve()
    chemin_champs = chemin_champs.expanduser().resolve()
    sortie = sortie.expanduser().resolve()

    manifeste = json.loads((dossier_images / "manifest.json").read_text(encoding="utf-8"))
    config = charger_config(chemin_champs)

    fond = dessiner_fond(manifeste, dossier_images)
    calque = dessiner_champs(config, manifeste)

    # On clone le calque : c'est lui qui porte le dictionnaire /AcroForm.
    ecrivain = PdfWriter(clone_from=calque)
    if config.get("titre"):
        ecrivain.add_metadata({"/Title": str(config["titre"])})
    fond_reader = PdfReader(fond)
    for index, page in enumerate(ecrivain.pages):
        page.merge_page(fond_reader.pages[index], over=False)

    sortie.parent.mkdir(parents=True, exist_ok=True)
    with sortie.open("wb") as fichier:
        ecrivain.write(fichier)

    champs_pdf = ecrivain.get_fields() or {}
    if len(champs_pdf) != len(config["champs"]):
        raise SystemExit(
            f"Attention : {len(config['champs'])} champ(s) déclaré(s) mais "
            f"{len(champs_pdf)} champ(s) trouvé(s) dans le PDF."
        )
    print(f"PDF remplissable créé : {sortie}")
    print(f"  {len(ecrivain.pages)} page(s), {len(champs_pdf)} champ(s) : "
          + ", ".join(champs_pdf))


def main() -> None:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("--images", type=Path, default=Path("images"),
                           help="dossier créé par preparer.py (défaut : images/)")
    analyseur.add_argument("--champs", type=Path, default=Path("champs.json"),
                           help="fichier de définition des champs")
    analyseur.add_argument("-o", "--sortie", type=Path,
                           default=Path("formulaire_remplissable.pdf"))
    arguments = analyseur.parse_args()
    generer(arguments.images, arguments.champs, arguments.sortie)


if __name__ == "__main__":
    main()
