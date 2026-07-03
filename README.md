# ⚽ Football Clubs Market Value Analysis

Exploratory data analysis and an interactive dashboard for the **100 most valuable
football clubs**, covering market value, squad size, average age, and value
concentration across Europe's leagues.

## Dataset

[`data/most_valuable_teams.csv`](data/most_valuable_teams.csv) — 100 clubs × 8 columns.

| Column | Description |
| --- | --- |
| `Club` | Club name |
| `Competition` | League the club plays in (renamed to `League` in code) |
| `Age` | Average squad age (years) |
| `Squad_size` | Number of players in the squad |
| `Market_value` | **Total** club market value (e.g. `€1.05bn`, `€45.75m`) |
| `Market_value_of_players` | **Average** market value per player |
| `MV_Top_18_players` | Combined value of the club's 18 most valuable players |
| `Share_of_MV` | Share of total value held by the top 18 players (e.g. `93.9 %`) |

Money and percent fields are stored as strings; both scripts parse them into clean
numeric columns (all monetary values normalized to **€ millions**).

## Project structure

```
football-clubs-analysis/
├── data/
│   └── most_valuable_teams.csv     # source dataset
├── notebooks/
│   └── analysis.py                 # full EDA script (prints stats + saves charts)
├── output/
│   └── charts/                     # generated Plotly HTML charts
├── dashboard.py                    # interactive Streamlit dashboard
├── requirements.txt
└── README.md
```

## Setup

Requires Python 3.10+.

```bash
pip install -r requirements.txt
```

## Usage

### 1. Run the EDA script

Prints the data overview, descriptive statistics, league analysis, and key
insights to the console, and writes seven interactive charts to
`output/charts/`:

```bash
python notebooks/analysis.py
```

### 2. Launch the dashboard

Opens an interactive dark-themed dashboard in your browser with sidebar metrics,
a per-league filter, and five tabs (Data Overview, Top 10 Clubs, League Analysis,
Correlations, Insights):

```bash
streamlit run dashboard.py
```

## Generated charts

| File | Chart |
| --- | --- |
| `01_top10_clubs.html` | Top 10 clubs by total market value |
| `02_correlation_heatmap.html` | Correlation heatmap of numeric variables |
| `03_clubs_per_league.html` | Number of clubs per league |
| `04_avg_value_per_league.html` | Average club value per league |
| `05_avg_age_per_league.html` | Average squad age per league |
| `06_age_vs_value_scatter.html` | Average age vs total value (by league) |
| `07_value_by_league_box.html` | Value distribution per league (box plot) |

## Key insights

1. **🏴 Premier League dominance** — 20 clubs (20% of the top 100), the highest
   average club value (~€449m), and 5 of the top 10 most valuable clubs.
2. **👥 Squad size strategy** — a strong negative correlation (−0.60) between squad
   size and value concentration in the top 18 players: bigger squads spread value,
   smaller squads concentrate it in their stars.
3. **📅 Age is not a value driver** — average squad age barely correlates (+0.10)
   with total value; brand and commercial power matter far more.
4. **💰 Value concentration** — the top 5 clubs alone hold 16.2% of the total
   market value across all 100 clubs.
5. **📊 Massive value gap** — club values range from €94m to €1,050m, an 11.2×
   gap between the richest and poorest of the elite 100.

## Tech stack

pandas · numpy · Plotly · Streamlit

## Live Dashboard
View the interactive dashboard: **[Football Clubs Analysis](https://football-clubs-analysis-estxwntovcmwdmvocetqxa.streamlit.app/)**
