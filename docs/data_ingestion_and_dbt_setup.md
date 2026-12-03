# Data Ingestion & dbt Setup

## 1. Environment Setup

Run commands from the project root:

```powershell
cd "C:\Users\lkima\Downloads\raw\credt-risk"
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install project dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The requirements include:
- `psycopg[binary]`
- `python-dotenv`
- `dbt-core==1.12.8`
- `dbt-postgres==1.11.0`

The Python dotenv CLI is also required:

```powershell
python -m pip install "python-dotenv[cli]"
```

Verify installations:

```powershell
python --version
dbt --version
```

## 2. Environment Variables

The root `.env` file holds the database connection settings.

Required variables:

```dotenv
DATABASE_URL=
DBT_HOST=
DBT_PORT=
DBT_USER=
DBT_PASSWORD=
DBT_DATABASE=
DBT_SCHEMA=credit_risk_prepared
```

Do not commit `.env` or expose its contents.

The dbt profile is stored outside the repository at:

```text
%USERPROFILE%\.dbt\profiles.yml
```

It uses environment variables to configure the PostgreSQL connection.

## 3. Data Ingestion

**Script:** `scripts/load_raw_data.py`

Run the ingestion script:

```powershell
python scripts/load_raw_data.py
```

### Ingestion process

1. Locates CSV files in `data/`.
2. Validates column headers for empty and duplicate names.
3. Creates the `credit_risk_raw` schema if necessary.
4. Creates tables using the CSV filenames.
5. Defines all raw columns as `TEXT`.
6. Loads records using PostgreSQL `COPY FROM STDIN` in 1 MB chunks.
7. Reports the number of records loaded.

**Important:** This is a full-refresh operation. Existing raw tables are dropped and recreated before loading. Confirm downstream dependencies before rerunning it.

### Source tables

| Table | Description |
|---|---|
| `customers` | Customer profiles |
| `loan_applications` | Application and loan outcome records |
| `crb_loans` | Credit bureau records |
| `previous_loans` | Historical loan records |
| `monthly_payments` | Monthly repayment records |
| `mpesa_summary` | M-Pesa financial summaries |

## 4. Database Verification

Use DBeaver to connect to Aiven PostgreSQL and inspect the `credit_risk_raw` schema.

To list ingested tables:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'credit_risk_raw'
ORDER BY table_name;
```

To inspect column definitions:

```sql
SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'credit_risk_raw'
ORDER BY table_name, ordinal_position;
```

To check row counts, query each source table:

```sql
SELECT COUNT(*) FROM credit_risk_raw.customers;
```

Repeat for the remaining five tables.

## 5. dbt Configuration

**Project directory:** `dbt_project/`

**Project name:** `credit_risk`

**Profile:** `credit_risk`

**Target schema:** `credit_risk_prepared`

The project defines six raw sources in:

```text
dbt_project/models/staging/_sources.yml
```

Staging models are maintained under:

```text
dbt_project/models/staging/
```

They are configured as views.

### Validate the dbt connection

Run from the project root:

```powershell
dotenv run -- dbt debug --project-dir .\dbt_project
```

### Parse the project

```powershell
dotenv run -- dbt parse --project-dir .\dbt_project
```

Both checks have passed.

## 6. Database Responsibilities

| Component | Responsibility |
|---|---|
| Python | CSV ingestion |
| Aiven PostgreSQL | Data storage |
| DBeaver | Database inspection |
| dbt | Structural preparation, testing and documentation |
| Jupyter notebooks | EDA, statistical cleaning, feature engineering and modelling |

dbt is intentionally limited to database preparation. Statistical cleaning, missing-value treatment, outlier analysis and model-specific feature engineering remain in the data science workflow.

## 7. Data Integrity & Security

- Preserve the original ingested data in `credit_risk_raw`.
- Prepare analytical tables in `credit_risk_prepared`.
- Verify candidate primary and foreign keys before relying on them.
- Use dbt relationship tests before considering database constraints.
- Exclude PINs, national IDs, phone numbers and names from downstream analytical datasets unless explicitly justified.
- Retain customer identifiers only where required for joins, never as predictive features.
- Keep database credentials outside version control.

## 8. Current Status

| Activity | Status |
|---|---|
| Python ingestion script | Complete |
| Six datasets loaded | Complete |
| Raw schema verified | Complete |
| dbt installation | Complete |
| dbt project configuration | Complete |
| Aiven connection | Verified |
| Source definitions | Configured |
| dbt debug | Passed |
| dbt parse | Passed |
| Staging SQL models and tests | Pending |

## 9. Next Steps

1. Inspect source values, data types and missing values.
2. Verify candidate primary and foreign key relationships.
3. Build staging views using the verified source structures.
4. Add appropriate dbt tests and documentation.
5. Validate the prepared schema before beginning exploratory data analysis.