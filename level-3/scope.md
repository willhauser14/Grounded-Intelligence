# Scope: parcel connector

## What it does
- Looks up a parcel by address, including its last sale price and date
- Lists parcels over a given acreage
- Counts parcels of a given land use in a given zip

## What it does not do
- Change the CSV
- Guess at missing values or present a close address as a match

## Cleaning rules
- Addresses: ignore case, extra spaces, and punctuation; treat St and Street, Rd and Road, Ave and Avenue, and Blvd and Boulevard as the same
- City: ignore case
- Blank heated_sqft or year_built: say "blank", never 0
- Blank sale date and price: say "no recorded sale"
- Blank owner: say "no owner listed"
- tax_district: return the value exactly as written and say its meaning is not documented in the README; never guess

## How I will know it works
- The owner of [address] matches its row in the CSV
- The same address typed differently returns the same row
- An address not in the file returns "no match"
- The acreage list and land use count match my Excel filters
- Asked what a parcel's tax_district means, it gives the value and says the meaning is not documented