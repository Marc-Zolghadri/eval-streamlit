"""Graphiques Plotly aux couleurs ISAE-Supméca."""
import plotly.graph_objects as go

from lib.ui import ARDOISE, GRIS, GRIS_CLAIR

FONT = dict(family="Source Sans Pro, Arial, sans-serif", size=13, color="#2E303B")


def layout(fig: go.Figure, title: str = "", xtitle: str = "", ytitle: str = "", height: int = 380,
           legend: bool = True) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=ARDOISE)), height=height,
        margin=dict(l=50, r=20, t=50 if title else 20, b=45), font=FONT,
        plot_bgcolor="white", paper_bgcolor="white", showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(title=xtitle, showgrid=True, gridcolor=GRIS_CLAIR, zeroline=False, linecolor=GRIS)
    fig.update_yaxes(title=ytitle, showgrid=True, gridcolor=GRIS_CLAIR, zeroline=False, linecolor=GRIS)
    return fig
