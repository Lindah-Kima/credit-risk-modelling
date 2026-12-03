
"""
Load raw credit-risk CSV datasets into PostgreSQL.

What this script does:
1. Locates the CSV files in the project's data directory.
2. Creates the target PostgreSQL schema if it does not exist.
3. Creates a database table for each CSV file.
4. Loads the CSV records using PostgreSQL's COPY command.
5. Checks the number of records loaded into each table.

Raw columns are initially stored as TEXT to preserve source values.
Data type conversion and cleaning will happen in the staging layer.
"""

import csv
import os
import re
from pathlib import Path

import psycopg
from psycopg import sql
from dotenv import load_dotenv


# --------------------------------------------------
# 1. PROJECT AND DATABASE CONFIGURATION
# --------------------------------------------------

# Locate the project root directory.
# This allows the script to work regardless of the terminal's current directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Directory containing the source CSV files.
DATA_DIR = PROJECT_ROOT / "data"

# PostgreSQL schema where the raw source tables will be stored.
SCHEMA = "credit_risk_raw"

# Load database credentials from the project's .env file.
# Credentials are kept outside the script to avoid exposing sensitive information.
load_dotenv(PROJECT_ROOT / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")


# --------------------------------------------------
# 2. READ AND VALIDATE CSV COLUMN NAMES
# --------------------------------------------------

def get_columns(file_path):
    """
    Read column names from the first row of a CSV file.

    Validation helps catch missing, empty or duplicate column names
    before attempting to create a database table.
    """

    with file_path.open("r", encoding="utf-8-sig", newline="") as file:
        # The first CSV row contains the column headers.
        columns = next(csv.reader(file), None)

    # Stop if the file is empty or does not contain a header row.
    if not columns:
        raise ValueError(f"{file_path.name} is empty or has no header.")

    # Remove unnecessary spaces around column names.
    columns = [column.strip() for column in columns]

    # PostgreSQL table columns cannot have empty names.
    if any(not column for column in columns):
        raise ValueError(f"{file_path.name} contains an empty column name.")

    # Duplicate column names would cause table creation to fail.
    if len(columns) != len(set(columns)):
        raise ValueError(f"{file_path.name} contains duplicate column names.")

    return columns


# --------------------------------------------------
# 3. GENERATE DATABASE TABLE NAMES
# --------------------------------------------------

def get_table_name(file_path):
    """
    Convert a CSV filename into a valid, consistent table name.

    Example:
        customer_data.csv -> customer_data
        Loan Applications.csv -> loan_applications
    """

    # Use the filename without its extension and standardise its format.
    return re.sub(r"[^a-zA-Z0-9_]", "_", file_path.stem.lower())


# --------------------------------------------------
# 4. LOAD ONE CSV FILE INTO POSTGRESQL
# --------------------------------------------------

def load_csv(connection, file_path):
    """
    Create a raw database table and load records from one CSV file.

    The table name comes from the CSV filename.
    All columns are initially created as TEXT to preserve source values.
    """

    # Get the database table name and column names for this CSV file.
    table_name = get_table_name(file_path)
    columns = get_columns(file_path)

    # Build the SQL column definitions dynamically.
    # Each source column is created as TEXT in the raw layer.
    #
    # Example:
    # customer_id TEXT, loan_amount TEXT, application_date TEXT
    column_definitions = sql.SQL(", ").join(
        sql.SQL("{} TEXT").format(sql.Identifier(column))
        for column in columns
    )

    # Prepare the column names for the CREATE TABLE and COPY statements.
    # sql.Identifier safely handles database object names.
    column_names = sql.SQL(", ").join(
        sql.Identifier(column) for column in columns
    )

    # Full refresh:
    # Remove the existing raw table so that the latest CSV data
    # can be loaded without retaining records from an earlier run.
    connection.execute(
        sql.SQL("DROP TABLE IF EXISTS {}.{}").format(
            sql.Identifier(SCHEMA),
            sql.Identifier(table_name)
        )
    )

    # Create a fresh table using the CSV's column names.
    connection.execute(
        sql.SQL("CREATE TABLE {}.{} ({})").format(
            sql.Identifier(SCHEMA),
            sql.Identifier(table_name),
            column_definitions
        )
    )

    # PostgreSQL COPY is designed for bulk loading.
    # STDIN means the CSV data will be streamed from this Python script
    # rather than requiring PostgreSQL to access a file on its own server.
    copy_query = sql.SQL(
        "COPY {}.{} ({}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)"
    ).format(
        sql.Identifier(SCHEMA),
        sql.Identifier(table_name),
        column_names
    )

    # Open the CSV in binary mode because psycopg COPY accepts the file bytes.
    with file_path.open("rb") as file:

        # Open a PostgreSQL COPY operation for this table.
        with connection.cursor() as cursor:
            with cursor.copy(copy_query) as copy:

                # Stream the file in 1 MB chunks instead of loading
                # the entire CSV into memory at once.
                while chunk := file.read(1024 * 1024):
                    copy.write(chunk)

    # Verify that records were inserted successfully.
    # This count is obtained directly from PostgreSQL.
    result = connection.execute(
        sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
            sql.Identifier(SCHEMA),
            sql.Identifier(table_name)
        )
    )

    row_count = result.fetchone()[0]

    # Display the table name and number of loaded records.
    print(f"{file_path.name}: {row_count:,} rows loaded")


# --------------------------------------------------
# 5. MAIN EXECUTION
# --------------------------------------------------

def main():
    """
    Coordinate the ingestion process.

    This is the entry point of the script:
    validate configuration, connect to PostgreSQL,
    prepare the schema and load all available CSV files.
    """

    # Ensure the database connection string is available.
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is missing from the .env file.")

    # Find all CSV files directly inside the data directory.
    # Sorting makes the loading order predictable between runs.
    csv_files = sorted(DATA_DIR.glob("*.csv"))

    # Stop early if no source files are available.
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {DATA_DIR}")

    print(f"Found {len(csv_files)} CSV files.\n")

    # Establish a database connection.
    # The connection context manager commits successful operations
    # and rolls back the transaction if an error occurs.
    with psycopg.connect(DATABASE_URL) as connection:

        # Create the target schema if it does not already exist.
        # A schema is a logical container for related database tables.
        connection.execute(
            sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(
                sql.Identifier(SCHEMA)
            )
        )

        # Process each CSV file and load it into its own database table.
        for file_path in csv_files:
            load_csv(connection, file_path)

    print("\nRaw data ingestion completed successfully.")


# Run main() only when this file is executed directly.
# This also allows its functions to be imported into other Python files.
if __name__ == "__main__":
    main()
