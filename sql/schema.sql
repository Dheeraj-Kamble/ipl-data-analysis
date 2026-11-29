-- PostgreSQL schema for loading the two source CSVs and the Python outputs.
CREATE TABLE IF NOT EXISTS matches (
    match_id BIGINT PRIMARY KEY, season TEXT, city TEXT, match_date DATE,
    match_type TEXT, player_of_match TEXT, venue TEXT, team1 TEXT, team2 TEXT,
    toss_winner TEXT, toss_decision TEXT, winner TEXT, result TEXT,
    result_margin NUMERIC, target_runs NUMERIC, target_overs NUMERIC,
    super_over TEXT, method TEXT, umpire1 TEXT, umpire2 TEXT, season_label TEXT
);

CREATE TABLE IF NOT EXISTS deliveries (
    match_id BIGINT NOT NULL REFERENCES matches(match_id), inning SMALLINT,
    batting_team TEXT, bowling_team TEXT, over_index SMALLINT, ball SMALLINT,
    batter TEXT, bowler TEXT, non_striker TEXT, batsman_runs SMALLINT,
    extra_runs SMALLINT, total_runs SMALLINT, extras_type TEXT,
    is_wicket SMALLINT, player_dismissed TEXT, dismissal_kind TEXT, fielder TEXT,
    over_number SMALLINT, is_legal_ball BOOLEAN, bowler_runs_conceded SMALLINT,
    bowler_wicket BOOLEAN
);
CREATE INDEX IF NOT EXISTS idx_deliveries_match ON deliveries(match_id);
CREATE INDEX IF NOT EXISTS idx_deliveries_batter ON deliveries(batter);
CREATE INDEX IF NOT EXISTS idx_deliveries_bowler ON deliveries(bowler);
CREATE INDEX IF NOT EXISTS idx_deliveries_team_innings ON deliveries(batting_team, inning);

CREATE OR REPLACE VIEW team_match AS
SELECT match_id, season_label, match_date, city, venue, team1 AS team,
       toss_winner, toss_decision, winner, result,
       CASE WHEN team1 = winner THEN 1 ELSE 0 END AS is_winner
FROM matches
UNION ALL
SELECT match_id, season_label, match_date, city, venue, team2 AS team,
       toss_winner, toss_decision, winner, result,
       CASE WHEN team2 = winner THEN 1 ELSE 0 END AS is_winner
FROM matches;

