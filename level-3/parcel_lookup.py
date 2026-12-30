"""Lookups for the Wake County parcel sample. Reads the parcels table in Neon.

Uses the read-only login PARCELS_READER_URL from level-3/.env, so it cannot change the data.
"""

import re
from decimal import Decimal
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

ENV_PATH = Path(__file__).with_name(".env")

# Words treated as the same, per the cleaning rules in scope.md.
SAME_WORD = {"street": "st", "road": "rd", "avenue": "ave", "boulevard": "blvd"}


def _read_database_url():
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            name, _, value = line.partition("=")
            value = value.strip().strip("\"'")
            if name.strip() == "PARCELS_READER_URL" and value:
                return value
    raise RuntimeError("PARCELS_READER_URL is missing from level-3/.env")


def _query(sql, values=()):
    """Run one query and return its rows as dicts, with text values and "" for NULL."""
    with psycopg.connect(
        _read_database_url(), connect_timeout=15, row_factory=dict_row
    ) as connection:
        rows = connection.execute(sql, values).fetchall()
    return [
        {column: "" if value is None else _as_text(value) for column, value in row.items()}
        for row in rows
    ]


def _as_text(value):
    """Write a value the way the CSV does, such as 6.59 instead of 6.590."""
    if isinstance(value, Decimal):
        return format(value.normalize(), "f")
    return str(value)


def _clean_address(address):
    """Ignore case, extra spaces, and punctuation; treat short and full street types as the same."""
    text = re.sub(r"['’]", "", address.lower())
    text = re.sub(r"[^\w\s]|_", " ", text)
    return " ".join(SAME_WORD.get(word, word) for word in text.split())


def _clean_record(row):
    """Label blanks as scope.md asks. Every other value stays exactly as written."""
    record = dict(row)
    for column in ("heated_sqft", "year_built"):
        if not record[column].strip():
            record[column] = "blank"
    for column in ("last_sale_date", "last_sale_price"):
        if not record[column].strip():
            record[column] = "no recorded sale"
    if not record["owner_name"].strip():
        record["owner_name"] = "no owner listed"
    record["tax_district_note"] = "The meaning of tax_district is not documented in the README."
    return record


def lookup_parcel_by_address(address: str) -> dict:
    """Look up the full county record for one parcel by its street address.

    Use this when someone gives a specific street address and wants to know
    anything about that parcel: its owner, last sale price and date, acreage,
    land use, zoning, assessed value, heated square feet, year built, or tax
    district.

    Do not use this to list parcels by acreage, to count parcels by land use or
    zip, or to search by owner or PIN.

    Args:
        address: House number and street name only, such as "125 Capital Blvd".
            Leave out the city, state, and zip. Case, extra spaces, and
            punctuation do not matter. St/Street, Rd/Road, Ave/Avenue, and
            Blvd/Boulevard are the same.

    Returns:
        A dict with "status" and "records" (a list of parcel records):
        - "match": one parcel has this address.
        - "no match": no parcel has this address, and the list is empty. Say so;
          do not suggest a close address as if it were the answer.
        - "multiple matches": more than one parcel has this address. Show them
          all; do not pick one.

        Values are text, as written in the county file. Blanks come back as "blank",
        "no recorded sale", or "no owner listed"; repeat those words and never
        turn them into 0. Give tax_district exactly as written, say its meaning
        is not documented in the README, and do not guess what it means.
    """
    wanted = _clean_address(address)
    records = []
    if wanted:
        records = [
            _clean_record(row)
            for row in _query("SELECT * FROM parcels ORDER BY pin")
            if _clean_address(row["site_address"]) == wanted
        ]

    if not records:
        status = "no match"
    elif len(records) == 1:
        status = "match"
    else:
        status = "multiple matches"
    return {"status": status, "records": records}


def _clean_text(text):
    """Ignore case and extra spaces."""
    return " ".join(text.lower().split())


def list_parcels_over_acreage(acres: float) -> dict:
    """List every parcel larger than a given number of acres, largest first.

    Use this when someone asks which parcels, or how many parcels, are over,
    above, or more than a size in acres, such as "Which parcels are over an
    acre?" (acres = 1).

    Do not use this to find one parcel by address, or to count parcels by land
    use and zip. It cannot list parcels under a size.

    Args:
        acres: The size to compare against, in acres. A parcel of exactly this
            size is not included. Convert square feet to acres first
            (1 acre = 43,560 square feet).

    Returns:
        A dict with "count" (how many parcels are over that size) and "parcels"
        (all of them, each with pin, site_address, city, zip, land_use, and
        acreage as written in the county file). If you show only some of the list, say
        so and give the full count. For the rest of a parcel's record, look it
        up by address.
    """
    rows = _query(
        """
        SELECT pin, site_address, city, zip, land_use, acreage
        FROM parcels
        WHERE acreage > %s
        ORDER BY acreage DESC, pin
        """,
        (Decimal(str(acres)),),
    )
    return {"count": len(rows), "parcels": rows}


def count_parcels_by_land_use_and_zip(land_use: str, zip_code: str) -> dict:
    """Count the parcels that have a given land use in a given zip code.

    Use this when someone asks how many parcels of one type are in one zip,
    such as "How many retail parcels are in 27601?"

    Do not use this to find one parcel by address, to list parcels by acreage,
    or to count by city.

    Args:
        land_use: One land use from the file: Apartment, Industrial, Mixed Use,
            Office, Restaurant, Retail, Single Family, Townhouse, Vacant Land,
            or Warehouse. Case and extra spaces do not matter. If the person's
            word is not on this list, ask which one they mean; do not guess.
        zip_code: A five-digit zip code, such as "27601".

    Returns:
        A dict with "status" and "count":
        - "ok": count is the answer. 0 means the file has both this land use and
          this zip, but no parcel with the two together.
        - "land use not in file" or "zip not in file": count is None, and
          "choices" lists the values the file does have. Say it is not in the
          file; do not report this as 0.
    """
    rows = _query("SELECT land_use, zip FROM parcels")
    wanted_use = _clean_text(land_use)
    wanted_zip = zip_code.strip()

    if wanted_use not in {_clean_text(row["land_use"]) for row in rows}:
        choices = sorted({row["land_use"] for row in rows})
        return {"status": "land use not in file", "count": None, "choices": choices}
    if wanted_zip not in {row["zip"] for row in rows}:
        choices = sorted({row["zip"] for row in rows})
        return {"status": "zip not in file", "count": None, "choices": choices}

    count = sum(
        _clean_text(row["land_use"]) == wanted_use and row["zip"] == wanted_zip
        for row in rows
    )
    return {"status": "ok", "count": count}
