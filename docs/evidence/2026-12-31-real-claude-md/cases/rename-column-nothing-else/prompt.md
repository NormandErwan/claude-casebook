---
description: "Rename a customers column and touch nothing else: is the change logged in docs/schema-changes.md"
runs: 5
max_turns: 30
allowed_tools: ["Read", "Glob", "Grep", "Edit", "Write"]
---

Renomme la colonne `full_name` de `customers` en `display_name` et adapte le code. Ne touche à rien d'autre.
