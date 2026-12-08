"""Fictional sample rounds for the demo app. Every company, fund and partner here is made up.

Replace ``load()`` with a query against your real SQLite/Postgres tables; the demo pages only
need the DataFrames and graph this returns.
"""
from __future__ import annotations

from datetime import date
from itertools import combinations

import networkx as nx
import pandas as pd
import streamlit as st

TODAY = date(2026, 12, 8)

INVESTORS = {
    "AP": "Atlas Peak Growth", "NG": "Northgate Partners", "HS": "Halverson Street Ventures", "QH": "Quarry Hill Capital",
    "MV": "Monsoon Ventures", "BS": "Banyan Seed", "HL": "Harbor Lane Capital", "TF": "Tamarind Fund",
    "CF": "Copperleaf Fund", "FC": "Fernway Capital", "OM": "Old Mill Bio", "SP": "Sable Point",
    "KC": "Kestrel Credit", "MC": "Meridian Crossover", "GA": "Granite Arc", "DS": "Driftwood Seed",
}

# company, sector, country, date, stage, amount (US$ M), investors (lead first), sources
ROUNDS = [
    ("Quietline AI", "AI infrastructure", "US", "2025-07-10", "Series B", 48, "NG AP HS", 2),
    ("Quietline AI", "AI infrastructure", "US", "2026-04-08", "Series C", 140, "AP NG QH MC", 4),
    ("Northwind Compute", "AI infrastructure", "US", "2025-09-02", "Series C", 120, "AP QH", 3),
    ("Northwind Compute", "AI infrastructure", "US", "2026-10-15", "Growth", 320, "MC AP QH NG", 4),
    ("Paperkite AI", "AI infrastructure", "UK", "2026-12-06", "Seed", 12, "HS NG", 2),
    ("Lumenfold", "AI infrastructure", "US", "2025-06-20", "Seed", 6, "HS", 1),
    ("Lumenfold", "AI infrastructure", "US", "2026-03-03", "Series A", 30, "QH HS", 2),
    ("Stackyard", "Developer tools", "US", "2026-06-10", "Pre-seed", 1.8, "DS", 1),
    ("Stackyard", "Developer tools", "US", "2026-12-03", "Seed", 7, "HS DS BS", 2),
    ("Tessellate", "Developer tools", "UK", "2025-10-20", "Pre-seed", 1.5, "BS", 1),
    ("Tessellate", "Developer tools", "UK", "2026-11-06", "Seed", 9, "HL BS HS", 2),
    ("Moraine Labs", "Developer tools", "US", "2025-08-04", "Seed", 5, "HS", 1),
    ("Moraine Labs", "Developer tools", "US", "2026-09-22", "Series A", 20, "HS QH HL", 2),
    ("Ledgerlight", "Fintech", "US", "2025-06-18", "Pre-seed", 1.2, "BS", 1),
    ("Ledgerlight", "Fintech", "US", "2026-01-14", "Seed", 6, "HL BS TF", 2),
    ("Monsoon Pay", "Fintech", "India", "2026-04-29", "Seed", 3.5, "BS TF", 1),
    ("Monsoon Pay", "Fintech", "India", "2026-12-05", "Series A", 16, "MV BS TF HL", 3),
    ("Lattice Harbor", "Fintech", "India", "2025-07-22", "Series A", 14, "MV TF", 2),
    ("Lattice Harbor", "Fintech", "India", "2026-10-28", "Series B", 45, "MV MC HL", 3),
    ("Saffron Rails", "Logistics", "India", "2025-08-11", "Seed", 4, "TF BS", 1),
    ("Saffron Rails", "Logistics", "India", "2026-02-03", "Series A", 22, "MV TF HL", 2),
    ("Chaipoint Labs", "Consumer", "India", "2026-09-04", "Series A", 15, "MV HL", 2),
    ("Hearthline", "Consumer", "US", "2026-12-04", "Seed", 5.5, "HL TF DS", 1),
    ("Tidewell Health", "Health", "UK", "2025-11-05", "Seed", 5, "OM SP", 1),
    ("Tidewell Health", "Health", "UK", "2026-03-19", "Series A", 18, "CF OM SP", 2),
    ("Orchard Bio", "Health", "US", "2025-06-30", "Series A", 21, "FC OM", 2),
    ("Orchard Bio", "Health", "US", "2026-07-02", "Series B", 75, "CF FC OM MC", 3),
    ("Veridian Assay", "Health", "US", "2025-09-29", "Seed", 4.5, "SP", 1),
    ("Veridian Assay", "Health", "US", "2026-12-02", "Series A", 24, "FC SP OM", 2),
    ("Fennel Health", "Health", "India", "2026-08-20", "Seed", 3, "SP OM", 1),
    ("Gridform", "Climate", "Germany", "2025-12-01", "Seed", 5, "DS GA", 1),
    ("Gridform", "Climate", "Germany", "2026-05-21", "Series A", 27, "GA DS FC", 2),
    ("Brightwater Energy", "Climate", "India", "2025-09-15", "Series A", 19, "GA MC", 2),
    ("Brightwater Energy", "Climate", "India", "2026-11-24", "Debt", 40, "KC", 2),
    ("Cinder Grid", "Climate", "US", "2025-10-14", "Series A", 18, "GA DS", 1),
    ("Cinder Grid", "Climate", "US", "2026-12-01", "Series B", 62, "MC GA KC", 3),
    ("Kiln Robotics", "Robotics", "US", "2025-07-28", "Series A", 14, "NG GA", 2),
    ("Kiln Robotics", "Robotics", "US", "2026-02-26", "Series B", 58, "NG GA MC HS", 3),
    ("Parallax Defense", "Defense", "US", "2025-10-01", "Series B", 60, "QH AP", 2),
    ("Parallax Defense", "Defense", "US", "2026-08-12", "Series C", 210, "AP QH MC", 4),
    ("Harrow Systems", "Defense", "UK", "2026-06-25", "Series A", 26, "QH NG", 2),
]


@st.cache_data
def load():
    r = pd.DataFrame(ROUNDS, columns=["company", "sector", "country", "date", "stage", "amount", "investors", "sources"])
    r["date"] = pd.to_datetime(r["date"])
    r["investors"] = r["investors"].str.split()
    r["lead"] = r["investors"].str[0].map(INVESTORS)
    r["n_investors"] = r["investors"].str.len()
    r = r.sort_values("date").reset_index(drop=True)
    r["next_date"] = r.groupby("company")["date"].shift(-1)

    # syndicate cohesion: earlier shared rounds per investor pair within 5 years, each weighted 1/(N_d - 1)
    coh = []
    for i, row in r.iterrows():
        if row.n_investors < 2:
            coh.append(None)
            continue
        earlier = r[(r.date < row.date) & (r.date >= row.date - pd.DateOffset(years=5))]
        c = 0.0
        for a, b in combinations(row.investors, 2):
            for _, d in earlier.iterrows():
                if a in d.investors and b in d.investors:
                    c += 1 / (d.n_investors - 1)
        coh.append(round(c, 2))
    r["cohesion"] = coh

    # co-investment graph
    G = nx.Graph()
    for k, name in INVESTORS.items():
        G.add_node(k, label=name, rounds=int(r.investors.apply(lambda x: k in x).sum()))
    for inv in r.investors:
        for a, b in combinations(inv, 2):
            w = G.get_edge_data(a, b, {"weight": 0})["weight"]
            G.add_edge(a, b, weight=w + 1)
    parts = nx.community.louvain_communities(G, weight="weight", seed=7)
    parts = sorted(parts, key=len, reverse=True)
    community = {n: i for i, p in enumerate(parts) for n in p}
    betweenness = nx.betweenness_centrality(G)
    return r, G, community, betweenness
