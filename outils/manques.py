#!/usr/bin/env python3
"""Grands mouvements des titres suivis par rapport à l'ETF de référence (D-74).

Liste les prévisions notées « relatif » dont le titre a fait au moins +SEUIL points de mieux, ou −SEUIL de moins, que l'ETF
sur l'horizon de la prévision, avec ce que l'équipe avait annoncé. Sert à l'autopsie du bilan du vendredi : comprendre les
raisons du mouvement et les signaux qui existaient avant, en positif comme en négatif.

Usage : python3 outils/manques.py DOSSIER [--depuis AAAA-MM-JJ] [--seuil 2.5]
Lecture seule : n'écrit rien.
"""
import argparse, json
from decimal import Decimal
from pathlib import Path


def lire(f):
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def categorie(var, annonce, decision, sens="achat"):
    pris = decision in ("retenue", "reduite")
    if pris and sens == "vente":   # idée de vente suivie : une hausse ensuite nous a coûté, une baisse nous a profité
        return "perdu (vente suivie)" if var > 0 else "gagné (vente suivie)"
    if var > 0:
        if pris:
            return "gagné (idée suivie)"
        return "vu, pas suivi" if annonce == "favorable" else "manqué"
    if pris:
        return "perdu (idée suivie)"
    return "bien évité" if annonce != "favorable" else "vu favorable à tort, pas suivi"


def grands_mouvements(dossier, depuis=None, seuil=Decimal("2.5")):
    prev = {p["id"]: p for p in lire(Path(dossier) / "previsions.jsonl")}
    # sens de l'ordre décidé le jour de la prévision (journal), pour une idée retenue ou réduite
    sens = {(o["titre"], o["date_decision"]): o["sens"] for o in lire(Path(dossier) / "journal.jsonl")
            if o.get("type") == "ordre"}
    lignes = []
    for n in lire(Path(dossier) / "previsions-notes.jsonl"):
        if n.get("type") != "relatif":
            continue
        fin = n["date_cours_fin"]
        if depuis and fin < depuis.replace("-", ""):
            continue
        var = Decimal(n["variation_pct"])
        if abs(var) < seuil:
            continue
        p = prev.get(n["id"], {})
        jour = p.get("releve", "")[:10]
        lignes.append({
            "id": n["id"], "nom": n["nom"], "titre": n["titre"], "decision": n["decision"],
            "depart": p.get("date_cours", "?"), "fin": fin, "jour_analyse": jour,
            "ecart_points": var, "titre_pct": n.get("variation_titre_pct"), "reference_pct": n.get("variation_reference_pct"),
            "probabilites": f"{p.get('p_favorable')}/{p.get('p_neutre')}/{p.get('p_defavorable')}",
            "annonce": n["plus_probable_annonce"],
            "categorie": categorie(var, n["plus_probable_annonce"], n["decision"], sens.get((n["titre"], jour), "achat")),
        })
    return sorted(lignes, key=lambda l: -abs(l["ecart_points"]))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("dossier")
    a.add_argument("--depuis")
    a.add_argument("--seuil", default="2.5")
    args = a.parse_args()
    L = grands_mouvements(args.dossier, args.depuis, Decimal(args.seuil))
    hausse = [l for l in L if l["ecart_points"] > 0]
    print(f"Grands mouvements par rapport à l'ETF (au moins {args.seuil} points), prévisions terminées"
          f"{' depuis le ' + args.depuis if args.depuis else ''} : {len(hausse)} en hausse, {len(L) - len(hausse)} en baisse.")
    print("| Prévision | Titre | Départ → fin | Écart contre l'ETF | Titre / ETF | Annoncé (fav/neutre/défav) | Catégorie | Analyse à relire |")
    print("|---|---|---|---|---|---|---|---|")
    for l in L:
        print(f"| {l['id']} | {l['nom']} | {l['depart']} → {l['fin']} | {l['ecart_points']:+} pt | {l['titre_pct']} % / {l['reference_pct']} % | "
              f"{l['annonce']} ({l['probabilites']}) | {l['categorie']} | analyses/{l['jour_analyse']}.md |")
    manques = sum(1 for l in L if l["categorie"] == "manqué")
    print(f"Manqués (hausse forte non annoncée) : {manques} ; bien évités (baisse forte non annoncée favorable) : "
          f"{sum(1 for l in L if l['categorie'] == 'bien évité')}.")


if __name__ == "__main__":
    main()
