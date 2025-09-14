import plotly.express as px

def timeseries_amounts(df, cols, title):
    fig = px.line(df, x="date", y=cols, labels={"value":"Amount","variable":"Metric","date":"Date"}, title=title)
    fig.update_layout(legend_title_text="Metric")
    return fig

def bar_by_channel(df, title):
    fig = px.bar(df, x="channel", y="spend", text=df.get("roas", None), title=title)
    return fig

def campaign_table_df(campaign_summary):
    return campaign_summary.sort_values("spend", ascending=False)

def scatter_cpc_roas(df, title):
    fig = px.scatter(df, x="cpc", y="roas", size="spend", color="channel", hover_data=["campaign","tactic","state"], title=title)
    fig.update_layout(xaxis_title="CPC ($)", yaxis_title="ROAS")
    return fig
