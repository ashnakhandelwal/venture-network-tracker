"""Venture network tracker theme kit for Streamlit.

Pair with .streamlit/config.toml. Call ``apply()`` once at the top of every page, then use
the helpers for the pieces Streamlit has no native look for: KPI readouts, HTML bar rows,
score meters, a Plotly template, and a PyVis network styled like the prototype.
"""
from __future__ import annotations

import html
import json
from typing import Iterable, Sequence

import streamlit as st

# ---------------------------------------------------------------- palette
BG = "#0a2540"        # deep sea ground
DEEP = "#071b30"      # nav, inputs, table heads
PANEL = "#0e2f50"     # cards
LINE = "#1f4a72"      # hairlines
LINE2 = "#2c5f8f"     # control borders, axis
INK = "#ffffff"
MUTED = "#a9c1da"
SKY = "#8fd3ff"       # data
PINK = "#ff5c8a"      # the one thing to look at
MINT = "#6fe3c1"      # growth, cluster 3
SAND = "#f2c879"      # caution, buzz, cluster 4
LILAC = "#d7b8ff"

CLUSTER_COLORS = [SKY, PINK, MINT, SAND, LILAC, INK]
SECTOR_COLORS = {
    "AI infrastructure": SKY, "Developer tools": "#b8e4ff", "Fintech": PINK, "Logistics": "#ff9ab5",
    "Consumer": "#ffc2d3", "Health": MINT, "Climate": SAND, "Robotics": LILAC, "Defense": "#c9d6e6",
}
FONT = "Hanken Grotesk, ui-sans-serif, system-ui, sans-serif"


def cluster_color(i: int) -> str:
    return CLUSTER_COLORS[i % len(CLUSTER_COLORS)]


def sector_color(sector: str) -> str:
    return SECTOR_COLORS.get(sector, MUTED)


def money(m: float | None) -> str:
    """US$ millions to a short label: 0.8 -> $800K, 45 -> $45M, 1250 -> $1.2B."""
    if m is None:
        return "n/a"
    if m >= 1000:
        return f"${m / 1000:.1f}".rstrip("0").rstrip(".") + "B"
    if m >= 100:
        return f"${m:.0f}M"
    if m >= 1:
        return f"${m:.1f}".rstrip("0").rstrip(".") + "M"
    return f"${m * 1000:.0f}K"


# ---------------------------------------------------------------- CSS
_CSS = f"""
<style>
:root {{ --vnt-sky:{SKY}; --vnt-pink:{PINK}; --vnt-muted:{MUTED}; --vnt-line:{LINE}; --vnt-panel:{PANEL}; }}
.block-container {{ max-width: 1240px; padding-top: 2.2rem; }}
h1 {{ letter-spacing: -0.02em; line-height: 1.05 !important; text-wrap: balance; }}
h1 strong, h1 b {{ font-weight: 600; }}
[data-testid="stCaptionContainer"], .stCaption {{ color: {MUTED}; }}
/* bordered containers read as panels */
[data-testid="stVerticalBlockBorderWrapper"] {{ background: {PANEL}; }}
/* tabs: muted labels, pink underline on the active one */
.stTabs [data-baseweb="tab"] {{ color: {MUTED}; font-weight: 500; }}
.stTabs [aria-selected="true"] {{ color: {INK}; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: {PINK}; }}
/* sidebar navigation */
[data-testid="stSidebarNav"] a span {{ font-weight: 500; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ box-shadow: inset 3px 0 {PINK}; }}
/* metrics */
[data-testid="stMetricLabel"] p {{ color: {MUTED}; font-size: 0.8125rem; }}
/* kit components */
.vnt-kpis {{ display:flex; flex-wrap:wrap; gap:8px 28px; margin: 4px 0 12px; }}
.vnt-kpi b {{ display:block; font-weight:300; font-size:clamp(28px,3vw,40px); line-height:1.1; white-space:nowrap; }}
.vnt-kpi span {{ font-size:13px; color:{MUTED}; }}
.vnt-kpi b.pk {{ color:{PINK}; }}
.vnt-rows {{ display:grid; grid-template-columns:minmax(0,max-content) minmax(40px,1fr) max-content; gap:8px 12px; align-items:center; font-size:14px; }}
.vnt-rows i {{ display:block; height:10px; background:{SKY}; border-radius:2px; }}
.vnt-rows i.pk {{ background:{PINK}; }}
.vnt-rows em {{ font-style:normal; color:{MUTED}; text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.vnt-stack {{ display:flex; height:28px; border-radius:4px; overflow:hidden; background:{DEEP}; margin:8px 0 12px; }}
.vnt-tag {{ display:inline-block; font-size:12px; border:1px solid {LINE2}; border-radius:3px; padding:0 6px; color:{MUTED}; }}
.vnt-tag.new {{ border-color:{PINK}; color:{PINK}; }}
.vnt-tag.buzz {{ border-color:{SAND}; color:{SAND}; }}
.vnt-note {{ font-size:13px; color:{MUTED}; }}
.vnt-dot {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; }}
</style>
"""


def apply(page_title: str | None = "Venture network tracker", wide: bool = True) -> None:
    """Inject the kit's CSS, and set the page config unless page_title is None.

    With st.navigation, call st.set_page_config yourself in the entry script and use apply(None).
    """
    if page_title is not None:
        st.set_page_config(page_title=page_title, layout="wide" if wide else "centered", page_icon=":material/hub:")
    st.html(_CSS)


# ---------------------------------------------------------------- HTML components
def _e(s) -> str:
    return html.escape(str(s))


def headline(text: str, bold: str | None = None, lede: str | None = None) -> None:
    """A light title with one bold phrase, the way each prototype view opens with its finding."""
    t = _e(text)
    if bold:
        t = t.replace(_e(bold), f"<b>{_e(bold)}</b>", 1)
    st.html(f"<h1 style='font-weight:300;font-size:clamp(32px,4.2vw,52px);margin:0'>{t}</h1>"
            + (f"<p style='color:{MUTED};margin:8px 0 0;max-width:70ch'>{_e(lede)}</p>" if lede else ""))


def kpis(items: Iterable[Sequence]) -> None:
    """items: (value, label) or (value, label, highlight). Highlight one at most."""
    cells = "".join(
        f"<div class='vnt-kpi'><b class='{'pk' if len(i) > 2 and i[2] else ''}'>{_e(i[0])}</b><span>{_e(i[1])}</span></div>"
        for i in items)
    st.html(f"<div class='vnt-kpis'>{cells}</div>")


def bar_rows(items: Iterable[Sequence], fmt=str, highlight_first: bool = True) -> None:
    """Horizontal bars as HTML rows: (label, value) pairs on one shared scale, value in its own column."""
    items = list(items)
    if not items:
        st.html(f"<p class='vnt-note'>Nothing to show yet.</p>")
        return
    top = max(v for _, v in items) or 1
    rows = "".join(
        f"<span>{_e(label)}</span><i class='{'pk' if highlight_first and n == 0 else ''}' style='width:{max(2, v / top * 100):.1f}%'></i><em>{_e(fmt(v))}</em>"
        for n, (label, v) in enumerate(items))
    st.html(f"<div class='vnt-rows'>{rows}</div>")


def stacked_factors(factors: Sequence[tuple[str, float, float]]) -> None:
    """A score broken into parts: (name, points, max points). Colours follow the cluster palette."""
    seg = "".join(f"<div title='{_e(n)}' style='width:{p}%;background:{cluster_color([0,2,3,4][k % 4])}'></div>"
                  for k, (n, p, _) in enumerate(factors))
    rows = "".join(
        f"<span><i class='vnt-dot' style='background:{cluster_color([0,2,3,4][k % 4])}'></i>{_e(n)}</span>"
        f"<i style='width:{p / mx * 100:.1f}%;background:{cluster_color([0,2,3,4][k % 4])}'></i><em>{p:.1f} of {mx:g}</em>"
        for k, (n, p, mx) in enumerate(factors))
    st.html(f"<div class='vnt-stack'>{seg}</div><div class='vnt-rows'>{rows}</div>")


def score_column(label: str = "Score", help: str | None = None):
    """Column config for a 0-100 score in st.dataframe."""
    return st.column_config.ProgressColumn(label, min_value=0, max_value=100, format="%d", help=help)


def money_column(label: str = "Amount", help: str | None = None):
    """Column config for US$ millions in st.dataframe."""
    return st.column_config.NumberColumn(label, format="$%.1fM", help=help)


# ---------------------------------------------------------------- Plotly
def plotly_template():
    """A Plotly template matching the theme. Registered as 'vnt' and set as default on import of plotly."""
    import plotly.graph_objects as go
    import plotly.io as pio

    t = go.layout.Template()
    t.layout = go.Layout(
        font=dict(family=FONT, size=13, color=MUTED),
        title=dict(font=dict(size=17, color=INK), x=0, xanchor="left", xref="paper", y=0.98, yref="container", yanchor="top"),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        colorway=[SKY, PINK, MINT, SAND, LILAC, "#b8e4ff", "#ff9ab5", "#c9d6e6"],
        xaxis=dict(gridcolor=LINE, zerolinecolor=LINE2, linecolor=LINE2, tickcolor=LINE2, showgrid=False),
        yaxis=dict(gridcolor=LINE, zerolinecolor=LINE2, linecolor=LINE2, tickcolor=LINE2, showgrid=True),
        legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=DEEP, bordercolor=LINE2, font=dict(family=FONT, color=INK)),
        margin=dict(l=8, r=8, t=88, b=8),  # room for a title line and a legend line above the plot
        bargap=0.3,
    )
    pio.templates["vnt"] = t
    pio.templates.default = "vnt"
    return t


def plot(fig, **kw) -> None:
    """st.plotly_chart with the kit's defaults: theme=None so Streamlit keeps our template, no mode bar clutter."""
    kw.setdefault("use_container_width", True)
    kw.setdefault("config", {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})
    st.plotly_chart(fig, theme=None, **kw)


# ---------------------------------------------------------------- PyVis network
def network_html(G, community: dict, betweenness: dict | None = None, height: int = 560,
                 selected: str | None = None, label_attr: str = "label", size_attr: str = "rounds") -> str:
    """Render a networkx graph as a themed PyVis page. Node attrs: label, rounds. Edge attr: weight."""
    from pyvis.network import Network

    net = Network(height=f"{height}px", width="100%", bgcolor=PANEL, font_color=MUTED, cdn_resources="in_line")
    betweenness = betweenness or {}
    near = set(G.neighbors(selected)) | {selected} if selected in G else None
    for n, d in G.nodes(data=True):
        col = cluster_color(community.get(n, 0))
        dim = near is not None and n not in near
        net.add_node(n, label=d.get(label_attr, str(n)), title=f"{d.get(label_attr, n)}\n{d.get(size_attr, 0)} rounds\ncluster {community.get(n, 0) + 1}",
                     size=10 + (d.get(size_attr, 1) ** 0.5) * 5,
                     color={"background": col, "border": INK if n == selected else PANEL,
                            "highlight": {"background": col, "border": INK}, "hover": {"background": col, "border": INK}},
                     opacity=0.25 if dim else 1, borderWidth=3 if n == selected else 2,
                     font={"color": INK if n == selected else MUTED, "face": FONT, "size": 14, "strokeWidth": 4, "strokeColor": PANEL})
    for a, b, d in G.edges(data=True):
        on = near is None or (selected in (a, b))
        w = d.get("weight", 1)
        net.add_edge(a, b, value=w, title=f"{w} shared round{'s' if w != 1 else ''}",
                     color={"color": PINK if (on and near is not None) else SKY, "opacity": 0.85 if on and near else (0.35 if on else 0.06),
                            "highlight": PINK, "hover": PINK})
    net.set_options(json.dumps({
        "physics": {"solver": "forceAtlas2Based", "forceAtlas2Based": {"gravitationalConstant": -60, "springLength": 110, "avoidOverlap": 0.6},
                    "stabilization": {"iterations": 300}},
        "interaction": {"hover": True, "tooltipDelay": 80, "navigationButtons": False},
        "edges": {"smooth": False, "scaling": {"min": 1, "max": 6}},
        "nodes": {"shape": "dot"},
    }))
    page = net.generate_html()
    # strip PyVis's Bootstrap card, its border and the empty heading so the graph sits flush on the panel
    return (page.replace("border: 1px solid lightgray;", "border: 0;")
            .replace('<div class="card" style="width: 100%">', '<div style="width: 100%">', 1)
            .replace("<center>\n          <h1></h1>\n        </center>", "", 1)
            .replace("<body>", f"<body style='margin:0;background:{PANEL}'>", 1))


def network(G, community: dict, height: int = 560, **kw) -> None:
    import streamlit.components.v1 as components
    components.html(network_html(G, community, height=height, **kw), height=height + 10, scrolling=False)


plotly_template()
