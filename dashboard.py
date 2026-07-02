"""
Create a Streamlit dashboard for Football Clubs Analysis.

Requirements:
1. Title: "Football Clubs Market Value Analysis"
2. Sidebar with metrics: Total clubs, leagues, avg age, value range
3. Load data from data/ (most_valuable_teams.csv or similar)
4. Display 5 sections in tabs or expandable:
   a) Data Overview - show first 10 rows, shape, missing values
   b) Top 10 Clubs - bar chart of top 10 by value (use Plotly)
   c) League Analysis - metrics table + bar charts (clubs per league, avg value per league)
   d) Correlations - heatmap of numeric variables
   e) Insights - display 5 key findings in text
5. Colors: professional blue theme
6. Make it responsive and interactive

Use: streamlit, pandas, plotly

Run with:  streamlit run dashboard.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Config & theme
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "most_valuable_teams.csv"

# Professional dark-navy palette with blue accents.
BG = "#0e1726"          # main app background (dark navy)
BG_PANEL = "#16233b"    # cards / sidebar / tables
BG_HOVER = "#1e304f"    # subtle hover / borders
TEXT = "#e6edf7"        # primary light text
TEXT_MUTED = "#9fb2cc"  # secondary text
BLUE_DARK = "#0b3d91"
BLUE = "#3b82f6"        # accent blue (bright enough on dark bg)
BLUE_LIGHT = "#60a5fa"
BLUE_SEQ = "Blues"

st.set_page_config(
    page_title="Football Clubs Market Value Analysis",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Shared Plotly styling so charts match the dark theme.
PLOTLY_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=TEXT),
    title_font=dict(color=TEXT),
)

st.markdown(
    f"""
    <style>
    /* Main background + base text */
    .stApp {{ background-color: {BG}; color: {TEXT}; }}
    .stApp, .stApp p, .stApp label, .stApp span, .stApp li,
    [data-testid="stMarkdownContainer"] {{ color: {TEXT}; }}

    /* Headers stand out in bright blue */
    h1, h2, h3, h4 {{ color: {BLUE_LIGHT} !important; font-weight: 700; }}
    [data-testid="stCaptionContainer"] {{ color: {TEXT_MUTED} !important; }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {BG_PANEL};
        border-right: 1px solid {BG_HOVER};
    }}
    [data-testid="stSidebar"] * {{ color: {TEXT}; }}

    /* Metric cards */
    [data-testid="stMetric"] {{
        background-color: {BG_PANEL};
        border: 1px solid {BG_HOVER};
        border-radius: 10px;
        padding: 14px 16px;
    }}
    [data-testid="stMetricValue"] {{ color: {TEXT}; font-weight: 700; }}
    [data-testid="stMetricLabel"] {{ color: {TEXT_MUTED}; }}

    /* Tabs */
    [data-testid="stTabs"] button[role="tab"] {{ color: {TEXT_MUTED}; }}
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
        color: {BLUE_LIGHT};
        border-bottom-color: {BLUE_LIGHT};
    }}

    /* Dataframes / tables */
    [data-testid="stDataFrame"] {{
        background-color: {BG_PANEL};
        border: 1px solid {BG_HOVER};
        border-radius: 8px;
    }}

    /* Expander + inputs */
    [data-testid="stExpander"] {{
        background-color: {BG_PANEL};
        border: 1px solid {BG_HOVER};
        border-radius: 8px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

NUMERIC_COLS = [
    "Age",
    "Squad_size",
    "Total_value_m",
    "Avg_player_value_m",
    "Top18_value_m",
    "Share_of_MV_pct",
]


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------
def parse_money_to_millions(value) -> float:
    """Convert strings like '€1.05bn' or '€45.75m' into euros in millions."""
    if pd.isna(value):
        return np.nan
    s = str(value).strip().replace("€", "").replace(",", "").replace(" ", "").lower()
    if s.endswith("bn"):
        return float(s[:-2]) * 1000.0
    if s.endswith("m"):
        return float(s[:-1])
    if s.endswith("k"):
        return float(s[:-1]) / 1000.0
    return float(s)


def parse_percent(value) -> float:
    """Convert strings like '93.9 %' into a float 93.9."""
    if pd.isna(value):
        return np.nan
    return float(str(value).replace("%", "").strip())


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["Total_value_m"] = df["Market_value"].apply(parse_money_to_millions)
    df["Avg_player_value_m"] = df["Market_value_of_players"].apply(parse_money_to_millions)
    df["Top18_value_m"] = df["MV_Top_18_players"].apply(parse_money_to_millions)
    df["Share_of_MV_pct"] = df["Share_of_MV"].apply(parse_percent)
    return df.rename(columns={"Competition": "League"})


df = load_data()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("⚽ Football Clubs Market Value Analysis")
st.caption(
    "Interactive exploration of the 100 most valuable football clubs. "
    "Values shown in € millions."
)

# ---------------------------------------------------------------------------
# Sidebar metrics + filter
# ---------------------------------------------------------------------------
st.sidebar.header("Overview")
st.sidebar.metric("Total clubs", f"{df.shape[0]}")
st.sidebar.metric("Leagues", f"{df['League'].nunique()}")
st.sidebar.metric("Average squad age", f"{df['Age'].mean():.1f} yrs")
st.sidebar.metric(
    "Value range (€m)",
    f"{df['Total_value_m'].min():.0f} – {df['Total_value_m'].max():.0f}",
)

st.sidebar.divider()
st.sidebar.subheader("Filter")
leagues = sorted(df["League"].unique())
selected = st.sidebar.multiselect(
    "Leagues", options=leagues, default=leagues,
    help="Filter the whole dashboard by league.",
)
fdf = df[df["League"].isin(selected)] if selected else df

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_overview, tab_top10, tab_league, tab_corr, tab_insights = st.tabs(
    ["📋 Data Overview", "🏆 Top 10 Clubs", "🌍 League Analysis", "🔗 Correlations", "💡 Insights"]
)

# --- a) Data Overview ------------------------------------------------------
with tab_overview:
    st.subheader("Data Overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows", f"{fdf.shape[0]}")
    c2.metric("Columns", f"{df.shape[1]}")
    c3.metric("Missing values", f"{int(fdf.isna().sum().sum())}")

    st.markdown("**First 10 rows**")
    st.dataframe(
        fdf[["Club", "League"] + NUMERIC_COLS].head(10),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Missing values per column"):
        st.dataframe(
            fdf.isna().sum().rename("missing").to_frame(),
            use_container_width=True,
        )

    with st.expander("Descriptive statistics"):
        st.dataframe(
            fdf[NUMERIC_COLS].agg(["mean", "median", "std"]).T.round(2),
            use_container_width=True,
        )

# --- b) Top 10 Clubs -------------------------------------------------------
with tab_top10:
    st.subheader("Top 10 Clubs by Total Market Value")
    top10 = fdf.nlargest(10, "Total_value_m").sort_values("Total_value_m")
    fig = px.bar(
        top10,
        x="Total_value_m",
        y="Club",
        orientation="h",
        color="Total_value_m",
        color_continuous_scale=BLUE_SEQ,
        labels={"Total_value_m": "Total market value (€m)", "Club": ""},
        text="Total_value_m",
    )
    fig.update_traces(texttemplate="€%{text:.0f}m", textposition="outside")
    fig.update_layout(
        coloraxis_showscale=False, height=460, margin=dict(l=10, r=30), **PLOTLY_LAYOUT
    )
    st.plotly_chart(fig, use_container_width=True)

# --- c) League Analysis ----------------------------------------------------
with tab_league:
    st.subheader("League Analysis")
    league_summary = (
        fdf.groupby("League")
        .agg(
            clubs=("Club", "count"),
            avg_total_value_m=("Total_value_m", "mean"),
            avg_age=("Age", "mean"),
        )
        .sort_values("avg_total_value_m", ascending=False)
        .round(2)
    )
    st.dataframe(league_summary, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        by_count = league_summary.sort_values("clubs", ascending=False).reset_index()
        fig_count = px.bar(
            by_count, x="League", y="clubs",
            color_discrete_sequence=[BLUE],
            title="Clubs per league", labels={"clubs": "Clubs"},
        )
        fig_count.update_layout(height=420, **PLOTLY_LAYOUT)
        st.plotly_chart(fig_count, use_container_width=True)
    with col2:
        by_value = league_summary.reset_index()
        fig_val = px.bar(
            by_value, x="League", y="avg_total_value_m",
            color="avg_total_value_m", color_continuous_scale=BLUE_SEQ,
            title="Average value per league (€m)",
            labels={"avg_total_value_m": "Avg value (€m)"},
        )
        fig_val.update_layout(coloraxis_showscale=False, height=420, **PLOTLY_LAYOUT)
        st.plotly_chart(fig_val, use_container_width=True)

# --- d) Correlations -------------------------------------------------------
with tab_corr:
    st.subheader("Correlation of Numeric Variables")
    corr = fdf[NUMERIC_COLS].corr()
    fig_corr = px.imshow(
        corr, text_auto=".2f", color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1, aspect="auto",
    )
    fig_corr.update_layout(height=520, **PLOTLY_LAYOUT)
    st.plotly_chart(fig_corr, use_container_width=True)
    st.caption(
        "Total value, top-18 value and average player value move together closely; "
        "squad age is largely independent of value."
    )

# --- e) Insights -----------------------------------------------------------
with tab_insights:
    st.subheader("Key Insights")
    ls = (
        fdf.groupby("League")
        .agg(clubs=("Club", "count"),
             avg_value=("Total_value_m", "mean"),
             avg_age=("Age", "mean"))
        .sort_values("avg_value", ascending=False)
    )
    if not ls.empty:
        richest = ls.index[0]
        most_clubs = ls["clubs"].idxmax()
        oldest = ls["avg_age"].idxmax()
        youngest = ls["avg_age"].idxmin()
        age_corr = fdf["Age"].corr(fdf["Total_value_m"])
        top5_share = (
            fdf.nlargest(5, "Total_value_m")["Total_value_m"].sum()
            / fdf["Total_value_m"].sum()
        )
        vmin, vmax = fdf["Total_value_m"].min(), fdf["Total_value_m"].max()

        insights = [
            f"**League dominance** — *{most_clubs}* contributes the most clubs "
            f"({int(ls.loc[most_clubs, 'clubs'])}), and *{richest}* has the highest "
            f"average club value (€{ls.loc[richest, 'avg_value']:.0f}m).",
            f"**Concentration** — the top 5 clubs alone hold "
            f"{top5_share:.1%} of the total market value in the current selection.",
            f"**Age patterns** — *{oldest}* fields the oldest squads on average "
            f"(~{ls.loc[oldest, 'avg_age']:.1f} yrs) while *{youngest}* is youngest "
            f"(~{ls.loc[youngest, 'avg_age']:.1f} yrs).",
            f"**Age vs value** — correlation is {age_corr:+.2f}, a "
            f"{'weak' if abs(age_corr) < 0.3 else 'moderate'} relationship: squad age "
            f"is not a strong driver of club value.",
            f"**Spread** — club values range from €{vmin:.0f}m to €{vmax:.0f}m, a "
            f"{vmax / vmin:.1f}× gap between the richest and the least valuable of the elite group.",
        ]
        for line in insights:
            st.markdown(f"- {line}")
    else:
        st.info("Select at least one league to see insights.")
