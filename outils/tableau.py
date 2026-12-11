#!/usr/bin/env python3
"""Prépare les données du tableau de bord à partir du journal, de l'état et de la performance.
Usage : python3 outils/tableau.py DOSSIER   → écrit DOSSIER/tableau.json (fichier dérivé, recréé à chaque fois)."""
import csv, json, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compta

d = Path(sys.argv[1])
config = json.loads((Path(__file__).parent.parent / "equipe/config.json").read_text())
etat = json.loads((d / "etat.json").read_text())
journal = compta.lire_journal(d)
# Seule comparaison (décision d'Antoine du 11.12.2026, D-71) : depuis que les agents sont investis,
# c'est-à-dire depuis la clôture du jour `comparaison_depuis` de equipe/config.json. Tout est rebasé à 0 % ce jour-là.
base_jour = config["comparaison_depuis"]
lignes = list(csv.DictReader(open(d / "performance.csv")))
base = next(r for r in lignes if r["date_cours"] == base_jour)
pd = lambda v, b: float((Decimal(str(v)) / Decimal(str(b)) * 100 - 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

# Portefeuille « deux poches » : une part suit les agents, le reste l'ETF de référence, rebasés au même jour.
part = Decimal(str(config.get("deux_poches_part_agents", 0.5)))
pa = lambda v: pd(v, base["valeur_agents_chf"])
pr = lambda v: pd(v, base["valeur_reference_chf"])
pm = lambda a, r: float((part * Decimal(str(pa(a))) + (1 - part) * Decimal(str(pr(r)))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

performance = [{"date": r["date_cours"], "agents_pct": pa(r["valeur_agents_chf"]), "reference_pct": pr(r["valeur_reference_chf"]),
                "mixte_pct": pm(r["valeur_agents_chf"], r["valeur_reference_chf"]),
                "agents_chf": float(r["valeur_agents_chf"]), "reference_chf": float(r["valeur_reference_chf"])}
               for r in lignes if r["date_cours"] >= base_jour]

total = Decimal(etat["agents"]["valeur_chf"])
positions = [{"nom": p["nom"], "quantite": p["quantite"], "cours": p["cloture"], "monnaie": p["monnaie"],
              "valeur_chf": float(p["valeur_chf"]),
              "poids_pct": float((Decimal(p["valeur_chf"]) / total * 100).quantize(Decimal("0.1")))}
             for p in etat["agents"]["positions"]]
positions.append({"nom": "Liquidités", "quantite": None, "cours": None, "monnaie": "CHF",
                  "valeur_chf": float(etat["agents"]["liquidites_chf"]),
                  "poids_pct": float((Decimal(etat["agents"]["liquidites_chf"]) / total * 100).quantize(Decimal("0.1")))})
positions.sort(key=lambda p: -p["valeur_chf"])

ordres = {l["id"]: l for l in journal if l["type"] == "ordre" and l["portefeuille"] == "agents"}
suites = {l["ordre"]: l for l in journal if l["type"] in ("execution", "rejet")}
operations = []
for i, o in ordres.items():
    s = suites.get(i)
    ligne = {"ordre": i, "date_decision": o["date_decision"], "sens": o["sens"], "nom": o["nom"], "quantite": o["quantite"],
             "statut": "en attente", "date_execution": None, "prix": None, "monnaie": None, "montant_chf": None, "frais_chf": None,
             "justification": o["justification"]}
    if s and s["type"] == "execution":
        dc = s["date_cours"]
        frais = Decimal(s["commission_chf"]) + Decimal(s["frais_change_chf"]) + Decimal(s["timbre_chf"])
        ligne.update(statut="exécuté", quantite=s.get("quantite", o["quantite"]), date_execution=f"{dc[:4]}-{dc[4:6]}-{dc[6:]}", prix=s["prix"], monnaie=s["monnaie"],
                     montant_chf=float(s["montant_chf"]), frais_chf=float(frais))
    elif s:
        ligne.update(statut="rejeté", justification=f"Rejeté : {s['raison']}")
    operations.append(ligne)
operations.reverse()

routines = {"ok": 0, "panne": 0}
f = d / "routines.csv"
if f.exists():
    with open(f) as h:
        for r in csv.DictReader(h):
            routines[r["statut"]] += 1

va, vr = etat["agents"]["valeur_chf"], etat["reference"]["valeur_chf"]
resume = [{
    "date": etat["date_cours"], "phase": config["phase"], "debut_compteur": config.get("debut_compteur"), "depuis_date": base_jour,
    "valeur_agents_chf": float(va), "perf_agents_pct": pa(va),
    "valeur_reference_chf": float(vr), "perf_reference_pct": pr(vr),
    "valeur_mixte_chf": float((part * Decimal(va) + (1 - part) * Decimal(vr)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
    "perf_mixte_pct": pm(va, vr), "part_agents_pct": float(part * 100),
    "ecart_points": round(pa(va) - pr(vr), 2), "objectif_points": 2.0,
    "liquidites_chf": float(etat["agents"]["liquidites_chf"]), "frais_cumules_chf": float(etat["agents"]["frais_cumules_chf"]),
    "positions": len(etat["agents"]["positions"]), "ordres_en_attente": sum(1 for o in operations if o["statut"] == "en attente"),
    "operations_executees": sum(1 for o in operations if o["statut"] == "exécuté"),
    "routines_reussies": routines["ok"], "routines_en_panne": routines["panne"],
}]
(d / "tableau.json").write_text(json.dumps({"resume": resume, "performance": performance, "positions": positions,
                                           "operations": operations}, ensure_ascii=False, indent=1) + "\n")
print(f"Tableau de bord : données écrites dans {d / 'tableau.json'} ({len(performance)} jour(s), {len(positions)} ligne(s), {len(operations)} opération(s))")
