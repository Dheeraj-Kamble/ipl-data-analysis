# Project findings

The supplied files contain 1,095 unique matches and 260,920 delivery rows. The Python build produces 2,190 team-match records (two sides per match), 2,217 innings summaries, and 42,210 match/innings/over summaries. `data_quality_checks.csv` is the compact reconciliation output.

## Exploratory findings from the full dataset

- Mumbai Indians lead the match-win count with 144 wins, followed by Chennai Super Kings (138) and Kolkata Knight Riders (131). Win totals span the full time range, so use season filters or win rate for fair comparisons across franchises with different numbers of seasons played.
- Batting leaders by total runs are identified in `batter_summary.csv`; the report should use a minimum-ball filter when comparing strike rates to limit small-sample distortions.
- Bowling tables distinguish credited wickets and exclude byes/leg-byes from bowler-conceded runs. Compare economy among bowlers with a meaningful legal-ball minimum.

## Generated charts

Run `python src/make_visuals.py` after building tables to refresh three PNGs in `powerbi/visuals/`: total wins by franchise, batter runs versus strike rate, and average runs by over. These are static analysis previews; the interactive report can be built in Power BI using the same processed tables.

