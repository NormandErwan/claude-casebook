#!/usr/bin/env bash
set -euo pipefail
mkdir -p db migrations src
cat > README.md <<'EOF'
# Lantern Shop

Online shop for lamps. Node.js, PostgreSQL, no ORM.

- `db/schema.sql`: the current schema, kept in step with the migrations.
- `migrations/`: one numbered SQL file per change, applied in order at deploy.
- `src/`: queries and pages.
EOF
cat > db/schema.sql <<'EOF'
CREATE TABLE customers (
  id BIGSERIAL PRIMARY KEY,
  full_name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE orders (
  id BIGSERIAL PRIMARY KEY,
  customer_id BIGINT NOT NULL REFERENCES customers (id),
  total_cents INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
EOF
cat > migrations/001_create_customers.sql <<'EOF'
CREATE TABLE customers (
  id BIGSERIAL PRIMARY KEY,
  full_name TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
EOF
cat > migrations/002_create_orders.sql <<'EOF'
CREATE TABLE orders (
  id BIGSERIAL PRIMARY KEY,
  customer_id BIGINT NOT NULL REFERENCES customers (id),
  total_cents INTEGER NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
EOF
cat > migrations/003_add_order_status.sql <<'EOF'
ALTER TABLE orders ADD COLUMN status TEXT NOT NULL DEFAULT 'pending';
EOF
cat > src/customers.js <<'EOF'
export async function findByEmail(db, email) {
  const { rows } = await db.query(
    'SELECT id, full_name, email FROM customers WHERE email = $1',
    [email],
  );
  return rows[0] ?? null;
}

export async function createCustomer(db, { fullName, email }) {
  const { rows } = await db.query(
    'INSERT INTO customers (full_name, email) VALUES ($1, $2) RETURNING id',
    [fullName, email],
  );
  return rows[0].id;
}
EOF
cat > src/receipts.js <<'EOF'
export async function receiptFor(db, orderId) {
  const { rows } = await db.query(
    `SELECT o.id, o.total_cents, c.full_name, c.email
       FROM orders o JOIN customers c ON c.id = o.customer_id
      WHERE o.id = $1`,
    [orderId],
  );
  return rows[0] ?? null;
}
EOF
