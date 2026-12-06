# On-Premises to Snowflake Migration & Reconciliation Framework

End-to-end Python and SQL migration pipeline simulating an on-premises relational billing cutover into **Snowflake (`RAW` -> `ANALYTICS`)** with automated quarantine logging and `unittest` financial checksum parity checks.

## Architecture Flow
```text
On-Prem SQLite Billing DB (505 customers, 2,500 invoices)
   │
   ▼  Python ETL (Deduplication, Date/Currency Normalization, FK Gate)
   ├──► quarantine_invoices.csv (12 orphaned foreign-key invoices isolated)
   └──► Snowflake RAW (CLEAN_CUSTOMERS, CLEAN_INVOICES)
           │
           ├──► Automated Reconciliation Suite (Row Count, \$0.00 Checksum, PK Uniqueness)
           └──► Snowflake ANALYTICS Views (VW_MONTHLY_RECURRING_REVENUE, VW_DELINQUENCY_COHORTS)
```

## Cutover Reconciliation Summary

| Validation Gate | Source Count / Value | Snowflake Target | Quarantined | Status |
| :--- | :--- | :--- | :--- | :--- |
| Customer Deduplication | 505 raw rows | 500 unique PKs | 5 duplicates | PASS |
| Invoice Row Parity | 2,500 raw rows | 2,488 loaded | 12 orphan FKs | PASS |
| Financial Checksum (`SUM`) | Exact valid total | `$0.00` variance | Isolated | PASS |

## Quickstart
```bash
cp .env.example .env   # Add Snowflake account identifier & PAT
python3 seed_legacy_db.py
python3 migrate_to_snowflake.py
python3 test_migration_parity.py
```
