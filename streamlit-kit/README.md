# Venture network tracker: Streamlit theme kit

The look of the [live prototype](https://ashnakhandelwal.github.io/venture-network-tracker/), packaged for the
real Streamlit dashboard. White paper and ink, one cobalt for the thing on each page worth looking at, hairline
rules, square corners and markers, Geist for text and Geist Mono for figures. Tested on Streamlit 1.68.

## What's in it

| File | What it does |
|---|---|
| `.streamlit/config.toml` | Streamlit's native theme: colours, fonts, radii, table header, sidebar, and the palettes `st.bar_chart` and friends use. Covers most of the look with no code. |
| `vnt_theme/__init__.py` | Everything config can't do: a little CSS, the figure row, HTML bar rows, the score breakdown bar, the hatched SAMPLE stamp, square markers, dataframe column presets, a Plotly template, and a PyVis network with square nodes. |
| `app.py` | A four-page demo (deal feed, investors, market pulse, research) showing every piece in use. |
| `sample_data.py` | Fictional rounds and funds for the demo, plus the cohesion formula, the co-investment graph, Louvain clusters and betweenness, done with pandas and NetworkX. |

## Run the demo

```bash
pip install -r requirements.txt
```

```bash
streamlit run app.py
```

Streamlit only reloads edits to `vnt_theme` when it can watch files; on macOS run `pip install watchdog` once, or restart the server after editing the kit.

## Use it in the real app

Copy `.streamlit/config.toml` and the `vnt_theme/` folder into the tracker's repository, then:

```python
import streamlit as st
import vnt_theme as vt

st.set_page_config(page_title="Venture network tracker", layout="wide", page_icon=":material/hub:")
vt.apply(None)            # CSS only; use vt.apply() instead if you don't call set_page_config yourself

vt.headline("$127M raised in 6 rounds this week, led by Cinder Grid", bold="Cinder Grid")  # bold= is drawn in cobalt
vt.kpis([("$127M", "this week", True), (6, "rounds"), (41, "rounds on file")])

st.dataframe(df, column_config={"score": vt.score_column(), "amount": vt.money_column()})

fig = go.Figure(...)       # the 'vnt' Plotly template is already the default
vt.plot(fig)               # keeps the template (Streamlit's own chart theme would override it)

vt.network(G, community, betweenness=bc, selected="MC")   # NetworkX graph -> themed PyVis map
vt.bar_rows([("Meridian Crossover", 39), ("Fernway Capital", 11)], fmt=lambda v: f"{v:.0f}")
vt.stacked_factors([("Investor strength", 17, 30), ("Round size for stage", 12.5, 25)])
```

Helpers: `vt.money(45) -> "$45M"`, `vt.cluster_color(i)`, `vt.sector_color("Fintech")`, and the palette constants
(`vt.INK`, `vt.ACC`, `vt.LINE`, `vt.C1` to `vt.C7`, ...), plus `vt.sample_banner()` and `vt.marker(color)`.

## Design rules the kit follows

- One cobalt thing per view: the headline phrase, the selected fund, the top bar. Everything else is ink or grey.
- Figures, dates and IDs are monospaced; anything not real carries the hatch.
- Each page opens with its finding as the title, a row of key figures, then the main chart.
- Charts never use Streamlit's chart theme (`theme=None`), so the Plotly template wins.
- Network nodes are squares coloured by Louvain cluster, sized by rounds; edges thicken with shared rounds.
- Values are US$ millions everywhere; `money()` formats them.
