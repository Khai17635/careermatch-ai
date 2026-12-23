"""Accessible chart labels accompany all color encodings."""

import plotly.graph_objects as go

from .engine import Match

TEAL = "#087969"
BLUE = "#4766c6"


def ring(score: float, label: str) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            values=[score, 100 - score],
            labels=[label, ""],
            hole=0.84,
            marker={"colors": [TEAL, "#e6eef3"]},
            sort=False,
            direction="clockwise",
            textinfo="none",
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.add_annotation(
        text=f"<b>{score:.1f}</b><br><span style='font-size:13px'>{label}</span>",
        font={"size": 34, "color": "#152943"},
        showarrow=False,
        x=0.5,
        y=0.5,
    )
    fig.update_layout(height=207, margin=dict(l=6, r=6, t=6, b=6), paper_bgcolor="rgba(0,0,0,0)")
    return fig


def bars(
    labels: list[str], values: list[float], limit: float = 100, minimize: bool = False
) -> go.Figure:
    best = (min if minimize else max)(values)
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            text=[f"{v:g}" for v in values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y} · %{x:.2f}<extra></extra>",
            marker={
                "color": [TEAL if value == best else BLUE for value in values],
                "cornerradius": 6,
            },
        )
    )
    fig.update_layout(
        height=max(175, len(labels) * 43 + 42),
        margin=dict(l=5, r=50, t=8, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        bargap=0.45,
        font={"size": 14, "color": "#30455d"},
        yaxis={"autorange": "reversed", "type": "category", "automargin": True},
        xaxis={"range": [0, limit], "gridcolor": "#eff2f5", "visible": False},
    )
    return fig


def gaps(item: Match, labels: list[str], categories: list[str]) -> go.Figure:
    fig = go.Figure()
    for label, color, values in zip(
        labels,
        [TEAL, "#de8d42"],
        [
            [len(item.matched_required), len(item.matched_preferred)],
            [len(item.missing_required), len(item.missing_preferred)],
        ],
        strict=True,
    ):
        fig.add_bar(
            y=categories,
            x=values,
            orientation="h",
            name=label,
            marker_color=color,
            text=[v or "" for v in values],
            textposition="inside",
            hovertemplate="%{y} · %{x}",
        )
    fig.update_layout(
        barmode="stack",
        height=210,
        margin=dict(l=4, r=4, t=10, b=6),
        legend={"orientation": "h"},
        yaxis={"autorange": "reversed"},
        bargap=0.46,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"dtick": 1},
    )
    return fig
