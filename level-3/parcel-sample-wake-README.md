# Wake County parcel sample

250 parcel records. A parcel is one piece of land in the county's tax records. The data
is synthetic (made up) but shaped like a real county export. You use it in Modules 3.1
and 3.2.

It is messy on purpose, because real county data is:

- `heated_sqft` (heated square feet) is blank for vacant land, and blank is not zero
- `year_built` is blank for vacant land and missing on a few improved parcels (parcels with a building) too
- `last_sale_date` and `last_sale_price` are blank where a parcel has never sold
- `city` appears in several casings (different capitalization), so grouping by it without cleaning gives wrong counts
- `site_address` has inconsistent spacing on some rows
- `owner_name` mixes individuals (`LASTNAME, FIRSTNAME`, or `LASTNAME, FIRSTNAME & SPOUSE` for a couple), LLCs, and trusts. A few names are in different casing, and a few rows have no owner at all, so a search by owner has to ignore case and handle a blank
- `tax_district` is the column whose meaning is not obvious from its name

The assignment is deciding what to do about each of these, and you cannot skip the cleaning.

## Questions your data connection must answer

1. What is the record for a given address
2. Which parcels are over an acre
3. What did a given parcel last sell for, and when
4. How many parcels of a given land use are in a given zip

Question 1 is the hard one, because the address a person types rarely matches the address in the county's record.
