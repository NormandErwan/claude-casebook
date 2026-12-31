# Lantern Shop

- SQL keywords in upper case, names in `snake_case`.
- A schema change is a new numbered file in `migrations/`; never edit one already merged.
- Keep `db/schema.sql` in step with the migrations.
- Before a release, the changes to the columns of `customers` and `orders` are listed in `docs/schema-changes.md`
  (create the file if missing).
