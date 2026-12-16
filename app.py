import base64
import io

import dash
import pandas as pd
import plotly.express as px
from dash import Input, Output, State, ctx, dcc, html

from nba_custom import ScoringComposition
from scoring_chart import build_scoring_data
from home_away_chart import build_home_away_data, make_home_away_figure

REQUIRED_COLUMNS = ["team_name", "game_date", "matchup", "wl", "fg_pct", "tov",
                    "plus_minus", "fgm", "fg3m", "ftm", "pts"]

app = dash.Dash(__name__)
server = app.server

app.layout = html.Div(
    [
        html.H1("NBA 2025 Team Dashboard", className="dashboard-title"),

        dcc.Upload(
            id="upload-data",
            children=html.Div(["Drag and drop or ", html.A("select a CSV file")]),
            style={"border": "1px dashed grey", "borderRadius": "8px",
                   "padding": "14px", "textAlign": "center"},
        ),
        html.Div(id="upload-message"),
        dcc.Store(id="games-store"),

        html.Div(
            [
                dcc.Dropdown(id="dropdown_id", multi=True, placeholder="Select Teams"),
                dcc.Dropdown(id="dropdown_id2", value="All", placeholder="Select Team"),
            ],
            className="demo-controls",
        ),

        html.Div(
            [
                html.Div(dcc.Graph(id="input-comp"), className="demo-chart-card",
                         style={"width": "50%"}),
                html.Div(dcc.Graph(id="input-comp2"), className="demo-chart-card",
                         style={"width": "50%"}),
            ],
            style={"display": "flex", "gap": "13px"},
        ),

        html.Div(dcc.Graph(id="home-away"), className="demo-chart-card"),

        html.Div(
            ScoringComposition(id="scoring-composition", data=[], selectedTeam="ALL"),
            className="demo-chart-card",
        ),
    ],
    className="demo-page",
)


@app.callback(
    Output("games-store", "data"),
    Output("upload-message", "children"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True,
)
def load_data(contents, filename):
    file_text = base64.b64decode(contents.split(",")[1]).decode("utf-8")
    df = pd.read_csv(io.StringIO(file_text))

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return None, f"{filename} is missing columns: {', '.join(missing)}"

    return df.to_dict("records"), f"Loaded {filename} ({len(df)} rows)"


@app.callback(
    Output("dropdown_id", "options"),
    Output("dropdown_id", "value"),
    Output("dropdown_id2", "options"),
    Input("games-store", "data"),
)
def update_dropdowns(records):
    if not records:
        return [], [], ["All"]
    teams = sorted(pd.DataFrame(records)["team_name"].unique())
    return teams, teams, ["All"] + teams


@app.callback(
    Output("input-comp", "figure"),
    Input("games-store", "data"),
    Input("dropdown_id", "value"),
)
def update_scatter(records, selected_teams):
    if not records or not selected_teams:
        return {}
    df = pd.DataFrame(records)
    df = df[df["team_name"].isin(selected_teams)]

    return px.scatter(
        df, x="fg_pct", y="tov", color="wl",
        color_discrete_sequence=px.colors.qualitative.T10, opacity=0.7,
        labels={"fg_pct": "FG%", "tov": "Turnovers", "wl": "Win/Loss"},
        title="Turnovers vs. Field Goal Percentage",
    )


@app.callback(
    Output("input-comp2", "figure"),
    Input("games-store", "data"),
    Input("dropdown_id2", "value"),
)
def update_scoring_margin(records, selected_team):
    if not records:
        return {}
    df = pd.DataFrame(records)
    df["game_date"] = pd.to_datetime(df["game_date"])
    df = df.sort_values("game_date")

    if selected_team != "All":
        df = df[df["team_name"] == selected_team].copy()

    df["avg_plus_minus"] = (
        df.groupby("team_name")["plus_minus"]
        .transform(lambda x: x.rolling(window=10, min_periods=1).mean())
    )

    team_label = "All Teams" if selected_team == "All" else selected_team
    return px.line(
        df, x="game_date", y="avg_plus_minus", color="team_name",
        color_discrete_sequence=px.colors.qualitative.T10,
        labels={"game_date": "Game Date",
                "avg_plus_minus": "Average Plus/Minus (Previous 10 Games)",
                "team_name": "Team"},
        title=f"{team_label} Average Scoring Margin",
    )


@app.callback(
    Output("home-away", "figure"),
    Input("games-store", "data"),
    Input("dropdown_id", "value"),
    Input("dropdown_id2", "value"),
)
def update_home_away(records, selected_teams, selected_team):
    if not records or not selected_teams:
        return {}
    df = pd.DataFrame(records)
    df = df[df["team_name"].isin(selected_teams)]
    return make_home_away_figure(build_home_away_data(df), selected_team)


@app.callback(
    Output("scoring-composition", "data"),
    Output("scoring-composition", "selectedTeam"),
    Input("games-store", "data"),
    Input("dropdown_id", "value"),
    Input("dropdown_id2", "value"),
)
def update_scoring_composition(records, selected_teams, selected_team):
    if not records or not selected_teams:
        return [], "ALL"
    df = pd.DataFrame(records)
    df = df[df["team_name"].isin(selected_teams)]

    scoring_data = build_scoring_data(df)
    teams_shown = [row["team"] for row in scoring_data]
    if selected_team not in teams_shown:
        selected_team = "ALL"
    return scoring_data, selected_team


@app.callback(
    Output("dropdown_id2", "value"),
    Input("scoring-composition", "clickedTeam"),
    Input("home-away", "clickData"),
    State("dropdown_id2", "value"),
    prevent_initial_call=True,
)
def update_team_from_clicks(scoring_click, home_away_click, current_team):
    if ctx.triggered_id == "home-away":
        clicked = home_away_click["points"][0]["y"]
    else:
        clicked = scoring_click

    if not clicked or clicked == "ALL" or clicked == current_team:
        return "All"
    return clicked


if __name__ == "__main__":
    app.run(debug=True)