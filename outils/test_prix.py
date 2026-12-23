#!/usr/bin/env python3
"""Tests de P-07 (outils/prix.py, comparer_releve) sur de vrais relevés de l'essai, sans connexion.
On rejoue chaque relevé comme s'il venait d'être lu, avec dans le dossier seulement les relevés plus anciens."""
import json, shutil, sys, tempfile
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import prix

ESSAI = Path(__file__).resolve().parent.parent / "essai" / "prix"
erreurs = []


def rejouer(nom):
    d = json.loads((ESSAI / nom).read_text())
    tmp = Path(tempfile.mkdtemp())
    for f in sorted(ESSAI.glob("*.json")):
        if f.name < nom:
            shutil.copy(f, tmp / f.name)
    bruts = []
    for t in d["titres"]:
        t = {k: v for k, v in t.items() if k not in ("alertes", "utilisable", "executable", "cloture_precedente_source")}
        bruts.append(t)
    j = date(int(nom[:4]), int(nom[5:7]), int(nom[8:10]))
    res = [prix.controler(p, j) for p in prix.comparer_releve(bruts, tmp)]
    shutil.rmtree(tmp)
    return {t["nom"]: t for t in res}


def verifier(cond, msg):
    if not cond:
        erreurs.append(msg)


# 1. Matin du 23.12 : la clôture précédente suisse est reprise du relevé de la veille (soir du 22.12 : date 22.12 = même séance,
#    donc on remonte au matin du 22.12, séance du 21.12).
r = rejouer("2026-12-23_0645.json")
veille = {t["nom"]: t for t in json.loads((ESSAI / "2026-12-22_0645.json").read_text())["titres"]}
m = r["ETF MSCI World (référence)"]
verifier(m["cloture_precedente"] == veille["ETF MSCI World (référence)"]["cloture"],
         f"23.12 : clôture précédente de l'ETF {m['cloture_precedente']} au lieu de {veille['ETF MSCI World (référence)']['cloture']}")
verifier(m["utilisable"], "23.12 : l'ETF de référence doit rester utilisable")
verifier(m["cloture"] == 139.34, "23.12 : le cours de clôture ne doit jamais être changé")
n_ok = sum(1 for t in r.values() if t["utilisable"])
verifier(n_ok >= 41, f"23.12 : seulement {n_ok} titres utilisables (trop de fausses alertes)")
print(f"23.12 matin : ETF clôture précédente {m['cloture_precedente']} ({m.get('cloture_precedente_source')}), {n_ok} utilisables sur {len(r)}")

# 2. Soir du 14.12 : l'ETF Euro Stoxx 50 n'a pas bougé (238.05 = 238.05) : remarque, sans blocage.
#    Soir du 3.12 : l'ETF de référence a clôturé au même cours que la veille (141.6) alors qu'il était échangé : il doit rester exécutable.
r = rejouer("2026-12-14_2140.json")
verifier(r["ETF Euro Stoxx 50"].get("remarques"), "14.12 : l'ETF Euro Stoxx 50 inchangé doit porter une remarque")
verifier(r["ETF MSCI World (référence)"]["executable"], "14.12 : l'ETF de référence doit rester exécutable")
print("14.12 soir : Euro Stoxx 50 ->", r["ETF Euro Stoxx 50"].get("remarques"))
r = rejouer("2026-12-03_2140.json")
verifier(r["ETF MSCI World (référence)"]["executable"], "3.12 : l'ETF de référence, inchangé mais échangé, doit rester exécutable")

# 3. Relevés du 7 et 8.12 : l'ETF santé européenne (dernier cours le 4.12) doit être non utilisable.
for nom in ("2026-12-07_2140.json", "2026-12-08_2140.json"):
    r = rejouer(nom)
    s = r.get("ETF santé européenne (STOXX 600)")
    if s:
        verifier(not s["utilisable"], f"{nom} : l'ETF santé européenne doit être non utilisable")
        print(nom, ": santé européenne ->", s["alertes"])

# 4. Cas construit : premier relevé (aucun relevé antérieur) : clôture précédente laissée vide, pas de fausse alerte.
p = [{"nom": "A", "id": "X", "cloture": 10.0, "cloture_precedente": 10.0, "ouverture": None, "date_cours": "20261222"},
     {"nom": "B", "id": "Y", "cloture": 20.0, "cloture_precedente": 19.0, "ouverture": 19.5, "date_cours": "20261222"}]
tmp = Path(tempfile.mkdtemp())
res = {t["nom"]: prix.controler(t, date(2026, 12, 23)) for t in prix.comparer_releve(p, tmp)}
verifier(res["A"]["cloture_precedente"] is None and res["A"]["utilisable"], "premier relevé : clôture précédente vide, titre utilisable")
verifier(res["B"]["executable"], "premier relevé : titre normal exécutable")
shutil.rmtree(tmp)

if erreurs:
    print("ERREURS :"); [print(" -", e) for e in erreurs]; sys.exit(1)
print("TOUT EST JUSTE")
