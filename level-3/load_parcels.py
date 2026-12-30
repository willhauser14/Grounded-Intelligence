"""Create the parcels table in Neon and load parcel-sample-wake.csv into it.

Run once, from the level-3 folder:  .venv/bin/python load_parcels.py

Needs the psycopg package, and DATABASE_URL set in level-3/.env.
It never deletes or overwrites: if the table already has rows, it stops.
"""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

import psycopg

FOLDER = Path(__file__).parent
CSV_PATH = FOLDER / "parcel-sample-wake.csv"
ENV_PATH = FOLDER / ".env"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS parcels (
    pin             text PRIMARY KEY,
    site_address    text NOT NULL,
    city            text NOT NULL,
    zip             text NOT NULL,
    zoning          text NOT NULL,
    land_use        text NOT NULL,
    acreage         numeric(10,3) NOT NULL,
    heated_sqft     integer,
    year_built      integer,
    assessed_value  integer NOT NULL,
    last_sale_date  date,
    last_sale_price integer,
    tax_district    text NOT NULL,
    owner_name      text
)
"""

# Columns that are not text, and how to convert them. Everything else stays as written.
CONVERT = {
    "acreage": Decimal,
    "heated_sqft": int,
    "year_built": int,
    "assessed_value": int,
    "last_sale_date": date.fromisoformat,
    "last_sale_price": int,
}


def read_database_url():
    """Read the connection string from .env, so the password is never in the code."""
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            name, _, value = line.partition("=")
            value = value.strip().strip("\"'")
            if name.strip() == "DATABASE_URL" and value:
                return value
    raise SystemExit("Stopped: add your Neon connection string to level-3/.env first.")


def read_csv():
    """Return the column names and the rows. A blank becomes None, which is stored as NULL."""
    with open(CSV_PATH, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = [
            tuple(
                CONVERT.get(column, str)(row[column]) if row[column].strip() else None
                for column in columns
            )
            for row in reader
        ]
    return columns, rows


def main():
    database_url = read_database_url()
    columns, rows = read_csv()
    column_list = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))

    # Everything in this block is one transaction: if any step fails, nothing is saved.
    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_TABLE)
            cursor.execute("SELECT count(*) FROM parcels")
            existing = cursor.fetchone()[0]
            if existing:
                raise SystemExit(f"Stopped: parcels already has {existing} rows. Nothing changed.")

            cursor.executemany(
                f"INSERT INTO parcels ({column_list}) VALUES ({placeholders})", rows
            )

            # Read everything back and compare it with the CSV before saving.
            cursor.execute(f"SELECT {column_list} FROM parcels")
            if sorted(cursor.fetchall()) != sorted(rows):
                raise SystemExit("Stopped: the table does not match the CSV. Nothing was saved.")

    print(f"Loaded {len(rows)} parcels. Every value matches the CSV.")


if __name__ == "__main__":
    main()
