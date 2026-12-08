# Venture network tracker

**Live prototype: https://ashnakhandelwal.github.io/venture-network-tracker/**

A startup funding and investor network tracker. It turns public funding news into a map of the venture
market: which startups are getting funded, which investors fund together, and which companies are likely to
raise their next round. It also tests two research questions: do close-knit syndicates slow the next round,
and do rounds announced with prestigious backers raise more than similar rounds?

This repository holds the working prototype and design kit built before the data pipeline. Everything runs on
**fictional sample data**: every company, fund, partner and article is made up, and the numbers are computed
from those rows.

## What's in the prototype

Twelve views in one HTML file, no build step and no server:

| Area | Views |
|---|---|
| Market | **Deal feed**: 100 rounds, sortable and paged, with filters, time windows, a 14-day capital chart, source markers, buzz flags and CSV copy. **Market pulse**: eight quarters by sector, momentum, stage mix, most active funds. **Network map**: the co-investment graph with Louvain clusters, a time scrubber that replays how the network formed, a sector filter, a tie-strength filter, drag and focus, a path finder for warm intros, connectors and repeat partners. |
| Directory | **Companies** ranked by next-round score, with a page each: score breakdown, funding timeline, likely next investors, how the round was announced, the extracted article sentence and sector peers. **Investors** with lead rate, estimated check size and betweenness, and a page each with portfolio, co-investors, who follows them, sector and stage mix, and a data-backed outreach opener. **Watchlist** of starred companies and funds, saved in the browser. |
| Tools | **Who to pitch**: for founders, ranks funds by sector, stage, lead behaviour and recency, with warm-intro paths from your current investors. **Compare**: up to three companies side by side, with shared backers. **Ask the data**: plain-English questions answered with the SQL shown. |
| Research | **Research**: Kaplan-Meier time to next round by syndicate cohesion, round size against status framing, and a score lab where you move the factor weights and watch the ranking change. **Pipeline**: sources, extraction confidence, the review queue and Form D filings without named investors. **Weekly digest**: the newsletter the tool writes. |

Press <kbd>⌘K</kbd> or <kbd>/</kbd> anywhere to search companies, funds, sectors and views. It follows your
system's light or dark mode.

## The design

Day paper by default: a warm paper page, white surfaces, ink rules and one cobalt accent. Night desk, with an
amber accent, is one click away in the top bar. The first visit follows the system setting, and the choice is
remembered after that. Geist is used for everything people read, figures included; Geist Mono only for dates
and IDs. Every section opens with a 24px ink stem, a 2px cut and a hairline, then a kicker with a square
marker. Every change carries a triangle, a sign and a word ("▲ +12% Up vs last week"). Each chart states its
latest value in a line of text above it and highlights one point. Hatching marks anything that is not real
data. The deal feed opens with a live card of the 140 most-connected investors. Motion stays slow and stops
entirely under reduced motion. Each view opens with its finding as the title, then the key figures, then the
main chart. The design is written up in `design/2026-12-08-site-redesign-design.md`.

To check every view in both themes, run `scripts/selftest.sh`. Pass `"&nodata"` to test the sample fallback,
add `375 812` for a phone-size window, or set `RM=1` to force reduced motion. In a browser, add `?selftest` to
the URL and read `await __selftest` in the console.

## What the numbers are

- **Investor network:** a link for every pair of funds in the same round, weighted by shared rounds; Louvain
  clusters; Brandes betweenness for connectors; breadth-first search for intro paths.
- **Syndicate cohesion:** for each round, earlier shared rounds between each pair of its funds over five years,
  each weighted 1/(N − 1) (Wang, Pahnke and McDonald, 2022).
- **Company score (0 to 100):** investor strength, round size for stage, sector momentum and raise speed, on
  placeholder weights until a backtest learns real ones. Cohesion is shown but not counted.
- **Research views:** Kaplan-Meier curves of time to next round (companies that have not raised again are kept as
  still waiting), and round size relative to the stage median against a status-framing score.

## Folders

| Folder | What it is |
|---|---|
| [`docs/`](docs/index.html) | The prototype, served by GitHub Pages. Open `docs/index.html` locally too. |
| [`streamlit-kit/`](streamlit-kit/README.md) | The same design as a Streamlit theme kit: `config.toml`, a `vnt_theme` helper package and a four-page demo app. |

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
