# Venture network tracker

A startup funding and investor network tracker. It turns public funding news into a map of the venture
market: which startups are getting funded, which investors fund together, and which companies are likely to
raise their next round. It also tests two research questions: do close-knit syndicates slow the next round,
and do rounds announced with prestigious backers raise more than similar rounds?

This repository holds the design work done before the pipeline is built. Everything runs on **fictional sample
data**: every company, fund, partner and article is made up.

## What's here

| Folder | What it is |
|---|---|
| [`prototype/`](prototype/index.html) | A clickable prototype of all seven views in one HTML file: deal feed, company pages, investor network map, market pulse, research, weekly digest and plain-English queries. Open `prototype/index.html` in a browser; nothing to install. |
| [`streamlit-kit/`](streamlit-kit/README.md) | The same design as a Streamlit theme kit: `config.toml`, a `vnt_theme` helper package (readouts, bar rows, score breakdown, Plotly template, PyVis network) and a four-page demo app. |

## The design

Deep-sea navy ground, white ink, sky blue for data, pink for the one thing on each page worth looking at, mint
and sand for clusters. Hanken Grotesk throughout. Each view opens with its finding as the title, then the key
figures, then the main chart.

## What the prototype computes

The numbers are calculated from the sample rows, with the methods the real tool will use:

- **Investor network:** a link for every pair of funds in the same round, weighted by shared rounds; Louvain
  clusters; betweenness centrality for connectors; repeat partners; rivals (pairs sharing fewer rounds than chance).
- **Syndicate cohesion:** for each round, earlier shared rounds between each pair of its funds over five years,
  each weighted 1/(N − 1) (Wang, Pahnke and McDonald, 2022).
- **Company score (0 to 100):** investor strength, round size for stage, sector momentum and raise speed, on
  placeholder weights until a backtest learns real ones. Cohesion is shown but not counted.
- **Research views:** Kaplan-Meier curves of time to next round (companies that have not raised again are kept as
  still waiting), and round size against a status-framing score.

## Run the Streamlit demo

```bash
cd streamlit-kit && pip install -r requirements.txt
```

```bash
streamlit run app.py
```

## Planned build

Python pipeline: RSS feeds (TechCrunch, Crunchbase News), a TLDR inbox and SEC Form D filings, Claude API
extraction with Pydantic validation, rapidfuzz name matching, SQLite then Postgres, NetworkX and lifelines for
the analysis, a Streamlit dashboard, and a daily GitHub Actions run. Built in four phases, each gated on a check.
