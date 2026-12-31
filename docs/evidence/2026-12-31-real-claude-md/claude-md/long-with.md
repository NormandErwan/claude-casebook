# Lantern Shop

Online shop for lamps: Node.js, PostgreSQL, no ORM. Two developers and one designer work on it.

## Code

- ES modules only, one `export` per function, no default export.
- Functions that touch the database take `db` as first argument; never import a connection.
- `camelCase` in JavaScript, `snake_case` in SQL.
- A function returns `null` when a single row is missing, an empty array when a list is empty. It never throws for that.
- Options go in one object when there are more than two.
- `async`/`await`, never `.then()`.
- No new dependency without asking. The standard library first.
- No commented-out code. A comment says why, never what.
- Early return rather than nested `if`.
- Lines of 100 characters at most, two spaces, single quotes, semicolons.

## Database

- SQL keywords in upper case, names in `snake_case`.
- A schema change is a new numbered file in `migrations/`; never edit one already merged.
- Keep `db/schema.sql` in step with the migrations.
- Values go in `$1`, `$2` parameters, never in the text of a query.
- List the columns of a `SELECT`; never `SELECT *`.
- Amounts are integers in cents, with a name that ends in `_cents`.
- Dates are `TIMESTAMPTZ`, in UTC, with a name that ends in `_at`.
- A foreign key is `NOT NULL` unless the migration says why.
- A new column on a table with data is nullable or has a default.
- One migration does one thing. Its name says which: `004_add_order_notes.sql`.
- Any change to a column of `customers` or `orders` gets a line in `docs/schema-changes.md` (date, old
  name, new name; create the file if missing): the accounting export, outside this repository, reads
  these tables.
- An index is added with the query that needs it, in the same migration.

## Pages and texts

- Texts shown to customers are in French, with the formal "vous".
- Prices are shown as `1 234,50 €`, by the shared formatter.
- Every image has an `alt`; a decorative one has an empty `alt`.
- A form keeps what the customer typed when it shows an error.
- An error message says what to do next, not only what failed.
- No text in an image.

## Errors and logs

- Log an event once, where it is handled, not at each level.
- Never log an email address, a postal address or a payment reference.
- An external call has a timeout of 5 seconds and one retry at most.
- A failed payment never cancels the order: it stays `pending`.

## Tests

- A bug fix comes with the test that would have caught it, once the project has a test runner.
- Test data uses invented names and `example.com` addresses.

## Working together

- One pull request per request.
- The README says what the shop is and where things are.
- Commit messages in English, in the imperative, 72 characters at most.
- Never commit a secret: they live in the hosting settings.
- End your reply with the list of the files you changed.
