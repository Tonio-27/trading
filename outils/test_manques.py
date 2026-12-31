#!/usr/bin/env python3
"""Test de outils/manques.py sur les vraies prévisions de essai/ (D-74)."""
import sys
from decimal import Decimal
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from manques import grands_mouvements, categorie

L = grands_mouvements(Path(__file__).parent.parent / "essai", "2026-11-30")
par_id = {l["id"]: l for l in L}
assert par_id["P-0073"]["ecart_points"] == Decimal("11.46") and par_id["P-0073"]["categorie"] == "manqué", par_id["P-0073"]
assert par_id["P-0071"]["categorie"] == "perdu (vente suivie)"         # Microsoft, vendu le 15.12 puis +4.17 pt : la vente a coûté
assert par_id["P-0059"]["categorie"] == "perdu (idée suivie)"          # Microsoft, idée réduite le 10.12
assert par_id["P-0049"]["categorie"] == "bien évité"                   # Partners Group
assert all(abs(l["ecart_points"]) >= Decimal("2.5") for l in L)
assert L == sorted(L, key=lambda l: -abs(l["ecart_points"]))
assert "P-0097" not in par_id                                          # jugée dans l'absolu : exclue
assert grands_mouvements(Path(__file__).parent.parent / "essai", "2027-12-31") == []
assert categorie(Decimal("-3"), "favorable", "ecartee") == "vu favorable à tort, pas suivi"
assert categorie(Decimal("3"), "favorable", "non_proposee") == "vu, pas suivi"
assert categorie(Decimal("-3"), "neutre", "retenue", "vente") == "gagné (vente suivie)"
print("TOUT EST JUSTE")
