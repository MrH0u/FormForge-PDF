#!/usr/bin/env python3
"""Transforme un document scanné (PDF ou image) en pages PNG prêtes à être annotées.

Usage :
    python preparer.py mon_scan.pdf images/
    python preparer.py page1.jpg images/
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import pymupdf
from PIL import Image

EXTENSIONS_IMAGE = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}


def preparer(source: Path, dossier_sortie: Path, dpi: int = 150) -> None:
    source = source.expanduser().resolve()
    dossier_sortie = dossier_sortie.expanduser().resolve()

    if not source.is_file():
        raise SystemExit(f"Fichier introuvable : {source}")
    extension = source.suffix.lower()
    if extension != ".pdf" and extension not in EXTENSIONS_IMAGE:
        raise SystemExit(
            "Format non pris en charge. Utilisez un PDF ou une image "
            "(png, jpg, tif, bmp, webp)."
        )

    # On repart d'un dossier propre pour ne pas mélanger deux documents.
    if dossier_sortie.exists():
        shutil.rmtree(dossier_sortie)
    dossier_sortie.mkdir(parents=True)

    pages: list[dict] = []

    if extension == ".pdf":
        document = pymupdf.open(source)
        matrice = pymupdf.Matrix(dpi / 72, dpi / 72)
        for numero, page in enumerate(document, start=1):
            pixmap = page.get_pixmap(matrix=matrice, alpha=False)
            nom = f"page-{numero:03d}.png"
            pixmap.save(dossier_sortie / nom)
            pages.append(
                {"image": nom, "largeur": pixmap.width, "hauteur": pixmap.height}
            )
        document.close()
    else:
        image = Image.open(source)
        if image.mode != "RGB":
            image = image.convert("RGB")
        nom = "page-001.png"
        image.save(dossier_sortie / nom, "PNG")
        pages.append({"image": nom, "largeur": image.width, "hauteur": image.height})

    manifeste = {
        "source": source.name,
        "dpi": dpi,
        "pages": pages,
    }
    (dossier_sortie / "manifest.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(f"{len(pages)} page(s) écrite(s) dans {dossier_sortie}")
    for numero, page in enumerate(pages, start=1):
        print(f"  page {numero} : {page['largeur']} x {page['hauteur']} px")


def main() -> None:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("source", type=Path, help="PDF ou image scannée")
    analyseur.add_argument("sortie", type=Path, nargs="?", default=Path("images"),
                           help="dossier de sortie (défaut : images/)")
    analyseur.add_argument("--dpi", type=int, default=150,
                           help="résolution pour un PDF (défaut : 150)")
    arguments = analyseur.parse_args()
    preparer(arguments.source, arguments.sortie, arguments.dpi)


if __name__ == "__main__":
    main()
