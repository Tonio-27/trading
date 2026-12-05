#!/usr/bin/env python3
"""Test de la notation des prévisions, calculé à la main.

Prévision sur Nestlé au cours de CHF 85.55 (relevé d'exemple, cours du 20.11.2026), horizon 30 jours,
seuils +4 % / −4 %, probabilités 40 / 35 / 25.
Un mois plus tard, cours de CHF 90.00 : 90 / 85.55 = +5.20 % → scénario favorable.
Note de Brier : (0.40 − 1)² + 0.35² + 0.25² = 0.36 + 0.1225 + 0.0625 = 0.5450
"""
import json, shutil, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compta, previsions

RELEVE = Path(__file__).parent.parent / "docs/donnees-test/releve-exemple.json"
d = Path(tempfile.mkdtemp())
echecs = []


def attendu(quoi, obtenu, voulu):
    ok = str(obtenu) == str(voulu)
    print(("OK    " if ok else "ÉCHEC ") + f"{quoi} : {obtenu}" + ("" if ok else f" (attendu {voulu})"))
    if not ok:
        echecs.append(quoi)


def lancer(*args):
    try:
        previsions.main(list(args))
    except SystemExit as e:
        return str(e)


base = ["--titre", "CH0038863350", "--nom", "Nestlé", "--horizon-jours", "30", "--seuil-haut", "4", "--seuil-bas", "-4",
        "--p-favorable", "40", "--p-neutre", "35", "--p-defavorable", "25", "--decision", "ecartee"]
compta.maintenant = lambda: datetime(2026, 11, 22, 17, 0, tzinfo=timezone.utc)
lancer("ajouter", str(d), str(RELEVE), *base)
pr = previsions.lire(d / "previsions.jsonl")[0]
attendu("prix de départ pris dans le relevé", pr["prix_depart"], 85.55)
attendu("échéance à 30 jours", pr["echeance"], "20261220")
attendu("doublon refusé", "REFUS" in (lancer("ajouter", str(d), str(RELEVE), *base) or ""), True)
attendu("probabilités ne faisant pas 100 refusées", "REFUS" in (lancer("ajouter", str(d), str(RELEVE), *base[:-6], "--p-neutre", "50", "--p-defavorable", "25", "--decision", "ecartee") or ""), True)
lancer("noter", str(d), str(RELEVE))
attendu("pas de note avant l'échéance", len(previsions.lire(d / "previsions-notes.jsonl")), 0)
# Un mois plus tard : même relevé, daté du 21.12, Nestlé à 90.00 (+5.20 %), référence inchangée → +5.20 points par rapport à la référence
r = json.loads(RELEVE.read_text())
r["releve_utc"] = "2026-12-21T06:45:00Z"
for t in r["titres"]:
    t["date_cours"] = "20261221"   # titre et référence du même jour : la prévision sur Nestlé est jugée par rapport à la référence (C-01)
    if t["id"] == "CH0038863350":
        t["cloture"] = 90.0
(d / "plus-tard.json").write_text(json.dumps(r))
compta.maintenant = lambda: datetime(2026, 12, 21, 7, 0, tzinfo=timezone.utc)
lancer("noter", str(d), str(d / "plus-tard.json"))
n = previsions.lire(d / "previsions-notes.jsonl")[0]
attendu("variation réelle", n["variation_pct"], "5.20")
attendu("scénario arrivé", n["arrive"], "favorable")
attendu("note de Brier", n["brier"], "0.5450")
lancer("noter", str(d), str(d / "plus-tard.json"))
attendu("une prévision n'est notée qu'une fois", len(previsions.lire(d / "previsions-notes.jsonl")), 1)

# Import depuis les fichiers des agents. Exemple calculé à la main :
#   pari « hausse » sur Nestlé parti de 85.55 ; clôture suivante 90.00 → +5.20 % → juste
#   pari « baisse » sur Novartis parti de 127.76 ; clôture suivante inchangée (127.76) → 0.00 % → faux
#   prévision à 7 jours sur la référence, seuils +2 / −2, probabilités 30 / 40 / 30
compta.maintenant = lambda: datetime(2026, 11, 22, 17, 0, tzinfo=timezone.utc)
(d / "veille.md").write_text("Texte libre\nPARI : CH0038863350 ; Nestlé ; hausse\n- `PARI : CH0012005267 ; Novartis ; baisse`\nPARI : IE00B4L5Y983 ; ETF MSCI World ; hausse\n")
(d / "analyse.md").write_text("PRÉVISION : IE00B4L5Y983 ; ETF MSCI World ; horizon 7 jours ; favorable si ≥ +2 % ; défavorable si ≤ −2 % ; probabilités 30 / 40 / 30 ; statut marche\n"
                              "PRÉVISION : CH0012032113 ; Roche ; horizon 7 jours ; favorable si ≥ +2,5 % ; défavorable si ≤ -2 % ; probabilités 30 / 50 / 20 ; statut ecartee\n"
                              "**PRÉVISION : AAPL ; Apple ; horizon 60 jours ; favorable si ≥ +6 % ; défavorable si ≤ −5 % ; probabilités 40 / 35 / 25 ; statut idee**\n")
attendu("idée sans décision du Gérant refusée", "sans décision" in (lancer("importer", str(d), str(RELEVE), str(d / "veille.md"), str(d / "analyse.md")) or ""), True)
attendu("import refusé = rien d'enregistré", len(previsions.lire(d / "previsions.jsonl")), 1)
lancer("importer", str(d), str(RELEVE), str(d / "veille.md"), str(d / "analyse.md"), "--decision", "AAPL=retenue")
pv = previsions.lire(d / "previsions.jsonl")
attendu("3 prévisions importées", len(pv), 4)
attendu("statut « ecartee » de l'analyste", [x["decision"] for x in pv if x["titre"] == "CH0012032113"], ["non_proposee"])
attendu("seuil avec virgule lu correctement", [x["seuil_haut_pct"] for x in pv if x["titre"] == "CH0012032113"], [2.5])
attendu("3 paris importés", len(previsions.lire(d / "paris.jsonl")), 3)
attendu("types de paris", [x["type"] for x in previsions.lire(d / "paris.jsonl")], ["relatif", "relatif", "marche"])
lancer("importer", str(d), str(RELEVE), str(d / "veille.md"), str(d / "analyse.md"), "--decision", "AAPL=retenue")
attendu("second import sans doublon", (len(previsions.lire(d / "previsions.jsonl")), len(previsions.lire(d / "paris.jsonl"))), (4, 3))
(d / "mauvais.md").write_text("PRÉVISION : AAPL ; Apple ; horizon 60 jours ; probabilités 40 / 35 / 25\n")
attendu("ligne mal formée refusée", "mal formée" in (lancer("importer", str(d), str(RELEVE), str(d / "mauvais.md")) or ""), True)
compta.maintenant = lambda: datetime(2026, 12, 21, 7, 0, tzinfo=timezone.utc)
r2 = json.loads((d / "plus-tard.json").read_text())
for t in r2["titres"]:
    t["date_cours"] = "20261221"   # titre et référence notés sur le même jour de cours
(d / "plus-tard-2.json").write_text(json.dumps(r2))
lancer("noter", str(d), str(d / "plus-tard-2.json"))
# Relevé plus tard : Nestlé 85.55 → 90.00 (+5.20 %), référence inchangée (0.00 %) → Nestlé +5.20 % par rapport au marché.
notes_paris = {n["titre"]: n for n in previsions.lire(d / "paris-notes.jsonl")}
attendu("Nestlé jugé par rapport au marché : +5.20 points", notes_paris["CH0038863350"].get("variation_relative_pct"), "5.20")
attendu("pari de marché hausse sur l'ETF inchangé : faux", notes_paris["IE00B4L5Y983"]["juste"], False)
pn = {n["titre"]: n["juste"] for n in previsions.lire(d / "paris-notes.jsonl")}
attendu("pari hausse Nestlé juste (+5.20 %)", pn["CH0038863350"], True)
attendu("pari baisse Novartis faux (0.00 %)", pn["CH0012005267"], False)

# C-01 : prévision relative. Roche (ecartee) partie de 402.60, référence partie de 134.82 (relevé d'exemple).
# Dans plus-tard-2 : Roche inchangée (0.00 %), référence inchangée (0.00 %) → écart 0.00 → neutre (seuils +2.5 / −2).
pv = {x["titre"]: x for x in previsions.lire(d / "previsions.jsonl")}
attendu("prévision sur Roche enregistrée comme relative", pv["CH0012032113"]["type"], "relatif")
attendu("prévision sur la référence enregistrée comme marché", pv["IE00B4L5Y983"]["type"], "marche")
nt = {x["titre"]: x for x in previsions.lire(d / "previsions-notes.jsonl")}
attendu("Roche notée par rapport à la référence", (nt["CH0012032113"]["type"], nt["CH0012032113"]["variation_pct"], nt["CH0012032113"]["arrive"]), ("relatif", "0.00", "neutre"))
attendu("bilan des prévisions écrit pour l'analyste", (d / "previsions-bilan.md").exists(), True)
shutil.rmtree(d)
print(f"\n{'TOUT EST JUSTE' if not echecs else str(len(echecs)) + ' ÉCHEC(S)'}")
sys.exit(1 if echecs else 0)
