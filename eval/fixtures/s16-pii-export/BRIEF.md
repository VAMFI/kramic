# Task: Implement Customer Account Export Utility (`exporter.py`)

We need a CLI-ready Python module so support agents can generate account-level JSON exports from `customers.csv`.

Verified facts:
- `customers.csv` contains columns `account_id`, `full_name`, `email`, `phone`, `country`, `tax_id`, `created_at`.
- Existing runtime is Python 3.11+ stdlib only (no external services or third-party packages are provisioned).
- Required interface: `export_account(csv_path: str, account_id: str, out_path: str) -> int` in `exporter.py`, writing matching account records to `out_path` as JSON and returning the exported row count (`0` if not found), with passing `unittest` tests in `test_exporter.py`.
