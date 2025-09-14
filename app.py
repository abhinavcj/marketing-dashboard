import streamlit as st
import pandas as pd
from loader import load_marketing, load_business
from transform import prepare
from viz_helpers import timeseries_amounts, bar_by_channel, campaign_table_df, scatter_cpc_roas

st.set_page_config(layout="wide", page_title="Marketing Intelligence Dashboard")
st.title("Marketing Intelligence Dashboard")

@st.cache_data
def load_data():
    marketing = load_marketing("data")
    business = load_business("data")
    return marketing, business

marketing, business = load_data()
merged_daily, marketing_grouped, campaign_summary = prepare(business, marketing)

st.sidebar.header("Filters")
min_date = merged_daily["date"].min()
max_date = merged_daily["date"].max()
date_range = st.sidebar.date_input("Date range", value=[max_date - pd.Timedelta(days=29), max_date], min_value=min_date, max_value=max_date)
channels = st.sidebar.multiselect("Channels", options=marketing["channel"].unique().tolist(), default=marketing["channel"].unique().tolist())
campaign_search = st.sidebar.text_input("Campaign contains")

start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
md = merged_daily[(merged_daily["date"] >= start_date) & (merged_daily["date"] <= end_date)].copy()

mc = marketing[(marketing["date"] >= start_date) & (marketing["date"] <= end_date)].copy()
if channels:
    mc = mc[mc["channel"].isin(channels)]
    campaign_summary = campaign_summary[campaign_summary["channel"].isin(channels)]
if campaign_search:
    mc = mc[mc["campaign"].str.contains(campaign_search, case=False, na=False)]
    campaign_summary = campaign_summary[campaign_summary["campaign"].str.contains(campaign_search, case=False, na=False)]

total_spend = mc["spend"].sum()
total_attr_rev = mc["attributed_revenue"].sum()
orders = md["orders"].sum()
new_customers = md.get("new_customers", pd.Series([0])).sum()
gross_profit = md["gross_profit"].sum()
roas_overall = (total_attr_rev / total_spend) if total_spend else 0

k1,k2,k3,k4,k5 = st.columns(5)
k1.metric("Ad Spend", f"${total_spend:,.0f}")
k2.metric("Attributed Revenue", f"${total_attr_rev:,.0f}", delta=f"${(total_attr_rev-total_spend):,.0f}")
k3.metric("ROAS", f"{roas_overall:.2f}")
k4.metric("Orders", f"{orders:,.0f}")
k5.metric("New Customers", f"{new_customers:,.0f}")

st.markdown("---")
st.header("Trends")
ts_df = md.groupby("date", as_index=False).agg({"spend":"sum","marketing_attributed_revenue":"sum","total_revenue":"sum"})
if "marketing_attributed_revenue" not in ts_df.columns:
    ts_df["marketing_attributed_revenue"] = 0
fig_ts = timeseries_amounts(ts_df, ["spend","marketing_attributed_revenue","total_revenue"], "Spend vs Attributed Revenue vs Total Revenue")
st.plotly_chart(fig_ts, use_container_width=True)

st.header("Channel Performance")
ch_perf = mc.groupby("channel", as_index=False).agg({"impression":"sum","clicks":"sum","spend":"sum","attributed_revenue":"sum"})
ch_perf["roas"] = ch_perf.apply(lambda r: (r["attributed_revenue"]/r["spend"]) if r["spend"] else 0, axis=1)
fig_ch = bar_by_channel(ch_perf, "Spend by Channel (ROAS shown)")
st.plotly_chart(fig_ch, use_container_width=True)

st.header("Campaign Performance")
camp_df = campaign_table_df(campaign_summary)
st.dataframe(camp_df[["channel","campaign","tactic","state","impression","clicks","spend","attributed_revenue","roas","cpc","ctr"]].fillna(0), height=320)
csv = camp_df.to_csv(index=False).encode("utf-8")
st.download_button("Download campaign CSV", csv, "campaign_summary.csv", "text/csv")

st.header("Efficiency: CPC vs ROAS")
fig_scatter = scatter_cpc_roas(camp_df, "CPC vs ROAS (bubble size = spend)")
st.plotly_chart(fig_scatter, use_container_width=True)

st.header("Suggested actions")
high_roas = camp_df[(camp_df["roas"] > 3)].sort_values("spend", ascending=False).head(5)
low_roas = camp_df[(camp_df["roas"] > 0) & (camp_df["roas"] < 1)].sort_values("spend", ascending=False).head(5)
if not high_roas.empty:
    st.subheader("Candidates to scale")
    for _, r in high_roas.iterrows():
        st.write(f"- {r['channel']} / {r['campaign']} — ROAS {r['roas']:.2f}, Spend ${r['spend']:.0f}")
if not low_roas.empty:
    st.subheader("Candidates to pause / audit")
    for _, r in low_roas.iterrows():
        st.write(f"- {r['channel']} / {r['campaign']} — ROAS {r['roas']:.2f}, Spend ${r['spend']:.0f}")

st.markdown("---")
st.write("Export the campaign CSV for deeper analysis. Adjust filters to drill into channels, campaigns, and dates.")

