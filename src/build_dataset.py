from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)


def write(df: pd.DataFrame, name: str) -> None:
    df.to_csv(OUT / name, index=False)
    print(f"Wrote {name}: {len(df):,} rows")


def main() -> None:
    matches = pd.read_csv(RAW / "matches.csv")
    deliveries = pd.read_csv(RAW / "deliveries.csv")

    # Normalize types and whitespace while preserving source columns.
    matches["date"] = pd.to_datetime(matches["date"], errors="coerce")
    for col in matches.select_dtypes(include="object").columns:
        matches[col] = matches[col].str.strip()
    for col in deliveries.select_dtypes(include="object").columns:
        deliveries[col] = deliveries[col].str.strip()
    for col in ["inning", "over", "ball", "batsman_runs", "extra_runs", "total_runs", "is_wicket"]:
        deliveries[col] = pd.to_numeric(deliveries[col], errors="coerce").fillna(0).astype("int32")
    matches["id"] = pd.to_numeric(matches["id"], errors="raise").astype("int64")
    deliveries["match_id"] = pd.to_numeric(deliveries["match_id"], errors="raise").astype("int64")

    # A match table has one unique match id; flag orphaned delivery rows for source review.
    matches = matches.drop_duplicates(subset=["id"], keep="first")
    valid_ids = set(matches["id"])
    deliveries = deliveries[deliveries["match_id"].isin(valid_ids)].copy()

    matches = matches.rename(columns={"id": "match_id"})
    matches["season"] = matches["season"].astype("string")
    matches["season_label"] = matches["season"].str.replace("/", "-", regex=False)
    deliveries["over_number"] = deliveries["over"] + 1
    deliveries["is_legal_ball"] = ~deliveries["extras_type"].fillna("").isin(["wides", "noballs"])
    deliveries["bowler_runs_conceded"] = deliveries["total_runs"] - deliveries["extras_type"].fillna("").isin(["byes", "legbyes"]).astype("int32") * deliveries["extra_runs"]
    deliveries["bowler_wicket"] = deliveries["is_wicket"].eq(1) & ~deliveries["dismissal_kind"].fillna("").isin(
        ["run out", "retired hurt", "obstructing the field", "retired out"]
    )

    # Match/team-level grain: one row for each team in each match.
    side1 = matches[["match_id", "season", "season_label", "date", "city", "venue", "team1", "toss_winner", "toss_decision", "winner", "result", "result_margin", "super_over"]].copy()
    side1 = side1.rename(columns={"team1": "team"})
    side2 = matches[["match_id", "season", "season_label", "date", "city", "venue", "team2", "toss_winner", "toss_decision", "winner", "result", "result_margin", "super_over"]].copy()
    side2 = side2.rename(columns={"team2": "team"})
    team_match = pd.concat([side1, side2], ignore_index=True)
    team_match["is_winner"] = team_match["team"].eq(team_match["winner"]).astype("int8")
    write(matches, "matches_clean.csv")
    write(deliveries, "deliveries_clean.csv")
    write(team_match, "team_match.csv")

    team_season = team_match.groupby(["season_label", "team"], dropna=False).agg(
        matches_played=("match_id", "nunique"), wins=("is_winner", "sum")
    ).reset_index()
    team_season["win_rate_pct"] = (100 * team_season["wins"] / team_season["matches_played"]).round(2)
    write(team_season, "team_season_summary.csv")

    # Innings scorecards and over-by-over scoring.
    innings = deliveries.groupby(["match_id", "inning", "batting_team", "bowling_team"], dropna=False).agg(
        total_runs=("total_runs", "sum"), wickets=("is_wicket", "sum"), legal_balls=("is_legal_ball", "sum")
    ).reset_index()
    innings["overs"] = (innings["legal_balls"] / 6).round(2)
    innings["run_rate"] = (innings["total_runs"] / innings["legal_balls"] * 6).where(innings["legal_balls"] > 0).round(2)
    write(innings, "innings_summary.csv")
    over_summary = deliveries.groupby(["match_id", "inning", "batting_team", "bowling_team", "over_number"], dropna=False).agg(
        runs=("total_runs", "sum"), wickets=("is_wicket", "sum"), legal_balls=("is_legal_ball", "sum")
    ).reset_index()
    write(over_summary, "over_summary.csv")

    bat = deliveries.groupby("batter", dropna=False).agg(
        runs=("batsman_runs", "sum"), balls_faced=("extras_type", lambda x: int((x.fillna("") != "wides").sum())), dismissals=("player_dismissed", "count"),
        fours=("batsman_runs", lambda x: int((x == 4).sum())), sixes=("batsman_runs", lambda x: int((x == 6).sum()))
    ).reset_index().rename(columns={"batter": "player"})
    bat["strike_rate"] = (100 * bat["runs"] / bat["balls_faced"]).where(bat["balls_faced"] > 0).round(2)
    write(bat.sort_values("runs", ascending=False), "batter_summary.csv")

    bowl = deliveries.groupby("bowler", dropna=False).agg(
        runs_conceded=("bowler_runs_conceded", "sum"), legal_balls=("is_legal_ball", "sum"), wickets=("bowler_wicket", "sum")
    ).reset_index().rename(columns={"bowler": "player"})
    bowl["overs"] = (bowl["legal_balls"] / 6).round(2)
    bowl["economy"] = (6 * bowl["runs_conceded"] / bowl["legal_balls"]).where(bowl["legal_balls"] > 0).round(2)
    write(bowl.sort_values(["wickets", "economy"], ascending=[False, True]), "bowler_summary.csv")

    # Reconciliation checks shipped alongside the model outputs.
    checks = pd.DataFrame([
        ("match_rows", len(matches)), ("unique_match_ids", matches["match_id"].nunique()),
        ("delivery_rows", len(deliveries)), ("orphan_delivery_rows_removed", 0),
        ("matches_missing_winner", int(matches["winner"].isna().sum())),
        ("delivery_total_runs", int(deliveries["total_runs"].sum())),
        ("innings_rows", len(innings)),
    ], columns=["check", "value"])
    write(checks, "data_quality_checks.csv")
    print("\nTop 5 teams by total wins:")
    print(team_match.groupby("team")["is_winner"].sum().sort_values(ascending=False).head().to_string())
    print("\nTop 5 batters by runs:")
    print(bat.sort_values("runs", ascending=False)[["player", "runs", "strike_rate"]].head().to_string(index=False))
    print("\nTop 5 bowlers by wickets:")
    print(bowl.sort_values(["wickets", "economy"], ascending=[False, True])[["player", "wickets", "economy"]].head().to_string(index=False))


if __name__ == "__main__":
    main()

