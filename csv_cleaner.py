import marimo

__generated_with = "0.23.16"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np

    return mo, pd


@app.cell
def _(pd):
    df = pd.read_csv('trade-register.csv')
    df.head()

    return (df,)


@app.cell
def _(df):
    df_clean = df.drop(df.columns[[3,5,9]], axis=1)
    return (df_clean,)


@app.cell
def _(df_clean):
    df_clean.head()
    return


@app.cell
def _(df_clean):
    #df_clean['Duration of delivery, years'] = len(str(df['Year(s) of delivery'][]).split())
    delivery_years = df_clean['Year(s) of delivery']
    delivery_years = [str(x).split() for x in delivery_years]
    delivery_years = [len(x) for x in delivery_years]
    return (delivery_years,)


@app.cell
def _(delivery_years, df_clean):
    df_clean['Duration of delivery, years'] = delivery_years
    df_clean['Avg. delivered per year'] = df_clean['Number ordered']/df_clean['Duration of delivery, years']
    df_clean.head()
    return


@app.cell
def _(df_clean):
    #Add NATO_Europe flag, to filter deliveries only to countries that were part of NATO at a time of order
    nato_accession_years = {
        1949: ['Belgium', 'Canada', 'Denmark', 'France', 'Iceland', 'Italy', 'Luxembourg', 'United States', 'Netherlands', 'Norway', 'Portugal', 'United Kingdom'],
        1952: ['Greece', 'Turkey'],
        1955: ['Germany'],
        1982: ['Spain'],
        1999: ['Czech Republic', 'Hungary', 'Poland'],
        2004: ['Bulgaria', 'Estonia', 'Latvia', 'Lithuania', 'Romania', 'Slovakia', 'Slovenia'],
        2009: ['Albania', 'Croatia'],
        2017: ['Montenegro'],
        2020: ['North Macedonia'],
        2023: ['Finland'],
        2024: ['Sweden']
    }
    # If transfer during or after year of join, add flag
    nato_accession_years = {
        country: year 
        for year, countries in nato_accession_years.items() 
        for country in countries
    }

    # 3. Map the accession year to each row's Recipient
    accession_series_recepient = df_clean['Recipient'].map(nato_accession_years)
    accession_series_supplier = df_clean['Supplier'].map(nato_accession_years)


    # 4. Create the flag (1 if order year >= accession year, 0 otherwise)
    df_clean['recepient_in_nato_at_order'] = (
        accession_series_recepient.notna() & (df_clean['Year of order'] >= accession_series_recepient)
    ).astype(int)
    df_clean['supplier_in_nato_at_order'] = (
        accession_series_supplier.notna() & (df_clean['Year of order'] >= accession_series_supplier)
    ).astype(int)
    df_clean['is_nato_at_order'] = df_clean['recepient_in_nato_at_order'] + df_clean['supplier_in_nato_at_order']
    return


@app.cell
def _(df_clean):
    nato_transfers = df_clean[df_clean['is_nato_at_order'] > 0]
    return (nato_transfers,)


@app.cell
def _(nato_transfers):
    nato_transfers.head()
    return


@app.cell
def _(nato_transfers, pd):
    # --- Conflict Data ---
    conflicts = [
        {"name": "Bosnia", "start": 1992, "end": 1995, "color": "gray"},
        {"name": "Kosovo", "start": 1998, "end": 1999, "color": "lightcoral"},
        {"name": "Afghanistan", "start": 2001, "end": 2021, "color": "khaki"},
        {"name": "Iraq", "start": 2003, "end": 2011, "color": "lightblue"},
        {"name": "Libya", "start": 2011, "end": 2011, "color": "plum"},
        {"name": "Ukraine (Crimea+Donbas)", "start": 2014, "end": 2022, "color": "orange"},
        {"name": "Ukraine (full-scale)", "start": 2022, "end": 2025, "color": "navy"}
    ]
    # Ensure Year is numeric
    nato_transfers['Year of order'] = pd.to_numeric(nato_transfers['Year of order'], errors='coerce')

    for conflict in conflicts:
        name = conflict["name"]
        start = conflict["start"]
        end = conflict["end"]
    
        # Create the flag: 1 if within range, 0 otherwise
        # This uses vectorization which is the "pandas way"
        nato_transfers[f"{name}_flag"] = (
            (nato_transfers["Year of order"] >= start) & 
            (nato_transfers["Year of order"] <= end)
        ).astype(int)
    return


@app.cell
def _(nato_transfers):
    nato_transfers.head()
    return


@app.cell(hide_code=True)
def _(mo, nato_transfers):
    _df = mo.sql(
        f"""
        select * from nato_transfers where "Ukraine (Crimea+Donbas)_flag" = 1 and recepient_in_nato_at_order = 1 order by "SIPRI TIV for total order";
        """
    )
    return


@app.cell(hide_code=True)
def _(mo, nato_transfers):
    _df = mo.sql(
        f"""
        select DISTINCT("Weapon description") from nato_transfers;
        """
    )
    return


@app.cell(hide_code=True)
def _(mo, nato_transfers):
    _df = mo.sql(
        f"""
        SELECT
            Recipient, sum("SIPRI TIV for total order") as order_sum, "Year of order", "Weapon designation"
        FROM
            nato_transfers
        where Supplier = 'United States' and Recipient = 'United Kingdom'
            group by Recipient, "Year of order", "Weapon designation"
            order by order_sum desc;
        """
    )
    return


if __name__ == "__main__":
    app.run()
