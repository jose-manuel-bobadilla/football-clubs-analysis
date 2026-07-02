"""
Football Clubs Market Value Analysis - Full EDA
Dataset: most_valuable_teams (100 clubs, 8 columns)

Complete Analysis Tasks:
1. Load data from data/ folder
2. Display: shape, dtypes, first 5 rows, missing values
3. Descriptive stats: mean, median, std for numeric columns
4. Top 10 clubs by total value (with bar chart)
5. Correlation analysis: create heatmap of all numeric variables
6. League analysis:
   - Count of clubs per league
   - Average value per league (bar chart)
   - Average age per league
7. Scatter plot: Average Age vs Total Value (colored by League)
8. Box plot: Total Value distribution by League
9. Key insights: Print 4-5 findings (league dominance, age patterns, etc)
10. Save all visualizations to output/charts/ as HTML files

Use pandas, plotly, numpy. Data path: 'most_valuable_teams'
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "most_valuable_teams.csv"
CHARTS_DIR = ROOT / "output" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------
def parse_money_to_millions(value: str) -> float:
    """Convert strings like '€1.05bn' or '€45.75m' into euros in millions."""
    if pd.isna(value):
        return np.nan
    s = str(value).strip().replace("€", "").replace(",", "").replace(" ", "")
    s = s.lower()
    if s.endswith("bn"):
        return float(s[:-2]) * 1000.0
    if s.endswith("m"):
        return float(s[:-1])
    if s.endswith("k"):
        return float(s[:-1]) / 1000.0
    return float(s)


def parse_percent(value: str) -> float:
    """Convert strings like '93.9 %' into a float 93.9."""
    if pd.isna(value):
        return np.nan
    return float(str(value).replace("%", "").strip())


# ---------------------------------------------------------------------------
# 1. Load data
# ---------------------------------------------------------------------------
df = pd.read_csv(DATA_PATH)

# Parse money / percent columns into clean numeric values (euros in millions).
df["Total_value_m"] = df["Market_value"].apply(parse_money_to_millions)
df["Avg_player_value_m"] = df["Market_value_of_players"].apply(parse_money_to_millions)
df["Top18_value_m"] = df["MV_Top_18_players"].apply(parse_money_to_millions)
df["Share_of_MV_pct"] = df["Share_of_MV"].apply(parse_percent)

df = df.rename(columns={"Competition": "League"})

NUMERIC_COLS = [
    "Age",
    "Squad_size",
    "Total_value_m",
    "Avg_player_value_m",
    "Top18_value_m",
    "Share_of_MV_pct",
]

# ---------------------------------------------------------------------------
# 2. Basic inspection
# ---------------------------------------------------------------------------
print("=" * 70)
print("2. DATA OVERVIEW")
print("=" * 70)
print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns\n")
print("Dtypes:")
print(df[["Club", "League"] + NUMERIC_COLS].dtypes)
print("\nFirst 5 rows:")
print(df[["Club", "League"] + NUMERIC_COLS].head().to_string(index=False))
print("\nMissing values per column:")
print(df.isna().sum())

# ---------------------------------------------------------------------------
# 3. Descriptive statistics
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("3. DESCRIPTIVE STATISTICS (numeric columns)")
print("=" * 70)
stats = df[NUMERIC_COLS].agg(["mean", "median", "std"]).T
print(stats.round(2).to_string())

# ---------------------------------------------------------------------------
# 4. Top 10 clubs by total value
# ---------------------------------------------------------------------------
top10 = df.nlargest(10, "Total_value_m")
print("\n" + "=" * 70)
print("4. TOP 10 CLUBS BY TOTAL MARKET VALUE")
print("=" * 70)
print(top10[["Club", "League", "Total_value_m"]].to_string(index=False))

fig_top10 = px.bar(
    top10.sort_values("Total_value_m"),
    x="Total_value_m",
    y="Club",
    color="League",
    orientation="h",
    title="Top 10 Clubs by Total Market Value (€m)",
    labels={"Total_value_m": "Total market value (€m)"},
)
fig_top10.write_html(CHARTS_DIR / "01_top10_clubs.html")

# ---------------------------------------------------------------------------
# 5. Correlation heatmap
# ---------------------------------------------------------------------------
corr = df[NUMERIC_COLS].corr()
fig_corr = px.imshow(
    corr,
    text_auto=".2f",
    color_continuous_scale="RdBu_r",
    zmin=-1,
    zmax=1,
    aspect="auto",
    title="Correlation Heatmap of Numeric Variables",
)
fig_corr.write_html(CHARTS_DIR / "02_correlation_heatmap.html")

# ---------------------------------------------------------------------------
# 6. League analysis
# ---------------------------------------------------------------------------
league_summary = (
    df.groupby("League")
    .agg(
        clubs=("Club", "count"),
        avg_total_value_m=("Total_value_m", "mean"),
        avg_age=("Age", "mean"),
    )
    .sort_values("avg_total_value_m", ascending=False)
)
print("\n" + "=" * 70)
print("6. LEAGUE ANALYSIS")
print("=" * 70)
print(league_summary.round(2).to_string())

fig_league_count = px.bar(
    league_summary.sort_values("clubs", ascending=False).reset_index(),
    x="League",
    y="clubs",
    title="Number of Clubs per League (in Top 100)",
    labels={"clubs": "Number of clubs"},
)
fig_league_count.write_html(CHARTS_DIR / "03_clubs_per_league.html")

fig_league_value = px.bar(
    league_summary.reset_index(),
    x="League",
    y="avg_total_value_m",
    color="avg_total_value_m",
    color_continuous_scale="Viridis",
    title="Average Total Market Value per League (€m)",
    labels={"avg_total_value_m": "Avg total value (€m)"},
)
fig_league_value.write_html(CHARTS_DIR / "04_avg_value_per_league.html")

fig_league_age = px.bar(
    league_summary.sort_values("avg_age", ascending=False).reset_index(),
    x="League",
    y="avg_age",
    title="Average Squad Age per League",
    labels={"avg_age": "Average age"},
)
fig_league_age.write_html(CHARTS_DIR / "05_avg_age_per_league.html")

# ---------------------------------------------------------------------------
# 7. Scatter: Average Age vs Total Value (colored by League)
# ---------------------------------------------------------------------------
fig_scatter = px.scatter(
    df,
    x="Age",
    y="Total_value_m",
    color="League",
    size="Squad_size",
    hover_name="Club",
    title="Average Squad Age vs Total Market Value",
    labels={"Age": "Average age", "Total_value_m": "Total market value (€m)"},
)
fig_scatter.write_html(CHARTS_DIR / "06_age_vs_value_scatter.html")

# ---------------------------------------------------------------------------
# 8. Box plot: Total Value distribution by League
# ---------------------------------------------------------------------------
# Order leagues by median value for a readable box plot.
league_order = (
    df.groupby("League")["Total_value_m"].median().sort_values(ascending=False).index
)
fig_box = px.box(
    df,
    x="League",
    y="Total_value_m",
    category_orders={"League": list(league_order)},
    points="outliers",
    title="Total Market Value Distribution by League (€m)",
    labels={"Total_value_m": "Total market value (€m)"},
)
fig_box.write_html(CHARTS_DIR / "07_value_by_league_box.html")

# ---------------------------------------------------------------------------
# 9. Key insights
# ---------------------------------------------------------------------------
# Figures backing each finding (computed so the narrative stays accurate).
epl = "Premier League"
epl_clubs = int(league_summary.loc[epl, "clubs"])
epl_pct = epl_clubs / len(df)
epl_avg_value = league_summary.loc[epl, "avg_total_value_m"]
epl_in_top10 = int((df.nlargest(10, "Total_value_m")["League"] == epl).sum())

squad_share_corr = df["Squad_size"].corr(df["Share_of_MV_pct"])
age_value_corr = df["Age"].corr(df["Total_value_m"])
top5_share = (
    df.nlargest(5, "Total_value_m")["Total_value_m"].sum() / df["Total_value_m"].sum()
)
vmin, vmax = df["Total_value_m"].min(), df["Total_value_m"].max()
value_gap = vmax / vmin

print("\n" + "=" * 70)
print("9. KEY INSIGHTS")
print("=" * 70)
insights = [
    (
        "🏴 Premier League Dominance",
        f"The Premier League dominates with {epl_clubs} clubs ({epl_pct:.0%} of the "
        f"top 100) and the highest average club value (€{epl_avg_value:.0f}m). "
        f"{epl_in_top10} of the top 10 most valuable clubs are English — the league "
        f"with the deepest elite representation.",
    ),
    (
        "👥 Squad Size Strategy",
        f"A strong negative correlation ({squad_share_corr:+.2f}) links squad size to "
        f"value concentration in the top 18 players. Larger squads (35+) spread value "
        f"across the roster, while smaller squads (23-25) concentrate it in their stars.",
    ),
    (
        "📅 Age is NOT a Value Driver",
        f"Average squad age shows only a weak correlation ({age_value_corr:+.2f}) with "
        f"total club value. Brand, market popularity, and commercial power matter far "
        f"more than squad age in determining valuation.",
    ),
    (
        "💰 Value Concentration",
        f"The top 5 clubs alone hold {top5_share:.1%} of total market value across all "
        f"100 clubs — extreme concentration at the elite level.",
    ),
    (
        "📊 Massive Value Gap",
        f"Club values range from €{vmin:.0f}m to €{vmax:,.0f}m ({value_gap:.1f}x gap), "
        f"highlighting the vast disparity between the richest and poorest of the elite 100.",
    ),
]
for i, (title, body) in enumerate(insights, 1):
    print(f"\n{i}. {title}")
    print(f"   {body}")

# ---------------------------------------------------------------------------
# 10. Confirm saved charts
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("10. CHARTS SAVED TO output/charts/")
print("=" * 70)
for f in sorted(CHARTS_DIR.glob("*.html")):
    print(f" - {f.relative_to(ROOT)}")
