-- IPL analysis queries (PostgreSQL). Load matches.csv and deliveries.csv using schema.sql.

-- 1. Season-by-season franchise wins and win rate.
SELECT season_label, team, COUNT(*) AS matches_played, SUM(is_winner) AS wins,
       ROUND(100.0 * SUM(is_winner) / NULLIF(COUNT(*), 0), 2) AS win_rate_pct
FROM team_match
GROUP BY season_label, team
ORDER BY season_label, wins DESC;

-- 2. Toss outcome: does the toss winner also win the match?
SELECT COUNT(*) AS matches_with_decision,
       SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) AS toss_and_match_wins,
       ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct
FROM matches
WHERE winner IS NOT NULL;

-- 3. Match wins grouped by toss decision.
SELECT toss_decision, COUNT(*) AS matches,
       SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) AS toss_winner_match_wins,
       ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS pct
FROM matches WHERE winner IS NOT NULL GROUP BY toss_decision ORDER BY matches DESC;

-- 4. Top batters (minimum 500 balls faced; wides do not count as balls faced).
SELECT batter, SUM(batsman_runs) AS runs,
       SUM(CASE WHEN COALESCE(extras_type, '') <> 'wides' THEN 1 ELSE 0 END) AS balls_faced,
       ROUND(100.0 * SUM(batsman_runs) /
         NULLIF(SUM(CASE WHEN COALESCE(extras_type, '') <> 'wides' THEN 1 ELSE 0 END), 0), 2) AS strike_rate,
       SUM(CASE WHEN batsman_runs = 4 THEN 1 ELSE 0 END) AS fours,
       SUM(CASE WHEN batsman_runs = 6 THEN 1 ELSE 0 END) AS sixes
FROM deliveries GROUP BY batter
HAVING SUM(CASE WHEN COALESCE(extras_type, '') <> 'wides' THEN 1 ELSE 0 END) >= 500
ORDER BY runs DESC LIMIT 20;

-- 5. Bowling leaders (bowler credited wickets only; minimum 300 legal balls).
SELECT bowler, SUM(CASE WHEN is_wicket = 1 AND COALESCE(dismissal_kind, '') NOT IN
         ('run out','retired hurt','obstructing the field','retired out') THEN 1 ELSE 0 END) AS wickets,
       SUM(total_runs - CASE WHEN extras_type IN ('byes','legbyes') THEN extra_runs ELSE 0 END) AS runs_conceded,
       SUM(CASE WHEN COALESCE(extras_type, '') NOT IN ('wides','noballs') THEN 1 ELSE 0 END) AS legal_balls,
       ROUND(6.0 * SUM(total_runs - CASE WHEN extras_type IN ('byes','legbyes') THEN extra_runs ELSE 0 END) /
         NULLIF(SUM(CASE WHEN COALESCE(extras_type, '') NOT IN ('wides','noballs') THEN 1 ELSE 0 END), 0), 2) AS economy
FROM deliveries GROUP BY bowler
HAVING SUM(CASE WHEN COALESCE(extras_type, '') NOT IN ('wides','noballs') THEN 1 ELSE 0 END) >= 300
ORDER BY wickets DESC, economy ASC LIMIT 20;

-- 6. Average first-innings score by season and venue.
WITH first_innings AS (
  SELECT d.match_id, d.batting_team, SUM(d.total_runs) AS runs
  FROM deliveries d WHERE d.inning = 1 GROUP BY d.match_id, d.batting_team
)
SELECT m.season_label, m.venue, ROUND(AVG(f.runs), 1) AS avg_first_innings_score,
       COUNT(*) AS matches
FROM first_innings f JOIN matches m USING (match_id)
GROUP BY m.season_label, m.venue HAVING COUNT(*) >= 3
ORDER BY m.season_label, avg_first_innings_score DESC;

-- 7. Run rate by phase (overs 1-6, 7-15, 16-20).
SELECT batting_team,
       CASE WHEN over_number <= 6 THEN 'Powerplay' WHEN over_number <= 15 THEN 'Middle' ELSE 'Death' END AS phase,
       SUM(total_runs) AS runs,
       SUM(CASE WHEN COALESCE(extras_type, '') NOT IN ('wides','noballs') THEN 1 ELSE 0 END) AS legal_balls,
       ROUND(6.0 * SUM(total_runs) /
         NULLIF(SUM(CASE WHEN COALESCE(extras_type, '') NOT IN ('wides','noballs') THEN 1 ELSE 0 END), 0), 2) AS run_rate
FROM deliveries GROUP BY batting_team, phase ORDER BY batting_team, phase;

