"""Demo app for the theme kit: four of the tracker's views on fictional sample data.

Run:  streamlit run app.py
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from lifelines import KaplanMeierFitter

import vnt_theme as vt
from sample_data import INVESTORS, TODAY, load

st.set_page_config(page_title="Venture network tracker", layout="wide", page_icon=":material/hub:")
vt.apply(None)
rounds, G, community, betweenness = load()
today = pd.Timestamp(TODAY)


def deal_feed():
    week = rounds[rounds.date >= today - pd.to_timedelta(7, unit="D")]
    big = week.sort_values("amount", ascending=False).iloc[0]
    vt.headline(f"{vt.money(week.amount.sum())} raised in {len(week)} rounds this week, led by {big.company}", bold=big.company,
                lede="Every round from the four sources, deduplicated, matched to known funds and scored.")
    vt.kpis([(vt.money(week.amount.sum()), "this week", True), (len(week), "rounds"), (len(rounds), "rounds on file")])
    with st.container(border=True):
        c1, c2, c3 = st.columns([3, 1, 1])
        q = c1.text_input("Search", placeholder="Search company, fund or country", label_visibility="collapsed")
        sector = c2.selectbox("Sector", ["All sectors", *sorted(rounds.sector.unique())], label_visibility="collapsed")
        stage = c3.selectbox("Stage", ["All stages", *rounds.stage.unique()], label_visibility="collapsed")
        df = rounds.copy()
        if q:
            hay = df.company + " " + df.country + " " + df.sector + " " + df.investors.apply(lambda x: " ".join(INVESTORS[k] for k in x))
            df = df[hay.str.contains(q, case=False)]
        if sector != "All sectors":
            df = df[df.sector == sector]
        if stage != "All stages":
            df = df[df.stage == stage]
        # placeholder score: investor centrality + size for stage, until the backtest learns weights
        deg = dict(G.degree())
        stage_med = rounds.groupby("stage").amount.median()
        df["score"] = df.apply(lambda r: min(100, 55 * sum(deg[k] for k in r.investors) / len(r.investors) / max(deg.values())
                                             + 45 * min(r.amount / stage_med[r.stage] / 2, 1)), axis=1).round()
        df["Lead"] = df.lead
        st.dataframe(
            df.sort_values("date", ascending=False)[["date", "company", "sector", "stage", "amount", "Lead", "score", "cohesion", "sources"]],
            hide_index=True, use_container_width=True, height=460,
            column_config={
                "date": st.column_config.DateColumn("Date", format="MMM D, YYYY"),
                "company": "Company", "sector": "Sector", "stage": "Stage",
                "amount": vt.money_column(),
                "score": vt.score_column(help="Chance of raising the next round within 12 to 18 months (placeholder weights)"),
                "cohesion": st.column_config.NumberColumn("Cohesion", format="%.2f", help="Earlier shared rounds among this round's funds"),
                "sources": st.column_config.NumberColumn("Buzz", help="Sources that covered the round; not part of the score"),
            })
        st.html("<p class='vnt-note'>Sample data: every company and fund is fictional.</p>")


def investors_view():
    names = {k: INVESTORS[k] for k in G.nodes}
    top = max(betweenness, key=betweenness.get)
    k = max(community.values()) + 1
    vt.headline(f"{k} clusters of funds; {names[top]} bridges the most of them", bold=names[top],
                lede="Each line joins two funds that invested in the same round. Clusters come from Louvain community detection.")
    vt.kpis([(G.number_of_nodes(), "funds"), (G.number_of_edges(), "co-investor pairs"), (k, "clusters", True),
             (f"{nx_density():.0%}", "network density")])
    left, right = st.columns([6, 4])
    with right:
        pick = st.selectbox("Focus a fund", ["None", *sorted(names.values())])
        sel = next((k for k, v in names.items() if v == pick), None)
        with st.container(border=True):
            st.subheader("Connectors")
            st.caption("Funds on the most shortest paths between other funds (betweenness centrality).")
            vt.bar_rows([(names[n], b * 100) for n, b in sorted(betweenness.items(), key=lambda x: -x[1])[:5]], fmt=lambda v: f"{v:.0f}")
        with st.container(border=True):
            st.subheader("Repeat partners")
            pairs = sorted(G.edges(data="weight"), key=lambda e: -e[2])[:5]
            vt.bar_rows([(f"{names[a]} + {names[b]}", w) for a, b, w in pairs], fmt=lambda v: f"{v} rounds")
    with left:
        with st.container(border=True):
            st.html("".join(f"<span style='margin-right:16px;font-size:14px;color:{vt.MUTED}'>{vt.marker(vt.cluster_color(i))}Cluster {i + 1}</span>" for i in range(k)))
            vt.network(G, community, betweenness=betweenness, selected=sel, height=540)


def nx_density():
    import networkx as nx
    return nx.density(G)


def pulse():
    r = rounds.copy()
    r["quarter"] = r.date.dt.to_period("Q").dt.strftime("%Y Q%q")
    qs = sorted(r.quarter.unique())[-6:]
    r = r[r.quarter.isin(qs)]
    by = r.pivot_table(index="quarter", columns="sector", values="amount", aggfunc="sum", fill_value=0).reindex(qs)
    tot = by.sum(axis=1)
    vt.headline(f"{vt.money(tot.iloc[-1])} announced in {qs[-1]} so far", bold=vt.money(tot.iloc[-1]),
                lede="Money announced by sector each quarter; the last quarter is still open.")
    with st.container(border=True):
        fig = go.Figure()
        for s in by.columns:
            fig.add_bar(x=by.index, y=by[s], name=s, marker_color=vt.sector_color(s), marker_line=dict(color=vt.BG, width=1.5))
        fig.add_scatter(x=by.index, y=tot, mode="text", text=[vt.money(v) for v in tot], textposition="top center",
                        textfont=dict(color=vt.INK, size=13), showlegend=False, hoverinfo="skip")
        fig.update_layout(barmode="stack", height=380, title="Capital by quarter, all sectors", yaxis=dict(visible=False))
        vt.plot(fig)
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.subheader("Native chart, themed by config.toml")
        st.bar_chart(by.T.sum(axis=1).sort_values(), horizontal=True, height=300)
    with c2, st.container(border=True):
        st.subheader("Most active funds, last 90 days")
        recent = rounds[rounds.date > today - pd.to_timedelta(90, unit="D")].explode("investors")
        vt.bar_rows([(INVESTORS[k], n) for k, n in recent.investors.value_counts().head(6).items()], fmt=lambda v: f"{v} rounds")


def research():
    multi = rounds[(rounds.n_investors > 1) & (rounds.date < "2026-10-01")].copy()
    multi["waited"] = ((multi.next_date.fillna(today) - multi.date).dt.days / 30.44)
    multi["raised"] = multi.next_date.notna()
    med = multi.cohesion.median()
    vt.headline("Do close-knit syndicates slow the next round?", bold="close-knit",
                lede="Kaplan-Meier curves on sample data, far too small to read anything into; the Cox model runs in phase 3.")
    vt.sample_banner("These curves come from fictional rows and show how the page will read, not what the market does.")
    with st.container(border=True):
        fig = go.Figure()
        for name, part, col in [("High cohesion", multi[multi.cohesion > med], vt.ACC), ("Low cohesion", multi[multi.cohesion <= med], vt.INK2)]:
            km = KaplanMeierFitter().fit(part.waited, part.raised, label=name)
            sf = km.survival_function_
            fig.add_scatter(x=sf.index, y=sf[name], mode="lines", line=dict(shape="hv", width=2.5, color=col), name=f"{name} ({len(part)} rounds)")
        fig.update_layout(height=380, title="Share of companies still waiting for their next round",
                          xaxis=dict(title="Months since round", showgrid=True), yaxis=dict(tickformat=".0%", range=[0, 1.02]))
        vt.plot(fig)
    with st.container(border=True):
        st.subheader("Score breakdown component")
        vt.stacked_factors([("Investor strength", 17.0, 30), ("Round size for stage", 12.5, 25), ("Sector momentum", 19.5, 20), ("Raise speed", 19.4, 25)])
        st.html("<p class='vnt-note'>The same component the company pages use. Values here are an example.</p>")


pg = st.navigation([
    st.Page(deal_feed, title="Deal feed", icon=":material/view_list:", default=True),
    st.Page(investors_view, title="Investors", icon=":material/hub:", url_path="investors"),
    st.Page(pulse, title="Market pulse", icon=":material/monitoring:", url_path="pulse"),
    st.Page(research, title="Research", icon=":material/science:", url_path="research"),
])
pg.run()
