
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from app.components.theme import apply_custom_theme

st.set_page_config(
    page_title="Port Congestion Analytics",
    page_icon="🚢",
    layout="wide"
)

apply_custom_theme()

# --------------------------------------------------
# PORT CONGESTION DATA
# Illustrative simulation data, not live port data
# --------------------------------------------------

PORT_DATA = {
    "Shanghai": (31.2304, 121.4737, 88),
    "Singapore": (1.3521, 103.8198, 72),
    "Rotterdam": (51.9244, 4.4777, 45),
    "Los Angeles": (33.7405, -118.2720, 91),
    "New York": (40.7128, -74.0060, 65),
    "Dubai": (25.2048, 55.2708, 58),
    "Mumbai": (18.9388, 72.8354, 82),
    "Durban": (-29.8587, 31.0218, 39),
    "Santos": (-23.9608, -46.3336, 54),
    "Sydney": (-33.8688, 151.2093, 30),
    "Tokyo": (35.6762, 139.6503, 68),
    "Busan": (35.1796, 129.0756, 75),
    "Hong Kong": (22.3193, 114.1694, 84),
    "Felixstowe": (51.9540, 1.3510, 42),
    "Cape Town": (-33.9249, 18.4241, 25),
}

# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("🚢 Port Congestion Intelligence")
st.caption(
    "Simulated global port congestion monitoring and analytics"
)

st.info(
    "This page uses illustrative congestion values for demonstration. "
    "It does not display live port traffic."
)

# --------------------------------------------------
# CREATE DATAFRAME
# --------------------------------------------------

rows = []

for port, values in PORT_DATA.items():
    latitude, longitude, congestion = values

    if congestion >= 75:
        status = "HIGH"
    elif congestion >= 45:
        status = "MEDIUM"
    else:
        status = "LOW"

    rows.append({
        "Port": port,
        "Latitude": latitude,
        "Longitude": longitude,
        "Congestion": congestion,
        "Status": status
    })

df = pd.DataFrame(rows)

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

high_count = len(df[df["Status"] == "HIGH"])
medium_count = len(df[df["Status"] == "MEDIUM"])
low_count = len(df[df["Status"] == "LOW"])
average_congestion = df["Congestion"].mean()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Ports", len(df))
c2.metric("High Congestion", high_count)
c3.metric("Medium Congestion", medium_count)
c4.metric("Average Congestion", f"{average_congestion:.1f}%")

st.divider()

# --------------------------------------------------
# GLOBAL CONGESTION HEATMAP
# --------------------------------------------------

st.subheader("🌍 Global Port Congestion Map")

fig = go.Figure()

fig.add_trace(go.Scattergeo(
    lon=df["Longitude"],
    lat=df["Latitude"],
    text=df["Port"],
    mode="markers+text",
    textposition="top center",
    marker=dict(
        size=df["Congestion"] / 3 + 8,
        color=df["Congestion"],
        colorscale=[
            [0.0, "#00D084"],
            [0.5, "#FFC857"],
            [1.0, "#FF3B5C"]
        ],
        cmin=0,
        cmax=100,
        colorbar=dict(
            title="Congestion %"
        ),
        line=dict(
            color="white",
            width=0.7
        ),
        opacity=0.9
    ),
    hovertemplate=(
        "<b>%{text}</b><br>"
        "Congestion: %{marker.color}%"
        "<extra></extra>"
    )
))

fig.update_layout(
    height=600,
    margin=dict(l=0, r=0, t=20, b=0),
    paper_bgcolor="#07111F",
    geo=dict(
        projection_type="natural earth",
        bgcolor="#07111F",
        showland=True,
        landcolor="#14283D",
        showocean=True,
        oceancolor="#07111F",
        showcountries=True,
        countrycolor="#35506A",
        showcoastlines=True,
        coastlinecolor="#35506A"
    )
)

st.plotly_chart(
    fig,
    use_container_width=True,
    key="port_congestion_map"
)

st.divider()

# --------------------------------------------------
# PORT CONGESTION BAR CHART
# --------------------------------------------------

st.subheader("📊 Port-wise Congestion Analysis")

sorted_df = df.sort_values(
    by="Congestion",
    ascending=True
)

bar_fig = go.Figure()

bar_fig.add_trace(go.Bar(
    x=sorted_df["Congestion"],
    y=sorted_df["Port"],
    orientation="h",
    marker=dict(
        color=sorted_df["Congestion"],
        colorscale=[
            [0.0, "#00D084"],
            [0.5, "#FFC857"],
            [1.0, "#FF3B5C"]
        ],
        cmin=0,
        cmax=100
    ),
    text=sorted_df["Congestion"].astype(str) + "%",
    textposition="outside"
))

bar_fig.update_layout(
    height=550,
    xaxis_title="Congestion Level (%)",
    yaxis_title="Port",
    xaxis=dict(range=[0, 115]),
    paper_bgcolor="#07111F",
    plot_bgcolor="#07111F",
    font=dict(color="#EAF6FF"),
    margin=dict(l=10, r=40, t=20, b=20)
)

st.plotly_chart(
    bar_fig,
    use_container_width=True,
    key="port_congestion_bar"
)

# --------------------------------------------------
# PORT STATUS TABLE
# --------------------------------------------------

st.subheader("📋 Port Status Report")

st.dataframe(
    df[["Port", "Congestion", "Status"]].sort_values(
        by="Congestion",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# AUTOMATED INSIGHT
# --------------------------------------------------

highest_port = df.loc[df["Congestion"].idxmax()]
lowest_port = df.loc[df["Congestion"].idxmin()]

st.subheader("🧠 Logistics Intelligence")

st.warning(
    f"Highest congestion: {highest_port['Port']} "
    f"({highest_port['Congestion']}%)."
)

st.success(
    f"Lowest congestion: {lowest_port['Port']} "
    f"({lowest_port['Congestion']}%)."
)

st.caption(
    "Congestion values are simulated demonstration data, "
    "not measurements from real port authorities."
)
