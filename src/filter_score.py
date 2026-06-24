import json
import pandas as pd
from pathlib import Path
import os


def load_listings():

    return pd.read_csv(
        "data/miami_mls_listings.csv"
    )


def load_buyer(lead_id):

    with open(
        f"output/extracted/{lead_id}.json",
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


def calculate_score(
    listing,
    buyer
):

    score = 0

    # PRICE SCORE

    budget = buyer.get(
        "budget_max"
    )

    if budget:

        price = listing["price"]

        if price <= budget:

            score += 40

        elif price <= budget * 1.2:

            score += 20

    # FEATURE SCORE

    features = str(
        listing["features"]
    ).lower()

    for item in buyer.get(
        "must_haves",
        []
    ):

        if item.lower() in features:

            score += 15

    for item in buyer.get(
        "nice_to_haves",
        []
    ):

        if item.lower() in features:

            score += 5

    # FRESHNESS SCORE

    days = listing.get(
        "days_on_market",
        999
    )

    if days <= 30:

        score += 20

    elif days <= 90:

        score += 10

    return score


def shortlist_properties(
    lead_id
):

    buyer = load_buyer(
        lead_id
    )

    df = load_listings()

    # STATUS FILTER

    df = df[
        df["listing_status"].isin(
            [
                "Active",
                "Active Under Contract"
            ]
        )
    ]

    # LOCATION FILTER

    locations = [
        x.lower()
        for x in buyer.get(
            "locations",
            []
        )
    ]

    if locations:

        # Skip filtering for county-wide searches

        if "miami-dade" not in locations:

            df = df[
                df["neighborhood"]
                .str.lower()
                .isin(locations)
            ]

    # BED FILTER

        # BED FILTER

    beds = buyer.get(
        "beds_min"
    )

    if beds:

        df = df[
            (
                df["bedrooms"]
                >= beds
            )
            |
            (
                df["bedrooms"]
                .isna()
            )
        ]

    results = []

    for _, row in df.iterrows():

        score = calculate_score(
            row,
            buyer
        )

        results.append(
            {
                "mls_number": row["mls_number"],
                "address": row["address"],
                "price": row["price"],
                "bedrooms": row["bedrooms"],
                "bathrooms": row["bathrooms"],
                "sqft": row["sqft"],
                "neighborhood": row["neighborhood"],
                "property_type": row["property_type"],
                "days_on_market": row["days_on_market"],
                "features": row["features"],
                "description": row["description"],
                "score": score
            }
        )

    if beds:

        df = df[
            (
                df["bedrooms"] >= beds
            )
            |
            (
                df["bedrooms"].isna()
            )
        ]

    results = []

    for _, row in df.iterrows():

        score = calculate_score(
            row,
            buyer
        )

        results.append(
            {
                "mls_number": row["mls_number"],
                "address": row["address"],
                "price": row["price"],
                "bedrooms": row["bedrooms"],
                "bathrooms": row["bathrooms"],
                "sqft": row["sqft"],
                "neighborhood": row["neighborhood"],
                "property_type": row["property_type"],
                "days_on_market": row["days_on_market"],
                "features": row["features"],
                "description": row["description"],
                "score": score
            }
        )

    results = sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )

    results = results[:8]

    Path(
        "output/shortlist"
    ).mkdir(
        exist_ok=True
    )

    with open(
        f"output/shortlist/{lead_id}.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            results,
            f,
            indent=4
        )

    print(
        f"Saved shortlist for {lead_id}"
    )


if __name__ == "__main__":

    extracted_files = os.listdir(
        "output/extracted"
    )

    for file in extracted_files:

        lead_id = file.replace(
            ".json",
            ""
        )

        shortlist_properties(
            lead_id
        )