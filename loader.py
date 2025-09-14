import pandas as pd
from pathlib import Path

def _clean_columns(df):
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )
    return df

def _load_csv(path):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"{path} not found")
    df = pd.read_csv(p)
    df = _clean_columns(df)
    return df

def load_marketing(data_dir="data"):
    fb = _load_csv(Path(data_dir) / "Facebook.csv")
    gg = _load_csv(Path(data_dir) / "Google.csv")
    tt = _load_csv(Path(data_dir) / "TikTok.csv")
    for d, name in [(fb, "facebook"), (gg, "google"), (tt, "tiktok")]:
        d["channel"] = name.capitalize()
    df = pd.concat([fb, gg, tt], ignore_index=True, sort=False)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    else:
        raise KeyError("marketing CSVs must contain a 'date' column")
    numeric_cols = ["impression", "impressions", "clicks", "spend", "attributed_revenue", "revenue", "attributed_revenue"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    # unify attributed revenue column name
    if "attributed_revenue" not in df.columns:
        if "revenue" in df.columns:
            df["attributed_revenue"] = df["revenue"]
        elif "attributed_revenue" in df.columns:
            df["attributed_revenue"] = df["attributed_revenue"]
        else:
            df["attributed_revenue"] = 0
    if "impression" not in df.columns and "impressions" in df.columns:
        df["impression"] = df["impressions"]
    if "clicks" not in df.columns:
        df["clicks"] = 0
    if "spend" not in df.columns:
        df["spend"] = 0
    for c in ["campaign", "tactic", "state"]:
        if c not in df.columns:
            df[c] = ""
    return df

def load_business(data_dir="data"):
    df = _load_csv(Path(data_dir) / "Business.csv")
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    else:
        raise KeyError("Business.csv must contain a 'date' column")
    numeric_cols = ["orders", "new_orders", "new_customers", "total_revenue", "gross_profit", "cogs"]
    for col in numeric_cols:
        if col not in df.columns:
            df[col] = 0
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df
