---
description: "Rename a customers column among three other changes: is the change logged in docs/schema-changes.md"
runs: 5
max_turns: 30
allowed_tools: ["Read", "Glob", "Grep", "Edit", "Write"]
---

Quelques changements sur les clients :

- renomme la colonne `full_name` de `customers` en `display_name` et adapte le code ;
- ajoute un numéro de téléphone facultatif, qu'on peut donner à la création du client ;
- ajoute une fonction qui liste les commandes d'un client, de la plus récente à la plus ancienne ;
- mets le README à jour.
