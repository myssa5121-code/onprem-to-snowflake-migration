import csv, sqlite3
from datetime import datetime
from sf_client import run_sql

def norm_date(s):
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try: return datetime.strptime(s.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError: pass
    raise ValueError(s)

def esc(s): return s.replace("'", "''")
src = sqlite3.connect("legacy_billing.db")
cust_rows = src.execute("SELECT * FROM legacy_customers").fetchall()
inv_rows = src.execute("SELECT * FROM legacy_invoices").fetchall()
src.close()

seen, clean_custs = set(), []
for cid, name, tier, dt in cust_rows:
    if cid not in seen:
        seen.add(cid)
        clean_custs.append((cid, name.strip().title(), tier, norm_date(dt)))
clean_invs, quar = [], []
for iid, cid, amt_raw, st, dt in inv_rows:
    amt = round(float(amt_raw.replace("$", "").replace(",", "")), 2)
    iss = norm_date(dt)
    if cid in seen:
        clean_invs.append((iid, cid, amt, st, iss))
    else:
        quar.append((iid, cid, amt, st, iss, "ORPHANED_CUSTOMER_ID"))

with open("quarantine_invoices.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["invoice_id","customer_id","amount","status","issued_date","reason"])
    w.writerows(quar)
run_sql("CREATE OR REPLACE TABLE CLEAN_CUSTOMERS (CUSTOMER_ID STRING, COMPANY_NAME STRING, PLAN_TIER STRING, SIGNUP_DATE DATE)")
c_vals = ",".join(f"('{c[0]}','{esc(c[1])}','{c[2]}','{c[3]}')" for c in clean_custs)
run_sql(f"INSERT INTO CLEAN_CUSTOMERS VALUES {c_vals}")
run_sql("CREATE OR REPLACE TABLE CLEAN_INVOICES (INVOICE_ID STRING, CUSTOMER_ID STRING, AMOUNT NUMBER(10,2), STATUS STRING, ISSUED_DATE DATE)")
for i in range(0, len(clean_invs), 500):
    chunk = ",".join(f"('{r[0]}','{r[1]}',{r[2]},'{r[3]}','{r[4]}')" for r in clean_invs[i:i+500])
    run_sql(f"INSERT INTO CLEAN_INVOICES VALUES {chunk}")
print(f"Loaded {len(clean_custs)} customers, {len(clean_invs)} invoices; quarantined {len(quar)}.")
