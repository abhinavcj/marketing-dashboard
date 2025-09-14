import pandas as pd
import numpy as np

def safe_div(a, b):
    return np.where(b == 0, 0, a / b)

def prepare(daily_business, marketing):
    marketing = marketing.copy()
    daily_business = daily_business.copy()
    marketing_grouped = (
        marketing.groupby(["date", "channel"], as_index=False)
        .agg({
            "impression": "sum",
            "clicks": "sum",
            "spend": "sum",
            "attributed_revenue": "sum"
        })
    )
    marketing_total = (
        marketing.groupby("date", as_index=False)
        .agg({
            "impression": "sum",
            "clicks": "sum",
            "spend": "sum",
            "attributed_revenue": "sum"
        })
        .rename(columns={"impression":"impression", "clicks":"clicks", "spend":"spend", "attributed_revenue":"marketing_attributed_revenue"})
    )
    merged = pd.merge(daily_business, marketing_total, on="date", how="left").fillna(0)
    merged["roas"] = safe_div(merged["marketing_attributed_revenue"], merged["spend"])
    merged["avg_order_value"] = safe_div(merged["total_revenue"], merged["orders"])
    merged["revenue_per_click"] = safe_div(merged["marketing_attributed_revenue"], merged["clicks"])
    merged = merged.sort_values("date")
    merged["spend_7d"] = merged["spend"].rolling(7, min_periods=1).sum()
    merged["total_revenue_7d"] = merged["total_revenue"].rolling(7, min_periods=1).sum()
    merged["orders_7d"] = merged["orders"].rolling(7, min_periods=1).sum()
    campaign_summary = (
        marketing.groupby(["channel","campaign","tactic","state"], as_index=False)
        .agg({"impression":"sum","clicks":"sum","spend":"sum","attributed_revenue":"sum"})
    )
    campaign_summary["roas"] = safe_div(campaign_summary["attributed_revenue"], campaign_summary["spend"])
    campaign_summary["cpc"] = safe_div(campaign_summary["spend"], campaign_summary["clicks"])
    campaign_summary["ctr"] = safe_div(campaign_summary["clicks"], campaign_summary["impression"])
    return merged, marketing_grouped, campaign_summary
