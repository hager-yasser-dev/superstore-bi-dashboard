# 📊 Superstore Executive BI Dashboard

An interactive executive dashboard built with **Streamlit** and **Plotly** that shows where a retailer's sales turn into profit, and where discounts quietly destroy it.

🔗 **Live app:** https://REPLACE-WITH-YOUR-APP.streamlit.app  
💻 **Source:** https://github.com/REPLACE-WITH-YOUR-USERNAME/superstore-bi-dashboard

![Dashboard overview](screenshots/dashboard-top.png)

## Data
**Superstore** retail orders (the well-known sample retail dataset), 4 years of US orders (2015–2018): **9,994 order lines · 5,009 orders · 793 customers · $2.30M sales · $286K profit**.
Raw file source: [leonism/sample-superstore](https://github.com/leonism/sample-superstore).
`scripts/clean_data.py` removes 806 blank padding rows, fixes data types, drops duplicates and adds `Profit Margin` and `Year`, producing `data/superstore_clean.csv`. The app loads it via a relative path and `@st.cache_data`.

## Features
| Requirement | Implementation |
|---|---|
| Sidebar filters (+ empty-state handling) | Date range, Region, Category, Segment, Max discount. Empty selections show a clear warning instead of an error |
| KPI cards with deltas | Sales, Profit, Profit margin, Orders, Avg. discount, each compared with the previous period of equal length |
| Interactive Plotly visuals | **Trend** (monthly line + 3-month average, metric toggle) · **Comparison** (profit by sub-category) · **Relationship** (discount vs. margin with OLS trendline) · **Drill-down** (state bars per region + product treemap) |
| Automated insight callout | Text generated from the filtered data (best/worst sub-category, best/worst region, high-discount impact, sales change) |
| Filtered CSV download | `st.download_button` exports exactly the filtered rows |
| Custom theme | `.streamlit/config.toml` |

![Charts](screenshots/dashboard-charts.png)
![Drill-down](screenshots/dashboard-drilldown.png)

<img src="screenshots/mobile.png" alt="Mobile view" width="260">

## 3 actionable business recommendations
1. **Cap discounts at 30%.** Across 2015–2018, orders discounted over 40% (9% of order lines) lost **$99.6K**, and those discounted 20–40% lost another **$35.8K**, while undiscounted orders earned **+$321K**.
2. **Fix or exit unprofitable Furniture lines.** Furniture earns only a **2.5% margin** versus about 17% for the other two categories. *Tables* alone lost **$17.7K** (average discount 26%) and *Bookcases* lost $3.5K. Reprice, renegotiate supplier cost, or cut discounting on these.
3. **Align the Central region's discount policy with West.** Central averages a **24% discount** (West: 11%) and has the lowest margin, **7.9%** (West: 14.9%); its Furniture margin is negative (−1.8%). Protect the winners: Copiers (+$55.6K profit) and Technology (17.4% margin).

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
Push to GitHub → [share.streamlit.io](https://share.streamlit.io) → **Create app** → choose this repo, branch `main`, main file `app.py` → **Deploy**.

## Project structure
```
app.py                       Streamlit dashboard
data/superstore_clean.csv    Cleaned dataset
scripts/clean_data.py        Reproducible cleaning step
.streamlit/config.toml       Theme
requirements.txt  .gitignore  README.md  screenshots/
```
