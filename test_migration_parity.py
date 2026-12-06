import csv, sqlite3, unittest
from sf_client import run_sql

def read_q():
    with open("quarantine_invoices.csv") as f:
        return list(csv.DictReader(f))

class TestMigrationParity(unittest.TestCase):
    def test_row_count_reconciliation(self):
        src = sqlite3.connect("legacy_billing.db")
        raw_cnt = src.execute("SELECT COUNT(*) FROM legacy_invoices").fetchone()[0]
        src.close()
        sf_cnt = int(run_sql("SELECT COUNT(*) FROM CLEAN_INVOICES")["data"][0][0])
        self.assertEqual(sf_cnt + len(read_q()), raw_cnt)
    def test_financial_checksum_parity(self):
        src = sqlite3.connect("legacy_billing.db")
        rows = src.execute("SELECT invoice_id, amount_raw FROM legacy_invoices").fetchall()
        src.close()
        q_ids = {r["invoice_id"] for r in read_q()}
        exp = sum(float(a.replace("$","").replace(",","")) for i, a in rows if i not in q_ids)
        sf_sum = float(run_sql("SELECT SUM(AMOUNT) FROM CLEAN_INVOICES")["data"][0][0])
        self.assertAlmostEqual(sf_sum, exp, places=2)

    def test_no_duplicate_customers(self):
        res = run_sql("SELECT COUNT(*), COUNT(DISTINCT CUSTOMER_ID) FROM CLEAN_CUSTOMERS")["data"][0]
        self.assertEqual(tuple(map(int, res)), (500, 500))

if __name__ == "__main__":
    unittest.main(verbosity=2)
