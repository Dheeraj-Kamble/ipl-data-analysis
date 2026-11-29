from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "powerbi" / "visuals"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"figure.figsize": (10, 5.5), "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "font.size": 10})

team = pd.read_csv(DATA / "team_season_summary.csv")
wins = team.groupby("team", as_index=False)["wins"].sum().nlargest(10, "wins").sort_values("wins")
fig, ax = plt.subplots()
ax.barh(wins["team"], wins["wins"], color="#5B8FF9")
ax.set(title="IPL franchises with the most wins", xlabel="Match wins", ylabel="")
fig.tight_layout(); fig.savefig(OUT / "team_wins.png", dpi=160); plt.close(fig)

bat = pd.read_csv(DATA / "batter_summary.csv").query("balls_faced >= 500")
fig, ax = plt.subplots()
ax.scatter(bat["runs"], bat["strike_rate"], s=20 + bat["sixes"] * 3, alpha=.7, color="#F6BD16", edgecolor="white", linewidth=.4)
for _, row in bat.nlargest(8, "runs").iterrows():
    ax.annotate(row["player"], (row["runs"], row["strike_rate"]), xytext=(4, 4), textcoords="offset points", fontsize=8)
ax.set(title="Batting output and scoring rate (500+ balls faced)", xlabel="Runs", ylabel="Strike rate")
ax.grid(alpha=.2)
fig.tight_layout(); fig.savefig(OUT / "batting_runs_strike_rate.png", dpi=160); plt.close(fig)

over = pd.read_csv(DATA / "over_summary.csv")
over = over.groupby(["over_number", "inning"], as_index=False).agg(runs=("runs", "mean"))
fig, ax = plt.subplots()
for inning in sorted(over["inning"].unique()):
    d = over[over["inning"] == inning]
    ax.plot(d["over_number"], d["runs"], marker="o", markersize=3, label=f"Innings {inning}")
ax.set(title="Average runs by over", xlabel="Over number", ylabel="Average runs per match-over", xticks=range(1, 21))
ax.legend(frameon=False); ax.grid(alpha=.2)
fig.tight_layout(); fig.savefig(OUT / "runs_by_over.png", dpi=160); plt.close(fig)
print("Saved three analysis charts to", OUT)

