from pathlib import Path

import dash
import pandas as pd
import plotly.express as px
from dash import Input, Output, dcc, html

from nba_custom import ScoringComposition
from scoring_chart import build_scoring_data

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "nba_games_2025.csv"

app = dash.Dash(__name__)

df = pd.read_csv(DATA_PATH)
df["game_date"] = pd.to_datetime(df["game_date"])
df = df.sort_values("game_date")
teams = sorted(df["team_name"].dropna().unique())

app.layout = html.Div(
    [
        html.H1("NBA 2025 Team Dashboard", className="dashboard-title"),

        html.Div(
            [
                dcc.Dropdown(
                    id="dropdown_id",
                    options=[{"label": team, "value": team} for team in teams],
                    value=list(teams),
                    multi=True,
                    placeholder="Select Teams",
                ),
                dcc.Dropdown(
                    id="dropdown_id2",
                    options=[{"label": "All", "value": "All"}]
                    + [{"label": team, "value": team} for team in teams],
                    value="All",
                    multi=False,
                    placeholder="Select Team",
                ),
            ],
            className="demo-controls",
        ),

        html.Div(
            [
                html.Div(
                    dcc.Graph(id="input-comp"),
                    className="demo-chart-card",
                    style={"width": "50%"},
                ),
                html.Div(
                    dcc.Graph(id="input-comp2"),
                    className="demo-chart-card",
                    style={"width": "50%"},
                ),
            ],
            style={"display": "flex", "gap": "13px"},
        ),

        html.Div(
            [
                ScoringComposition(
                    id="scoring-composition",
                    data=[],
                    selectedTeam="ALL",
                    clickedTeam=None,
                )
            ],
            className="demo-chart-card",
        ),
    ],
    className="demo-page",
)


@app.callback(
    Output("input-comp", "figure"),
    Input("dropdown_id", "value"),
)
def update_scatter(selected_teams):
    if not selected_teams:
        filtered_df = df.iloc[0:0]
    else:
        filtered_df = df[df["team_name"].isin(selected_teams)]

    fig = px.scatter(
        filtered_df,
        x="fg_pct",
        y="tov",
        color="wl",
        color_discrete_sequence=px.colors.qualitative.T10,
        opacity=0.7,
        labels={
            "fg_pct": "FG%",
            "tov": "Turnovers",
            "wl": "Win/Loss",
        },
        title="Turnovers vs. Field Goal Percentage",
    )
    return fig


@app.callback(
    Output("input-comp2", "figure"),
    Input("dropdown_id2", "value"),
)
def update_scoring_margin(selected_team):
    if selected_team == "All":
        filtered_df = df.copy()
    else:
        filtered_df = df[df["team_name"] == selected_team].copy()

    filtered_df = filtered_df.dropna(
        subset=["game_date", "team_name", "plus_minus"]
    )
    filtered_df = filtered_df.sort_values("game_date")

    filtered_df["avg_plus_minus"] = (
        filtered_df.groupby("team_name")["plus_minus"]
        .transform(lambda x: x.rolling(window=10, min_periods=1).mean())
    )

    fig = px.line(
        filtered_df,
        x="game_date",
        y="avg_plus_minus",
        color="team_name",
        color_discrete_sequence=px.colors.qualitative.T10,
        labels={
            "game_date": "Game Date",
            "avg_plus_minus": "Average Plus/Minus (Previous 10 Games)",
            "team_name": "Team",
        },
        title=(
            f"{selected_team if selected_team != 'All' else 'All Teams'} "
            "Average Scoring Margin"
        ),
    )
    fig.update_layout(
        xaxis_title="Game Date",
        yaxis_title="Average Plus/Minus (Previous 10 Games)",
    )
    return fig


@app.callback(
    Output("scoring-composition", "data"),
    Output("scoring-composition", "selectedTeam"),
    Input("dropdown_id", "value"),
    Input("dropdown_id2", "value"),
)
def update_scoring_composition(selected_teams, selected_team):
    if not selected_teams:
        return [], "ALL"

    filtered_df = df[df["team_name"].isin(selected_teams)]
    if filtered_df.empty:
        return [], "ALL"

    scoring_data = build_scoring_data(filtered_df)
    custom_selected_team = "ALL" if selected_team == "All" else selected_team
    available_teams = {row["team"] for row in scoring_data}
    if custom_selected_team not in available_teams:
        custom_selected_team = "ALL"

    return scoring_data, custom_selected_team


@app.callback(
    Output("dropdown_id2", "value"),
    Input("scoring-composition", "clickedTeam"),
)
def update_team_from_scoring(clicked_team):
    if not clicked_team or clicked_team == "ALL":
        return "All"
    return clicked_team


if __name__ == "__main__":
    app.run(debug=True)
