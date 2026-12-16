import plotly.graph_objects as go

def build_home_away_data(df):
    df = df.copy()
    df["venue"] = df["matchup"].apply(lambda m: "Home" if "vs." in m else "Away")
    df["win"] = (df["wl"] == "W").astype(int)

    data = df.pivot_table(index="team_name", columns="venue", values="win", aggfunc="mean")
    data = (data * 100).round(1)
    return data.sort_index(ascending=False)


def make_home_away_figure(data, selected_team="All"):
    fig = go.Figure(go.Heatmap(
        z=data[["Away", "Home"]].values,
        x=["Away", "Home"],
        y=data.index,
        colorscale=[[0, "#d4ece8"], [0.5, "#4a9bb5"], [1, "#1f4e79"]],
        text=data[["Away", "Home"]].values,
        texttemplate="%{text:.1f}%",
        hovertemplate="<b>%{y}</b><br>%{x} win %: %{z}%<extra></extra>",
        colorbar=dict(title="Win %", ticksuffix="%"),
        xgap=2,
        ygap=2,
    ))

    if selected_team in data.index:
        row = list(data.index).index(selected_team)
        fig.add_shape(type="rect", x0=-0.5, x1=1.5, y0=row - 0.5, y1=row + 0.5,
                      line=dict(color="#e0782b", width=3))

    home_better = (data["Home"] > data["Away"]).sum()
    fig.update_layout(
        title=f"{home_better} of {len(data)} NBA Teams Won More Often at Home",
        height=800,
        plot_bgcolor="white",
    )
    fig.update_xaxes(side="top")
    return fig