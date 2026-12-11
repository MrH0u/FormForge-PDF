#!/usr/bin/env python3
"""Crée un faux document scanné + sa configuration de champs, pour essayer l'outil."""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

LARGEUR, HAUTEUR = A4
DOSSIER = Path(__file__).resolve().parent / "exemples"


def en_haut(y_depuis_le_haut: float) -> float:
    return HAUTEUR - y_depuis_le_haut


def creer_document(chemin: Path) -> None:
    c = canvas.Canvas(str(chemin), pagesize=A4)
    c.setTitle("Fiche d'inscription (document d'exemple)")
    gris = HexColor("#7A7A7A")

    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(LARGEUR / 2, en_haut(70), "FICHE D'INSCRIPTION")
    c.setFont("Helvetica", 9)
    c.setFillColor(gris)
    c.drawCentredString(LARGEUR / 2, en_haut(92), "Document d'exemple — remplacez-le par votre propre scan")
    c.setFillColor(HexColor("#000000"))

    lignes = [
        ("Nom :", 130),
        ("Prénom :", 180),
        ("Date de naissance :", 230),
        ("Adresse :", 280),
        ("Téléphone :", 330),
    ]
    c.setFont("Helvetica", 12)
    for libelle, y in lignes:
        c.drawString(60, en_haut(y), libelle)
        c.setStrokeColor(gris)
        c.setLineWidth(0.6)
        c.line(130, en_haut(y + 14), 490, en_haut(y + 14))

    c.drawString(60, en_haut(380), "Remarques :")
    c.setStrokeColor(gris)
    c.rect(130, en_haut(462), 360, 84, stroke=1, fill=0)

    c.drawString(60, en_haut(510), "Signature :")
    c.line(130, en_haut(540), 400, en_haut(540))

    c.setFont("Helvetica-Oblique", 8)
    c.setFillColor(gris)
    c.drawCentredString(LARGEUR / 2, 30, "Exemple généré par creer_exemple.py")
    c.showPage()
    c.save()


def norm(x: float, y: float, largeur: float, hauteur: float) -> dict:
    return {
        "x": round(x / LARGEUR, 4),
        "y": round(y / HAUTEUR, 4),
        "largeur": round(largeur / LARGEUR, 4),
        "hauteur": round(hauteur / HAUTEUR, 4),
    }


def creer_champs(chemin: Path) -> None:
    definitions = [
        ("champ_1", "Nom", 130, 112, 290, 26, "texte"),
        ("champ_2", "Prénom", 130, 162, 290, 26, "texte"),
        ("champ_3", "Date de naissance", 200, 212, 160, 26, "texte"),
        ("champ_4", "Adresse", 130, 262, 360, 26, "texte"),
        ("champ_5", "Téléphone", 160, 312, 230, 26, "texte"),
        ("champ_6", "Remarques", 132, 380, 356, 80, "multiline"),
        ("champ_7", "Signature", 130, 492, 270, 44, "texte"),
    ]
    champs = []
    for nom, libelle, x, y, largeur, hauteur, type_champ in definitions:
        champ = {"page": 1, "nom": nom, "libelle": libelle,
                 "type": type_champ, "obligatoire": False, "valeur": ""}
        champ.update(norm(x, y, largeur, hauteur))
        champs.append(champ)

    chemin.write_text(
        json.dumps({"titre": "Fiche d'inscription", "champs": champs},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def main() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    creer_document(DOSSIER / "document_exemple.pdf")
    creer_champs(DOSSIER / "champs_exemple.json")
    print(f"Exemple créé dans {DOSSIER}")


if __name__ == "__main__":
    main()
