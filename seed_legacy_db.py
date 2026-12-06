import sqlite3, random
from datetime import datetime, timedelta

random.seed(42)
conn = sqlite3.connect("legacy_billing.db")
cur = conn.cursor()
cur.executescript('''
DROP TABLE IF EXISTS legacy_customers;
DROP TABLE IF EXISTS legacy_invoices;
CREATE TABLE legacy_customers (customer_id TEXT, company_name TEXT, plan_tier TEXT, signup_date TEXT);
CREATE TABLE legacy_invoices (invoice_id TEXT, customer_id TEXT, amount_raw TEXT, status TEXT, issued_date TEXT);
''')
tiers = ["Starter", "Growth", "Enterprise"]
custs = []
for i in range(1, 501):
    dt = (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 360))).strftime("%Y-%m-%d")
    custs.append((f"CUST-{i:04d}", f"Acme Client {i}", random.choice(tiers), dt))
for d in custs[:5]:
    custs.append((d[0], f"  {d[1].upper()} ", d[2], d[3]))
cur.executemany("INSERT INTO legacy_customers VALUES (?,?,?,?)", custs)
invs = []
for i in range(1, 2501):
    cid = f"CUST-{random.randint(9000,9999)}" if i <= 12 else f"CUST-{random.randint(1,500):04d}"
    amt = f"${random.uniform(99.0, 2500.0):,.2f}"
    st = random.choices(["PAID", "FAILED", "PENDING"], [0.82, 0.10, 0.08])[0]
    dt = datetime(2024, 1, 15) + timedelta(days=random.randint(0, 340))
    iss = dt.strftime("%m/%d/%Y") if i % 4 == 0 else dt.strftime("%Y-%m-%d")
    invs.append((f"INV-{i:05d}", cid, amt, st, iss))
cur.executemany("INSERT INTO legacy_invoices VALUES (?,?,?,?,?)", invs)
conn.commit(); conn.close()
print("Seeded 505 customers and 2500 invoices.")
