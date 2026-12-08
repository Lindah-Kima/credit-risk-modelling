# Data Ingestion & dbt Setup

This document records the data ingestion and dbt setup completed so far, including the commands and configuration needed to reproduce the environment. Run project commands from the repository root unless noted otherwise.

## 1. Project location

The project directory is:

```powershell
cd "C:\Users\lkima\Downloads\raw\credt-risk"
```

The folder name is `credt-risk` as currently created.

## 2. Python environment and dependencies

Create the virtual environment if setting up a fresh working copy:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Upgrade pip and install the project requirements:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The project requirements include:

```text
psycopg[binary]
python-dotenv

# dbt and PostgreSQL adapter
dbt-core==1.12.8
dbt-postgres==1.11.0
```

The Python dotenv command-line interface is also used to load the root `.env` file when running dbt:

```powershell
python -m pip install "python-dotenv[cli]"
```

Verify the installed versions:

```powershell
python --version
dbt --version
```

The configured environment uses Python `3.13.14`, dbt Core `1.12.8`, and dbt-postgres `1.11.0`.

### Package installation certificate workaround

During installation, downloading a dbt parser wheel initially failed because of a certificate verification issue. The following commands were used to update certificate support and point Python requests to the certifi certificate bundle:

```powershell
python -m pip install --upgrade pip certifi
$env:SSL_CERT_FILE = (python -c "import certifi; print(certifi.where())")
$env:REQUESTS_CA_BUNDLE = $env:SSL_CERT_FILE
```

These environment variables were used for the installation session. They are not database credentials.

## 3. Data ingestion script

**Script:** `scripts/load_raw_data.py`

The six CSV files are stored directly in `data/`.

Run the loader from the project root:

```powershell
python scripts/load_raw_data.py
```

### What the script does

- Finds CSV files in `data/`.
- Uses each filename (without `.csv`) as the PostgreSQL table name.
- Reads and validates headers, checking for empty and duplicate column names.
- Creates the `credit_risk_raw` schema if it does not already exist.
- Creates raw table columns as `TEXT`.
- Loads data with PostgreSQL `COPY FROM STDIN` in 1 MB chunks.
- Counts and reports loaded records.
- Drops and recreates each existing raw table before loading it, so the load is a full refresh.

**Full-refresh warning:** Running the loader replaces the raw tables. Confirm downstream dependencies and make sure the CSV files are the intended source versions before rerunning it.

### Raw source tables

| Table | Contents |
|---|---|
| `customers` | Customer profile and demographic data |
| `loan_applications` | Application, assessment, approval and outcome data |
| `crb_loans` | Credit bureau loan records |
| `previous_loans` | Historical loan records |
| `monthly_payments` | Monthly repayment records |
| `mpesa_summary` | M-Pesa summaries linked to applications |

All source columns are initially stored as `TEXT` to preserve source values and defer type decisions until structural preparation.

## 4. Verify the raw database

Use DBeaver to connect to Aiven PostgreSQL and confirm that the six tables exist in `credit_risk_raw`.

List the tables:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'credit_risk_raw'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;
```

Inspect their columns and data types:

```sql
SELECT
    table_name,
    column_name,
    data_type,
    ordinal_position
FROM information_schema.columns
WHERE table_schema = 'credit_risk_raw'
ORDER BY table_name, ordinal_position;
```

Check a table's row count:

```sql
SELECT COUNT(*) FROM credit_risk_raw.customers;
```

Repeat the count for the other five tables. The raw tables were successfully loaded and inspected in DBeaver.

## 5. Initialise the dbt project

dbt was installed in the project's virtual environment. From the project root, initialise the project:

```powershell
dbt init dbt_project
```

The command created the dbt project directory and the user-level profile location:

```text
Project:  dbt_project/
Profile:  %USERPROFILE%\.dbt\profiles.yml
```

The generated project initially included example models under:

```text
dbt_project/models/example/
```

Those example models were removed because the project will use its own staging structure:

```powershell
Remove-Item -Recurse -Force .\dbt_project\models\example
New-Item -ItemType Directory -Force .\dbt_project\models\staging
```

The generated folders such as `analyses`, `macros`, `seeds`, `snapshots`, and `tests` were retained.

## 6. Configure the dbt project

The dbt project configuration is:

**File:** `dbt_project/dbt_project.yml`

Key settings:

- Project name: `credit_risk`
- Profile: `credit_risk`
- Model directory: `models`
- Staging models: materialized as views

The profile name in `dbt_project.yml` must match the profile name in the user-level `profiles.yml`. The generated profile name was corrected to `credit_risk`.

The project is configured to use dbt's v1 project configuration (`config-version: 2`).

## 7. Configure the dbt PostgreSQL profile

**File:** `%USERPROFILE%\.dbt\profiles.yml`

The profile is named `credit_risk`, with a `dev` target using the PostgreSQL adapter. Connection values are read from environment variables:

Defines the database connection settings dbt uses to connect to PostgreSQL, including the host, port, credentials, database, and target schema. Credentials are supplied through environment variables.

```yaml
credit_risk:
  target: dev
  outputs:
    dev:
      type: postgres
      host: "{{ env_var('DBT_HOST') }}"
      port: "{{ env_var('DBT_PORT') | int }}"
      user: "{{ env_var('DBT_USER') }}"
      password: "{{ env_var('DBT_PASSWORD') }}"
      dbname: "{{ env_var('DBT_DATABASE') }}"
      schema: "{{ env_var('DBT_SCHEMA') }}"
      threads: 4
      sslmode: require
```

The profile is outside the repository so credentials are not stored in the project files.

## 8. Configure environment variables

The root `.env` file contains the connection values used by the ingestion script and dbt. The dbt variables are:

```dotenv
DBT_HOST=
DBT_PORT=
DBT_USER=
DBT_PASSWORD=
DBT_DATABASE=
DBT_SCHEMA=credit_risk_prepared
```

`DATABASE_URL` is also configured for the Python ingestion script.

Do not commit `.env`, print its contents, or include credentials in screenshots. Credentials should be kept private and rotated if exposed.

## 9. Configure dbt sources

**File:** `dbt_project/models/staging/_sources.yml`

The source file declares the six raw tables under the dbt source name `credit_risk_raw`, pointing to the PostgreSQL schema `credit_risk_raw` and the configured database.

Models should reference raw tables using dbt's source syntax, for example:

```sql
{{ source('credit_risk_raw', 'customers') }}
```

This keeps source references explicit and supports dbt lineage.

## 10. Run dbt checks

Run these commands from the repository root, where the `.env` file is located. Running `dotenv` from inside `dbt_project` previously failed to locate the root `.env`.

Check profile, project configuration and database connectivity:

```powershell
dotenv run -- dbt debug --project-dir .\dbt_project
```

Parse the project and validate its configuration and source definitions:

```powershell
dotenv run -- dbt parse --project-dir .\dbt_project
```

The connection check completed successfully with `All checks passed!`. The project parsing check was also run as part of the setup validation.

## 11. Database layer responsibilities

| Component | Responsibility |
|---|---|
| Python | CSV ingestion into PostgreSQL |
| Aiven PostgreSQL | Data storage |
| DBeaver | Database inspection and validation |
| dbt | Structural preparation, SQL models, tests, documentation and lineage |
| Jupyter notebooks | Data understanding, EDA, statistical cleaning, feature engineering, preprocessing and modelling |

dbt is intentionally limited to basic database preparation. Missing-value treatment, outlier analysis, statistical cleaning, feature selection and model-specific feature engineering belong in the data science workflow.

## 12. Data integrity and privacy

- Keep original ingested tables in `credit_risk_raw`.
- Build prepared models in `credit_risk_prepared`.
- Inspect source values before choosing casts or normalisation rules.
- Verify candidate primary and foreign keys against the data before adding tests or constraints.
- Use dbt relationship tests to validate relationships before enforcing database constraints.
- Do not propagate customer PINs, national IDs, phone numbers, full names or sensitive free-text officer notes into analytical datasets without a justified need.
- Customer IDs may be retained for joins but must not be used as model features.

## 13. Current status

| Item | Status |
|---|---|
| Ingestion script created | Complete |
| Six CSV datasets loaded | Complete |
| Raw tables inspected in DBeaver | Complete |
| dbt installed and version-pinned | Complete |
| dbt project initialised with `dbt init` | Complete |
| Generated example models removed | Complete |
| Staging directory created | Complete |
| dbt project/profile configured | Complete |
| Aiven connection validated with `dbt debug` | Passed |
| Project configuration validated with `dbt parse` | Passed |
| Staging SQL models and tests | Next |

## 14. Next steps

1. Inspect actual source values, date formats, numeric formats, nulls and key uniqueness.
2. Confirm the candidate relationships between the six tables.
3. Build simple staging views with explicit data types and appropriate column selection.
4. Add descriptions and dbt tests for verified keys and relationships.
5. Validate the prepared layer before beginning data understanding and exploratory analysis.
