# Fiche de maintenance

État au 22.11.2026 : cadrage validé, aucun programme encore écrit. Cette fiche se complète à chaque étape.

## Où sont les choses
- Code, données et documents : dépôt GitHub `trading`.
- Règles des agents : `CLAUDE.md` et `.claude/`.
- Décisions : `docs/cadrage.md`. Plan : `docs/plan.md`.

## Lancer, arrêter
- Lancement automatique : deux tâches planifiées du compte Claude d'Antoine, « Trading fictif : routine du matin » (lundi à vendredi, 7 h 45) et « Trading fictif : bilan du vendredi » (22 h 40). Une troisième, « Trading fictif : relevé du soir » (lundi à jeudi, 22 h 40), exécute sans agents les ordres du matin (`equipe/releve-soir.md`). Elles réveillent la session de développement, qui applique `equipe/gerant-controleur.md`, `equipe/releve-soir.md` ou `equipe/bilan-vendredi.md`.
- L'équipe : consignes dans `equipe/` (règles communes, 3 rôles de sous-agents, routine du Gérant, bilan du Contrôleur). Phase et dossier de travail : `equipe/config.json`.
- Pour tout arrêter : désactiver les tâches planifiées dans le compte Claude. Aucun argent réel n'est en jeu.

## Sauvegarde
- Tout est dans GitHub ; chaque modification est datée et conservée.

## En cas de panne
- La routine ne passe aucune opération, note la panne au journal et prévient Antoine.
- Rien à faire en urgence : elle reprend le jour de bourse suivant. Deux pannes de suite : ouvrir une session Claude Code sur le dépôt et demander « on en est où ? ».

## Si Antoine est absent
- La routine tourne seule. Si elle casse, elle s'arrête sans dégât ; le compteur des 6 mois note les jours manqués.

## Environnement cloud
- Les sessions et tâches planifiées doivent tourner dans l'environnement « trading » (réglages Claude Code) : c'est lui qui autorise les sources de cours.

## Sources de prix
- Titres suisses et ETF : bourse suisse SIX (`www.six-group.com`, cours différés de 15 minutes), lus par `outils/prix.py`.
- Taux de change : Banque centrale européenne (`www.ecb.europa.eu`), un taux officiel par jour.
- Actions américaines : Twelve Data (`api.twelvedata.com`), contrôlé par Finnhub (`finnhub.io`). Les deux clés sont des secrets de l'environnement « trading » ; pour les changer : réglages de l'environnement, secrets réseau. Compte gratuit Twelve Data : 8 demandes par minute, 800 par jour.
- Lancer un relevé : `python3 outils/prix.py outils/titres-test.json`. Chaque relevé crée un fichier daté, jamais réécrit.
- Si SIX change son service : le programme signale l'erreur, aucune opération n'est passée, Antoine est prévenu. Il faudra alors choisir une autre source.

## Comptabilité
- `outils/compta.py` : commandes `init`, `ordre`, `executer`, `etat`, `verifier`. Les données vivent dans `donnees/` (journal, état, performance).
- Le journal `donnees/journal.jsonl` ne se modifie jamais à la main : `python3 outils/compta.py verifier` détecte toute retouche.
- Frais : `outils/frais.json` (tarifs Interactive Brokers relevés le 22.11.2026). Un changement de tarif ne vaut que pour les opérations futures.
- Tests : `python3 outils/test_compta.py`, `test_ordres.py`, `test_previsions.py`, `test_origine.py` et `test_prix.py` (contrôles P-07 rejoués sur les vrais relevés de `essai/prix/`) doivent tous afficher « TOUT EST JUSTE » avant toute mise en service d'une modification.
- Ordres : `--limite` (cours limité), `--financer-par` (vente automatique d'ETF pour financer un achat), `--maximum` (placement de toutes les liquidités dans l'ETF de référence).

## Information des agents
- Sites lisibles et règle de confiance : `equipe/sources.md`. Lecture d'une page : `python3 outils/lire.py ADRESSE`.
- Résultats et presse des actions américaines : `python3 outils/entreprises.py D/titres.json D/entreprises` (clé Finnhub de l'environnement).
- Notation des prévisions et des paris : `outils/previsions.py` (`importer` lit les lignes « PRÉVISION : » et « PARI : » dans les fichiers des agents, `noter` les compare à la réalité, `ajouter` pour une saisie à la main). Tests : `python3 outils/test_previsions.py`.
- Contrôles du relevé (P-07, D-72) : dans `outils/prix.py`, `comparer_releve()` — un titre suisse dont la date de cours est en retard sur la majorité est « non utilisable » ; le matin, la « clôture précédente » renvoyée par la bourse suisse égale la clôture du jour, le programme reprend donc la vraie dans le dernier relevé d'une séance antérieure (`cloture_precedente_source`) ; un cours inchangé n'est qu'une « remarque ». Hors des heures des routines (bourse ouverte), des titres peu échangés peuvent apparaître « non utilisables » : c'est normal.
- Historique des cours sur 10 ans : `python3 outils/historique.py D/titres.json D/historique` (durée : `ANNEES` en tête du programme).
- Origine du résultat : `python3 outils/origine.py noter D` chaque soir, `python3 outils/origine.py rapport D` pour le bilan. Test : `python3 outils/test_origine.py`.

## Jours de bourses fermées (P-11, D-73)
- Liste `jours_bourses_fermees` dans `equipe/config.json` : seulement les jours où la bourse suisse **et** celle de New York sont fermées. Ces jours-là, la routine du matin ne lance pas de sous-agents.
- À compléter avant chaque trimestre à partir des calendriers officiels (SIX : calendrier PDF de l'année ; NYSE). Un jour où une seule des deux est fermée reste un jour normal.

## Grands mouvements et autopsies (D-74)
- `python3 outils/manques.py DOSSIER --depuis AAAA-MM-JJ [--seuil 2.5]` : lecture seule ; liste les prévisions « relatif » terminées avec un écart d'au moins ±2,5 points contre l'ETF, et ce que l'équipe avait annoncé. Test : `outils/test_manques.py`.
- Seules les prévisions « relatif » comptent : celles jugées dans l'absolu (dates de cours différentes après un jour férié) n'y figurent pas.
- Autopsies : `<dossier>/autopsies.md`, ajout seulement, écrit au bilan du vendredi.

## Conditions d'entrée (P-10, D-73)
- `<dossier>/conditions.md`, tenu par l'analyste : 3 conditions au plus, réécrites chaque lundi, vérifiées chaque matin.

## Tableau de bord
- https://claude.ai/artifact/V4wDXGeLNUN91P56uWSiVy (page privée). Mise à jour : `equipe/tableau-de-bord.md`. Mise en forme : `tableau-de-bord/index.html`.

## Comparaison avec la référence
- Uniquement depuis que les agents sont investis : réglage `comparaison_depuis` dans `equipe/config.json` (D-71). Au départ du compteur, y mettre la date de clôture du jour où le placement initial est exécuté.

## Départ du compteur (étape 7, après validation de l'essai)
- Dans `equipe/config.json` : `phase` = `compteur`, `dossier` = `donnees`, `debut_compteur` = la date.
- `python3 outils/compta.py --dossier donnees init --capital 5000` (capital du compteur : `capital_compteur_chf` dans `equipe/config.json`), copie de `essai/titres.json`, `lecons.md` et `agenda.md`, puis ordre d'achat de la référence avec `--maximum`.

## À compléter
