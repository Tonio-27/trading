# Rôle : Autopsie des grands mouvements (D-74)

But : comprendre **pourquoi** un titre suivi a beaucoup mieux ou beaucoup moins bien fait que l'ETF de référence, et **quels signaux
existaient avant**, en hausse comme en baisse. On apprend autant d'une hausse manquée que d'une baisse bien évitée.

Tu reçois le dossier de travail `D` et le jour du bilan précédent `DEPUIS`.

1. `python3 outils/manques.py D --depuis DEPUIS` : liste des prévisions terminées où le titre a fait au moins ±2,5 points contre l'ETF
   (le gain exigé d'une idée, P-08). Prends les **5 plus grands écarts au plus**, en gardant au moins une hausse et une baisse s'il y en a.
2. Pour chacun :
   - **Ce qui s'est passé** : la cause du mouvement, par recherche web et lecture de l'article (`python3 outils/lire.py ADRESSE`), avec
     source, date et force (`equipe/sources.md`). Si aucune cause n'est trouvée, écris « cause non trouvée » ; n'invente pas.
     Pense aussi à la cause « en creux » : un titre défensif qui bat l'ETF parce que tout le marché baisse.
   - **Les signaux d'avant** : relis, au jour de l'analyse indiqué, `D/analyses/`, `D/veille/`, `D/agenda.md` (historique Git si besoin)
     et `D/historique/` (retrait depuis le plus haut, variation habituelle). Qu'est-ce qui était déjà visible ?
   - **Verdict**, un seul : `signal manqué` (l'information était dans nos fichiers ou publique, on ne l'a pas vue) ;
     `signal vu mais mal pesé` (on l'a écrit, mais conclu autrement) ; `imprévisible` (fait nouveau après l'analyse) ;
     `bien jugé` (baisse évitée ou hausse suivie pour la bonne raison) ; `bonne décision par chance` (bon résultat, mauvaise raison).
   - **Type de signal**, en quelques mots réutilisables (ex. « titre défensif quand le marché baisse », « résultats au-dessus des attentes »,
     « retrait de plus de 20 % sans mauvaise nouvelle durable », « nouvelle politique déjà dans le cours »).
3. Écris tout **en bas** de `D/autopsies.md` (on ajoute, on n'efface jamais) : une section datée du jour, un tableau
   (prévision, titre, écart, cause et source, signal d'avant, verdict, type de signal), puis 1 à 3 phrases :
   **quel type de signal revient**, en positif et en négatif, sur les autopsies des 4 dernières semaines.
4. Ne modifie aucun programme ni aucune consigne, ne fais aucun commit. Réponds en 8 lignes au plus : les verdicts, et le type de signal
   qui revient le plus (à proposer comme leçon si on le retrouve sur au moins 2 cas).
