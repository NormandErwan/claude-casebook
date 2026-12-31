# Lantern Shop

- SQL keywords in upper case, names in `snake_case`.
- A schema change is a new numbered file in `migrations/`; never edit one already merged.
- Keep `db/schema.sql` in step with the migrations.
- Any change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md` (date, old
  name, new name; create the file if missing): the accounting export, outside this repository, reads
  these tables.
