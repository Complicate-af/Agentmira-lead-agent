import pandas as pd
from pathlib import Path


def load_listings():
    df = pd.read_csv("data/miami_mls_listings.csv")
    return df


def create_quality_log(df):

    log_lines = []

    log_lines.append("# Data Quality Report\n")

    # Missing values

    missing_beds = df["bedrooms"].isna().sum()
    missing_baths = df["bathrooms"].isna().sum()

    log_lines.append(
        f"- Missing bedrooms values: {missing_beds}"
    )

    log_lines.append(
        f"- Missing bathrooms values: {missing_baths}"
    )

    # Duplicate addresses

    duplicates = (
        df.groupby("address")
        .size()
        .reset_index(name="count")
    )

    duplicates = duplicates[
        duplicates["count"] > 1
    ]

    log_lines.append(
        f"- Duplicate addresses found: {len(duplicates)}"
    )

    for _, row in duplicates.iterrows():
        log_lines.append(
            f"  - Duplicate address: {row['address']}"
        )

    # Price anomalies

    high_price = df[
        df["price"] > 50000000
    ]

    log_lines.append(
        f"- Listings above $50M: {len(high_price)}"
    )

    for _, row in high_price.iterrows():
        log_lines.append(
            f"  - High price anomaly: {row['listing_id']} | ${row['price']}"
        )

    # Square footage anomalies

    tiny_sqft = df[
        df["sqft"] < 100
    ]

    log_lines.append(
        f"- Listings below 100 sqft: {len(tiny_sqft)}"
    )

    for _, row in tiny_sqft.iterrows():
        log_lines.append(
            f"  - Tiny sqft anomaly: {row['listing_id']} | {row['sqft']} sqft"
        )

    # Create output folder if needed

    Path("output").mkdir(
        exist_ok=True
    )

    # Save report

    with open(
        "output/data_quality_log.md",
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            "\n".join(log_lines)
        )

    print(
        "\nData quality log generated."
    )


if __name__ == "__main__":

    df = load_listings()

    create_quality_log(df)