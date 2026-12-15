"""Independent scoring-composition calculations for a team-game DataFrame.

Give build_scoring_data(df) any compatible NBA-style dataframe. This module
never reads a file, owns a Dash callback, or touches another teammate's chart.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_FIELDS = ("team_name", "fgm", "fg3m", "ftm", "pts")


def build_scoring_data(df: pd.DataFrame) -> list[dict]:
    """Return percentage shares per team for the custom React component.

    Returns [{team, two_pt, three_pt, ft, points, games}, ...], sorted by
    the percentage of points scored from 3-point field goals.

    Each percentage is computed from the SUM OF POINTS across games,
    *not* the average of a team's individual game percentages.
    """
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Scoring composition expects a pandas DataFrame.")
    data = df.copy()
    data.columns = [str(c).strip().lower().replace(" ", "_") for c in data.columns]
    missing = [c for c in REQUIRED_FIELDS if c not in data.columns]
    if missing:
        raise ValueError("CSV missing scoring columns: " + ", ".join(missing))
    if data.empty:
        raise ValueError("The CSV contains no rows.")

    data["team_name"] = data["team_name"].astype("string").str.strip()
    if data["team_name"].isna().any() or data["team_name"].eq("").any():
        raise ValueError("Every scoring row needs a team name.")
    for c in ("fgm", "fg3m", "ftm", "pts"):
        data[c] = pd.to_numeric(data[c], errors="coerce")
        if data[c].isna().any() or not data[c].map(lambda n: bool(pd.notna(n) and float('-inf') < n < float('inf'))).all():
            raise ValueError(f"{c} contains invalid or missing values.")
        if (data[c] < 0).any():
            raise ValueError(f"{c} cannot contain negative values.")
    if (data["fgm"] < data["fg3m"]).any():
        raise ValueError("3-point makes cannot exceed total field-goal makes.")

    two = 2 * (data["fgm"] - data["fg3m"])
    three = 3 * data["fg3m"]
    if not ((two + three + data["ftm"] - data["pts"]).abs() <= 0.01).all():
        raise ValueError("Inconsistent points: 2PT + 3PT + FT does not equal Pts.")

    data["two_pt_points"] = two
    data["three_pt_points"] = three
    totals = (data.groupby("team_name", as_index=False)
              .agg(two_pt_points=("two_pt_points", "sum"),
                   three_pt_points=("three_pt_points", "sum"),
                   ft_points=("ftm", "sum"),
                   points=("pts", "sum"),
                   games=("pts", "size")))
    if (totals["points"] <= 0).any():
        raise ValueError("Cannot calculate shares for a team with zero total points.")

    totals["two_pt"] = (100 * totals["two_pt_points"] / totals["points"]).round(3)
    totals["three_pt"] = (100 * totals["three_pt_points"] / totals["points"]).round(3)
    totals["ft"] = (100 * totals["ft_points"] / totals["points"]).round(3)
    totals.rename(columns={"team_name": "team"}, inplace=True)
    totals = totals.sort_values(["three_pt", "team"], ascending=[False, True])
    return totals[["team", "two_pt", "three_pt", "ft", "points", "games"]].to_dict("records")
