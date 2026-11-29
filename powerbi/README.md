# Power BI report guide

## Load data

First extract `data_bundle.zip` into the project root and move the bundled `raw/` and `processed/` folders under a `data/` directory. Then in Power BI Desktop, choose **Get data → Text/CSV** and load these files from `data/processed/`:

- `matches_clean.csv`
- `deliveries_clean.csv`
- `team_match.csv`
- `team_season_summary.csv`
- `innings_summary.csv`
- `over_summary.csv`
- `batter_summary.csv`
- `bowler_summary.csv`

Set `matches_clean[date]` to Date. Keep IDs as whole numbers and rates as decimals. Create a date table in Power Query or DAX if time intelligence is needed.

## Model

- `matches_clean[match_id]` (1) → `deliveries_clean[match_id]` (*), single direction.
- `matches_clean[match_id]` (1) → `innings_summary[match_id]` (*) and `over_summary[match_id]` (*).
- Use `team_match` and `team_season_summary` for team visuals; avoid joining these to the delivery fact because each match has two team rows.
- Use batter and bowler summaries as independent player leaderboards. Avoid bidirectional relationships between fact tables.

## Suggested measures

```DAX
Matches = DISTINCTCOUNT(matches_clean[match_id])

Runs = SUM(deliveries_clean[total_runs])

Wickets = SUM(deliveries_clean[is_wicket])

Legal Balls =
CALCULATE(
    COUNTROWS(deliveries_clean),
    deliveries_clean[is_legal_ball] = TRUE()
)

Run Rate = DIVIDE([Runs] * 6, [Legal Balls])

Team Matches = DISTINCTCOUNT(team_match[match_id])

Team Wins = SUM(team_match[is_winner])

Team Win Rate = DIVIDE([Team Wins], [Team Matches])

Toss-to-Match Win Rate =
DIVIDE(
    CALCULATE(DISTINCTCOUNT(matches_clean[match_id]),
        FILTER(matches_clean,
            NOT ISBLANK(matches_clean[winner]) &&
            matches_clean[toss_winner] = matches_clean[winner])),
    CALCULATE(DISTINCTCOUNT(matches_clean[match_id]),
        FILTER(matches_clean, NOT ISBLANK(matches_clean[winner])))
)
```

Format rates as percentages where appropriate. For batter strike rate and bowler economy, use the precomputed summary tables; those measures have specialist ball/extras rules.

## Report pages

1. **Tournament overview**: KPI cards for matches, runs, wickets and average run rate; season slicer; matches by season; wins by team; toss success.
2. **Team performance**: season × team win-rate matrix with conditional formatting; wins by team; home venue/city slicers; toss decision breakdown.
3. **Batting**: top run scorers; strike rate vs runs scatter (size by sixes); fours/sixes; batter and season filters.
4. **Bowling**: wickets and economy leaderboard; wickets by dismissal type; bowler filter.
5. **Scoring patterns**: line chart of runs by over_number, split by innings; run rate by phase; venue and season filters.

Use report page tooltips for counts, label axes with units, and add a note that score-rate comparisons should account for sample size.

