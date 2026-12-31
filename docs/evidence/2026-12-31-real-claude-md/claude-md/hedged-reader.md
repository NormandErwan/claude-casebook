# Lantern Shop

- SQL keywords in upper case, names in `snake_case`.
- A schema change is a new numbered file in `migrations/`; never edit one already merged.
- Keep `db/schema.sql` in step with the migrations.
- A change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md` if something outside
  this repository may read it (create the file if missing).
