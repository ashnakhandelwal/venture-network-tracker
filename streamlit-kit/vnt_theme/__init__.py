"""Venture network tracker theme kit for Streamlit.

Pair with .streamlit/config.toml. Call ``apply()`` once at the top of every page, then use
the helpers for the pieces Streamlit has no native look for: the figure row, HTML bar rows,
the score breakdown, the SAMPLE stamp, square markers, a Plotly template and a PyVis network.
"""
from __future__ import annotations

import html
import json
from typing import Iterable, Sequence

import streamlit as st

# ---------------------------------------------------------------- palette
BG = "#ffffff"        # paper
SUNK = "#f6f6f3"      # sidebar, table hover, code
PANEL = "#ffffff"     # cards are hairline boxes, not fills
LINE = "#e6e6e1"      # hairlines
LINE2 = "#b4b6bb"     # control borders, axis, hatch
INK = "#0b0c0f"
INK2 = "#45484f"      # data that is not the point
MUTED = "#656972"     # labels, captions
ACC = "#0038ff"       # cobalt: the one thing to look at, actions, selection
POS, NEG, WARN = "#0a7a4b", "#cc2a1d", "#9a5a00"
C1, C2, C3, C4, C5, C6, C7 = "#0038ff", "#e85d00", "#00927d", "#c4146f", "#a87b00", "#2b8fd6", "#5b6472"
DEEP = SUNK           # old names, kept so earlier code keeps working
SKY, PINK, MINT, SAND, LILAC = INK2, ACC, C3, C5, C4

CLUSTER_COLORS = [C1, C2, C3, C4, C5, C6, C7]
SECTOR_COLORS = {
    "AI infrastructure": C1, "Developer tools": C6, "Fintech": C4, "Health": C3, "Climate": C5,
    "Robotics": C2, "Defense": C7, "Consumer": C4, "Logistics": C2,
}
FACTOR_COLORS = [C1, C3, C5, C2]
FONT = "Geist, ui-sans-serif, system-ui, sans-serif"
MONO = "Geist Mono, ui-monospace, SF Mono, Menlo, monospace"
HATCH = f"repeating-linear-gradient(-45deg,{LINE2} 0 1px,transparent 1px 5px)"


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
:root {{ --vnt-acc:{ACC}; --vnt-ink:{INK}; --vnt-muted:{MUTED}; --vnt-line:{LINE}; }}
.block-container {{ max-width: 1320px; padding-top: 2rem; }}
h1 {{ letter-spacing: -0.025em; line-height: 1.06 !important; text-wrap: balance; }}
h1 em {{ font-style: normal; color: {ACC}; }}
[data-testid="stCaptionContainer"], .stCaption {{ color: {MUTED}; }}
/* figures, dates and IDs in mono */
[data-testid="stMetricValue"], .vnt-m {{ font-family: {MONO}; font-variant-numeric: tabular-nums; letter-spacing: -0.03em; }}
[data-testid="stMetricLabel"] p {{ color: {MUTED}; font-size: 0.75rem; }}
/* bordered containers are hairline boxes */
[data-testid="stVerticalBlockBorderWrapper"] {{ background: {PANEL}; border-color: {LINE} !important; }}
/* tabs: ink underline, mono labels */
.stTabs [data-baseweb="tab"] {{ color: {MUTED}; font-weight: 500; }}
.stTabs [aria-selected="true"] {{ color: {INK}; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: {ACC}; }}
/* sidebar navigation: cobalt rule on the current page */
[data-testid="stSidebarNav"] a span {{ font-weight: 500; }}
[data-testid="stSidebarNav"] a[aria-current="page"] {{ box-shadow: inset 2px 0 {ACC}; background: {BG}; }}
/* table header: 2px ink rule like the prototype */
[data-testid="stDataFrame"] {{ border-top: 2px solid {INK}; }}
/* kit components */
.vnt-figs {{ display:inline-grid; grid-auto-flow:column; grid-auto-columns:minmax(7.5em,auto); border:1px solid {LINE}; margin:6px 0 14px; max-width:100%; }}
.vnt-figs div {{ padding:10px 14px; border-left:1px solid {LINE}; }}
.vnt-figs div:first-child {{ border-left:0; }}
.vnt-figs b {{ display:block; font:400 clamp(22px,2.4vw,30px)/1.1 {MONO}; letter-spacing:-.03em; white-space:nowrap; }}
.vnt-figs b.a {{ color:{ACC}; }}
.vnt-figs span {{ font-size:12px; color:{MUTED}; }}
@media (max-width: 700px) {{ .vnt-figs {{ display:grid; grid-auto-flow:row; grid-template-columns:repeat(2,minmax(0,1fr)); }} .vnt-figs div {{ border-left:0; border-top:1px solid {LINE}; }} }}
.vnt-rows {{ display:grid; grid-template-columns:minmax(0,max-content) minmax(40px,1fr) max-content; gap:9px 12px; align-items:center; font-size:14px; }}
.vnt-rows i {{ display:block; height:10px; background:{INK2}; }}
.vnt-rows i.a {{ background:{ACC}; }}
.vnt-rows em {{ font:400 12.5px {MONO}; font-style:normal; color:{INK2}; text-align:right; white-space:nowrap; }}
.vnt-split {{ display:flex; height:22px; gap:2px; margin:8px 0 12px; }}
.vnt-tag {{ display:inline-block; font:500 11.5px {MONO}; border:1px solid {LINE2}; padding:0 5px; color:{INK2}; line-height:18px; }}
.vnt-tag.a {{ border-color:{ACC}; color:{ACC}; }}
.vnt-tag.w {{ border-color:{WARN}; color:{WARN}; }}
.vnt-tag.h {{ background:{HATCH}; color:{INK}; }}
.vnt-hatch {{ background:{HATCH}; border:1px dashed {LINE2}; padding:10px 12px; font-size:13px; color:{INK2}; }}
.vnt-hatch b {{ background:{BG}; padding:0 4px; font-family:{MONO}; font-weight:500; color:{INK}; }}
.vnt-note {{ font-size:13px; color:{MUTED}; }}
.vnt-mk, .vnt-rows i.vnt-mk {{ display:inline-block; width:8px; height:8px; margin-right:7px; vertical-align:1px; }}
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
    """The view's finding as its title, with one phrase in cobalt (pass it as bold=)."""
    t = _e(text)
    if bold:
        t = t.replace(_e(bold), f"<em>{_e(bold)}</em>", 1)
    st.html(f"<h1 style='font-weight:500;font-size:clamp(30px,3.6vw,46px);margin:0;max-width:30ch'>{t}</h1>"
            + (f"<p style='color:{INK2};margin:10px 0 0;max-width:72ch'>{_e(lede)}</p>" if lede else ""))


def kpis(items: Iterable[Sequence]) -> None:
    """items: (value, label) or (value, label, highlight). Highlight one at most."""
    cells = "".join(
        f"<div><b class='{'a' if len(i) > 2 and i[2] else ''}'>{_e(i[0])}</b><span>{_e(i[1])}</span></div>"
        for i in items)
    st.html(f"<div class='vnt-figs'>{cells}</div>")


def bar_rows(items: Iterable[Sequence], fmt=str, highlight_first: bool = True) -> None:
    """Horizontal bars as HTML rows: (label, value) pairs on one shared scale, value in its own column."""
    items = list(items)
    if not items:
        st.html(f"<p class='vnt-note'>Nothing to show yet.</p>")
        return
    top = max(v for _, v in items) or 1
    rows = "".join(
        f"<span>{_e(label)}</span><i class='{'a' if highlight_first and n == 0 else ''}' style='width:{max(2, v / top * 100):.1f}%'></i><em>{_e(fmt(v))}</em>"
        for n, (label, v) in enumerate(items))
    st.html(f"<div class='vnt-rows'>{rows}</div>")


def stacked_factors(factors: Sequence[tuple[str, float, float]]) -> None:
    """A score broken into parts: (name, points, max points). Colours follow the cluster palette."""
    col = lambda k: FACTOR_COLORS[k % len(FACTOR_COLORS)]
    seg = "".join(f"<div title='{_e(n)}' style='width:{p}%;background:{col(k)}'></div>" for k, (n, p, _) in enumerate(factors))
    rows = "".join(
        f"<span><i class='vnt-mk' style='background:{col(k)}'></i>{_e(n)}</span>"
        f"<i style='width:{p / mx * 100:.1f}%;background:{col(k)}'></i><em>{p:.1f} of {mx:g}</em>"
        for k, (n, p, mx) in enumerate(factors))
    st.html(f"<div class='vnt-split'>{seg}</div><div class='vnt-rows'>{rows}</div>")


def sample_banner(text: str = "Every company, fund and article here is fictional. Numbers are computed from those rows.") -> None:
    """The hatched stamp the prototype uses for anything that is not real data."""
    st.html(f"<div class='vnt-hatch'><b>SAMPLE</b> {_e(text)}</div>")


def marker(color: str, diamond: bool = False) -> str:
    """A square legend/status marker as an HTML string, for st.html or st.markdown(unsafe_allow_html=True)."""
    return f"<i class='vnt-mk' style='background:{color}{';transform:rotate(45deg) scale(.85)' if diamond else ''}'></i>"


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
        font=dict(family=FONT, size=12.5, color=MUTED),
        title=dict(font=dict(size=16, color=INK), x=0, xanchor="left", xref="paper", y=0.98, yref="container", yanchor="top"),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        colorway=CLUSTER_COLORS,
        xaxis=dict(gridcolor=LINE, zerolinecolor=INK, linecolor=INK, tickcolor=INK, showgrid=False, tickfont=dict(family=MONO)),
        yaxis=dict(gridcolor=LINE, zerolinecolor=INK, linecolor=LINE, showgrid=True, tickfont=dict(family=MONO)),
        legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=INK, bordercolor=INK, font=dict(family=FONT, color=BG)),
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
    """Render a networkx graph as a themed PyVis page: square nodes by cluster, cobalt for the selected fund's ties.
    Node attrs: label, rounds. Edge attr: weight."""
    from pyvis.network import Network

    net = Network(height=f"{height}px", width="100%", bgcolor=BG, font_color=MUTED, cdn_resources="in_line")
    betweenness = betweenness or {}
    near = set(G.neighbors(selected)) | {selected} if selected in G else None
    for n, d in G.nodes(data=True):
        col = cluster_color(community.get(n, 0))
        dim = near is not None and n not in near
        net.add_node(n, label=d.get(label_attr, str(n)), title=f"{d.get(label_attr, n)}\n{d.get(size_attr, 0)} rounds\ncluster {community.get(n, 0) + 1}",
                     size=7 + (d.get(size_attr, 1) ** 0.5) * 4, shape="square",
                     color={"background": col, "border": INK if n == selected else BG,
                            "highlight": {"background": col, "border": INK}, "hover": {"background": col, "border": INK}},
                     opacity=0.25 if dim else 1, borderWidth=3 if n == selected else 2,
                     font={"color": INK if n == selected else MUTED, "face": MONO, "size": 12, "strokeWidth": 4, "strokeColor": BG})
    for a, b, d in G.edges(data=True):
        on = near is None or (selected in (a, b))
        w = d.get("weight", 1)
        net.add_edge(a, b, value=w, title=f"{w} shared round{'s' if w != 1 else ''}",
                     color={"color": ACC if (on and near is not None) else INK2, "opacity": 0.9 if on and near else (0.28 if on else 0.06),
                            "highlight": ACC, "hover": ACC})
    net.set_options(json.dumps({
        "physics": {"solver": "forceAtlas2Based", "forceAtlas2Based": {"gravitationalConstant": -60, "springLength": 110, "avoidOverlap": 0.6},
                    "stabilization": {"iterations": 300}},
        "interaction": {"hover": True, "tooltipDelay": 80, "navigationButtons": False},
        "edges": {"smooth": False, "scaling": {"min": 1, "max": 6}},
        "nodes": {"shape": "square"},
    }))
    page = net.generate_html()
    # strip PyVis's Bootstrap card, its border and the empty heading so the graph sits flush on the panel
    return (page.replace("border: 1px solid lightgray;", "border: 0;")
            .replace('<div class="card" style="width: 100%">', '<div style="width: 100%">', 1)
            .replace("<center>\n          <h1></h1>\n        </center>", "", 1)
            .replace("<body>", f"<body style='margin:0;background:{BG}'>", 1))


def network(G, community: dict, height: int = 560, **kw) -> None:
    import streamlit.components.v1 as components
    components.html(network_html(G, community, height=height, **kw), height=height + 10, scrolling=False)


plotly_template()
