"""Superstore Executive BI Dashboard (Streamlit + Plotly)."""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Superstore Executive Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "superstore_clean.csv"  # relative path, no local drive
INK, TEAL, AMBER, RED = "#14293B", "#0B6E78", "#E0A526", "#C8452D"

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 1280px;}
    div[data-testid="stMetric"] {background:#fff; border:1px solid #D3DEE6; border-left:5px solid #0B6E78;
        border-radius:6px; padding:12px 16px;}
    .insight {background:#14293B; color:#F4F7F9; border-radius:6px; padding:16px 20px; line-height:1.6;}
    .insight b {color:#E0A526;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading data…")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


def money(x: float) -> str:
    sign, a = ("-" if x < 0 else ""), abs(x)
    return sign + (f"${a/1e6:,.2f}M" if a >= 1e6 else f"${a/1e3:,.1f}K" if a >= 1e3 else f"${a:,.0f}")


def pct_change(cur: float, prev: float):
    return None if prev in (0, None) or np.isnan(prev) else (cur - prev) / abs(prev) * 100


def kpis(d: pd.DataFrame) -> dict:
    sales, profit = d["Sales"].sum(), d["Profit"].sum()
    return {
        "sales": sales, "profit": profit,
        "margin": profit / sales * 100 if sales else 0.0,
        "orders": d["Order ID"].nunique(),
        "discount": d["Discount"].mean() * 100 if len(d) else 0.0,
    }


df = load_data()

# ------------------------------ Sidebar filters ------------------------------
st.sidebar.header("Filters")
dmin, dmax = df["Order Date"].min().date(), df["Order Date"].max().date()
default_start = max(dmin, pd.Timestamp(dmax.year, 1, 1).date())  # latest year -> deltas vs. prior year
date_range = st.sidebar.date_input("Order date range", (default_start, dmax), min_value=dmin, max_value=dmax)
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
segments = st.sidebar.multiselect("Customer segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))
max_disc = st.sidebar.slider("Maximum discount (%)", 0, 80, 80, step=10)
st.sidebar.caption("Source: Superstore retail orders, 2015–2018 (9,994 order lines).")

st.title("Superstore Executive Dashboard")
st.caption("Where sales turn into profit, and where they don't.")

if not (isinstance(date_range, (tuple, list)) and len(date_range) == 2):
    st.info("Pick both a start and an end date to see the dashboard.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

base = df[
    df["Region"].isin(regions) & df["Category"].isin(categories)
    & df["Segment"].isin(segments) & (df["Discount"] * 100 <= max_disc)
]
cur = base[(base["Order Date"] >= start) & (base["Order Date"] <= end)]

# Empty-state handling
if cur.empty:
    st.warning("No orders match these filters. Widen the date range, select at least one region, category and segment, or raise the maximum discount.")
    st.stop()

# Prior period of equal length (for deltas)
span = end - start + pd.Timedelta(days=1)
prev = base[(base["Order Date"] >= start - span) & (base["Order Date"] < start)]
k, p = kpis(cur), (kpis(prev) if not prev.empty else None)


def delta(key, pts=False):
    if p is None:
        return None
    if pts:
        return f"{k[key] - p[key]:+.1f} pts"
    c = pct_change(k[key], p[key])
    return None if c is None else f"{c:+.1f}%"


# ------------------------------ KPI cards ------------------------------
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Sales", money(k["sales"]), delta("sales"))
c2.metric("Profit", money(k["profit"]), delta("profit"))
c3.metric("Profit margin", f"{k['margin']:.1f}%", delta("margin", pts=True))
c4.metric("Orders", f"{k['orders']:,}", delta("orders"))
c5.metric("Avg. discount", f"{k['discount']:.1f}%", delta("discount", pts=True), delta_color="inverse")
st.caption("Deltas compare with the previous period of equal length" + ("." if p else " (not available: no earlier data for this selection)."))

# ------------------------------ Automated insight ------------------------------
sub = cur.groupby("Sub-Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
reg = cur.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
reg["Margin"] = reg["Profit"] / reg["Sales"] * 100
hi = cur[cur["Discount"] > 0.3]
best_sub, worst_sub = sub["Profit"].idxmax(), sub["Profit"].idxmin()
best_reg, worst_reg = reg["Margin"].idxmax(), reg["Margin"].idxmin()
lines = [
    f"<b>{best_sub}</b> is the most profitable sub-category ({money(sub.loc[best_sub, 'Profit'])}), "
    f"while <b>{worst_sub}</b> is the weakest ({money(sub.loc[worst_sub, 'Profit'])}).",
    f"<b>{best_reg}</b> has the best margin ({reg.loc[best_reg, 'Margin']:.1f}%); "
    f"<b>{worst_reg}</b> has the lowest ({reg.loc[worst_reg, 'Margin']:.1f}%).",
]
if len(hi):
    lines.append(f"Orders discounted above 30% make up {len(hi)/len(cur):.0%} of lines and contributed <b>{money(hi['Profit'].sum())}</b> in profit.")
c = pct_change(k["sales"], p["sales"]) if p else None
if c is not None:
    lines.append(f"Sales are {'up' if c >= 0 else 'down'} <b>{abs(c):.1f}%</b> versus the previous period.")
st.markdown("#### Automated insights")
st.markdown('<div class="insight">' + "<br>".join("• " + s for s in lines) + "</div>", unsafe_allow_html=True)
st.write("")

# ------------------------------ Visual 1: Trend ------------------------------
st.subheader("Trend: monthly performance")
metric = st.radio("Metric", ["Sales", "Profit"], horizontal=True)
m = cur.groupby("Month", as_index=False)[metric].sum()
m["3-month average"] = m[metric].rolling(3, min_periods=1).mean()
fig = px.line(m, x="Month", y=[metric, "3-month average"], color_discrete_sequence=[TEAL, AMBER])
fig.update_traces(line_width=2.5)
fig.update_layout(legend_title_text="", yaxis_title=f"{metric} (USD)", xaxis_title=None, margin=dict(t=10, b=10),
                  legend=dict(orientation="h", y=1.1), template="plotly_white")
st.plotly_chart(fig, width="stretch")

# ------------------------------ Visual 2 & 3 ------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Comparison: profit by sub-category")
    s = sub.reset_index().sort_values("Profit")
    s["Result"] = np.where(s["Profit"] >= 0, "Profit", "Loss")
    fig = px.bar(s, x="Profit", y="Sub-Category", orientation="h", color="Result",
                 color_discrete_map={"Profit": TEAL, "Loss": RED}, template="plotly_white")
    fig.update_layout(margin=dict(t=10, b=10), legend_title_text="", yaxis_title=None, xaxis_title="Profit (USD)")
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Relationship: discount vs. margin")
    sc = cur.groupby("Sub-Category").agg(Discount=("Discount", "mean"), Profit=("Profit", "sum"), Sales=("Sales", "sum")).reset_index()
    sc["Margin %"] = sc["Profit"] / sc["Sales"] * 100
    sc["Avg discount %"] = sc["Discount"] * 100
    kw = {"trendline": "ols", "trendline_color_override": INK} if len(sc) >= 3 else {}
    fig = px.scatter(sc, x="Avg discount %", y="Margin %", size="Sales", hover_name="Sub-Category",
                     color_discrete_sequence=[TEAL], template="plotly_white", **kw)
    fig.update_layout(margin=dict(t=10, b=10))
    st.plotly_chart(fig, width="stretch")
    r = sc["Avg discount %"].corr(sc["Margin %"]) if len(sc) >= 3 else np.nan
    trend = "" if np.isnan(r) else f" Correlation: {r:.2f} ({'deeper discounts go with lower margins' if r < 0 else 'no negative link in this selection'})."
    st.caption("Each bubble is a sub-category; the line is an OLS fit." + trend)

# ------------------------------ Visual 4: Drill-down ------------------------------
st.subheader("Drill-down: where does each region earn or lose?")
d1, d2 = st.columns([1, 1])
with d1:
    sel_region = st.selectbox("Region", sorted(cur["Region"].unique()))
    st_df = cur[cur["Region"] == sel_region].groupby("State", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    st_df = st_df.sort_values("Profit")
    show = pd.concat([st_df.head(5), st_df.tail(5)]).drop_duplicates("State")
    fig = px.bar(show, x="Profit", y="State", orientation="h", color="Profit",
                 color_continuous_scale=[RED, "#EDEDED", TEAL], color_continuous_midpoint=0, template="plotly_white",
                 title=f"{sel_region}: five weakest and five strongest states")
    fig.update_layout(coloraxis_showscale=False, margin=dict(t=40, b=10), yaxis_title=None)
    st.plotly_chart(fig, width="stretch")
with d2:
    tm = cur.groupby(["Category", "Sub-Category"], as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    tm["Margin %"] = tm["Profit"] / tm["Sales"] * 100
    fig = px.treemap(tm, path=["Category", "Sub-Category"], values="Sales", color="Margin %",
                     color_continuous_scale=[RED, "#EDEDED", TEAL], color_continuous_midpoint=0,
                     title="Sales by product (colour = profit margin)")
    fig.update_layout(margin=dict(t=40, b=10))
    st.plotly_chart(fig, width="stretch")

# ------------------------------ Download ------------------------------
st.divider()
st.download_button("Download filtered data (CSV)", cur.drop(columns=["Month"]).to_csv(index=False).encode("utf-8"),
                   file_name="superstore_filtered.csv", mime="text/csv")
st.caption(f"{len(cur):,} order lines match the current filters.")
