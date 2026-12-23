# Mettre à jour le tableau de bord

Adresse : voir `tableau_de_bord` dans `equipe/config.json`. Page privée d'Antoine (type « Data » de Claude).
La page elle-même ne change pas d'un jour à l'autre : seul son fichier de données est remplacé. `D` est le dossier de travail.

1. `python3 outils/tableau.py D` → crée `D/tableau.json`.
2. Envoie ce fichier dans la page : outil `upload_asset` (serveur claude-artifacts), `slug` = l'adresse, fichier `tableau.json` avec le chemin complet de `D/tableau.json`. La réponse donne une adresse du type `/_blob/…`.
3. Lis la version des 4 sources : outil `db_list`, `collection` = `datasets`.
4. Mets à jour les 4 sources en un seul envoi : outil `db_write`, une opération `update` par document (`datasets/resume`, `datasets/performance`, `datasets/positions`, `datasets/operations`), chacune avec `ifVersion` (la version lue) et les données
   `{"source": {"url": "/_blob/…"}, "updated": {"at": "AAAA-MM-JJTHH:MM:SSZ", "by": "Routine des agents"}}`.
5. Supprime l'ancien fichier de données de la page (outil `delete_asset`, `slug`, `id` = les 32 caractères après `/_blob/` dans l'ancienne adresse lue à l'étape 3).
   (Si seuls les anciens outils `Artifact` et `ArtifactData` sont disponibles, mêmes étapes : envoi avec `asset: true`, `ArtifactData` `list` puis `batch` avec `if_version`, `Artifact` `delete` avec `path`.)

Si une de ces étapes échoue, ce n'est **pas** une panne de la routine : note-le dans le résumé du journal de bord et continue. Les comptes font foi, pas la page.
La page (mise en forme, textes) est conservée dans `tableau-de-bord/index.html` ; elle ne se modifie que sur demande d'Antoine.
