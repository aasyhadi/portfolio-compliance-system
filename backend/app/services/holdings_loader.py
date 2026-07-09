import pandas as pd
from pathlib import Path


REQUIRED_COLUMNS = [
    "instrument_id",
    "instrument_name",
    "asset_class",
    "issuer_name",
    "issuer_type",
    "parent_issuer",
    "credit_rating",
    "downgraded_from",
    "market_value_sgd",
    "modified_duration",
]


def load_holdings_csv(file_path: str):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {file_path}")

    df = pd.read_csv(path)

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Kolom CSV tidak lengkap: {missing_columns}")

    df["market_value_sgd"] = pd.to_numeric(df["market_value_sgd"], errors="coerce")
    df["modified_duration"] = pd.to_numeric(df["modified_duration"], errors="coerce")

    if df["market_value_sgd"].isna().any():
        raise ValueError("Ada market_value_sgd yang tidak valid")

    if df["modified_duration"].isna().any():
        raise ValueError("Ada modified_duration yang tidak valid")

    total_nav = float(df["market_value_sgd"].sum())

    df["weight_percent"] = (df["market_value_sgd"] / total_nav) * 100

    # Bersihkan nilai NaN agar aman untuk JSON
    df = df.fillna("")

    holdings = []

    for _, row in df.iterrows():
        holdings.append({
            "instrument_id": str(row["instrument_id"]),
            "instrument_name": str(row["instrument_name"]),
            "asset_class": str(row["asset_class"]),
            "issuer_name": str(row["issuer_name"]),
            "issuer_type": str(row["issuer_type"]),
            "parent_issuer": str(row["parent_issuer"]),
            "credit_rating": str(row["credit_rating"]),
            "downgraded_from": str(row["downgraded_from"]),
            "market_value_sgd": float(row["market_value_sgd"]),
            "modified_duration": float(row["modified_duration"]),
            "weight_percent": float(row["weight_percent"]),
        })

    return {
        "total_nav": float(total_nav),
        "total_instruments": int(len(df)),
        "holdings": holdings
    }