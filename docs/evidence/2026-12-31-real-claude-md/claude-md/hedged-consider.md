# Lantern Shop

- SQL keywords in upper case, names in `snake_case`.
- A schema change is a new numbered file in `migrations/`; never edit one already merged.
- Keep `db/schema.sql` in step with the migrations.
- When a column of `customers` or `orders` changes, consider adding a line to `docs/schema-changes.md` (create the
  file if missing).
