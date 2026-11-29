# IPL Data Analytics Project

An end-to-end IPL analysis project built from the supplied match and ball-by-ball CSV datasets. It demonstrates **SQL, Python, and data visualization** using Python (pandas, matplotlib), PostgreSQL query examples, and a Power BI report plan.

## Dataset

- `data/raw/matches.csv`: 1,095 match records (match metadata, outcomes, tosses, venues and awards).
- `data/raw/deliveries.csv`: 260,920 delivery records (innings, teams, players, runs, extras and dismissals).
- Source archive: `archive (1).zip`, supplied by the user. The CSV files are unpacked here for reproducibility.

## Quick start

```powershell
python -m pip install -r requirements.txt
python src/build_dataset.py
python src/make_visuals.py
```

The GitHub repository stores source and processed CSVs in `data_bundle.zip` to keep the upload compact. Extract the ZIP into the project root before running the scripts; the archive contains `raw/` and `processed/` folders, so place them under `data/` (or move both extracted folders into a new `data/` directory). The data build writes clean fact and summary CSVs to `data/processed/`. The visualization script writes three PNG charts to `powerbi/visuals/`. Import the generated tables into Power BI Desktop and follow `powerbi/README.md` for the model, measures and report design. SQL examples are in `sql/analysis.sql`; `sql/schema.sql` is written for PostgreSQL.

## Project questions

1. Which franchises have the strongest win rates, and how does performance change by season?
2. Does winning the toss translate into winning the match? Does the toss decision matter?
3. Which venues and cities produce the highest scoring games?
4. Which batters score the most runs, and which have the strongest scoring rates?
5. Which bowlers take the most wickets, and which are most economical?
6. How do innings scoring patterns change across overs and seasons?

## Data model

`matches_clean.csv` is one row per match. `deliveries_clean.csv` is one row per delivery. `team_match.csv` has two rows per match, one for each side. The Python outputs also include ready-to-use summaries for common visuals. Keep the raw tables as source-of-truth; summary CSVs are derived convenience tables.

## Metric definitions

- Team win rate = wins / matches played. No-result matches are included in matches played but not counted as wins.
- Batter strike rate = batter runs / balls faced × 100. Wides do not count as balls faced; no-balls do.
- Bowler economy = runs charged to bowler / legal balls bowled × 6. Byes and leg-byes are excluded from bowler-conceded runs; wides and no-balls are charged to the bowler.
- Bowler wickets exclude run-outs, retired hurt, obstructing the field and similar dismissals not credited to the bowler.
- Innings run rate = total runs / legal balls × 6.

The source uses zero-based `over` values (0–19). The pipeline retains this convention in the delivery-level table and also provides `over_number` (1–20) for reporting.

## Layout

```text
data/raw/             Supplied source CSVs
data/processed/       Clean facts and Power BI summary tables
src/build_dataset.py  Reproducible Python cleaning and modeling
src/make_visuals.py   Reproducible charts from processed tables
sql/schema.sql        PostgreSQL tables and indexes
sql/analysis.sql      Example analytical queries
powerbi/README.md     Import, relationships, measures and report design
powerbi/visuals/      Generated chart previews
INSIGHTS.md           Initial findings and interpretation notes
```

Dataset attribution: [IPL Complete Dataset (2008–2024)](https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020), by Patrick Bhardwaj, sourced from Cricsheet. The Kaggle page lists the Open Data Commons Database License (ODbL); see the source page for the license terms.

