
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

from environment.logistics_network import build_network, PORTS
from app.components.theme import apply_custom_theme


st.set_page_config(
    page_title="AI Route Recommendation",
    page_icon="🧠",
    layout="wide"
)

apply_custom_theme()

# ==================================================
# PAGE HEADER
# ==================================================

st.title("🧠 AI-Based Dynamic Route Recommendation")

st.caption(
    "Intelligent multi-objective shipping route optimization"
)

st.info(
    "This page uses simulated route conditions and a weighted "
    "scoring model. It is not a trained AI or live shipping service."
)

# ==================================================
# SIMULATED PORT CONDITIONS
# ==================================================

CONGESTION = {
    "Shanghai": 88,
    "Singapore": 72,
    "Rotterdam": 45,
    "Los Angeles": 91,
    "New York": 65,
    "Dubai": 58,
    "Mumbai": 82,
    "Durban": 39,
    "Santos": 54,
    "Sydney": 30,
    "Tokyo": 68,
    "Busan": 75,
    "Hong Kong": 84,
    "Felixstowe": 42,
    "Cape Town": 25
}

# ==================================================
# SOURCE AND DESTINATION
# ==================================================

st.subheader("📍 Select Shipping Route")

port_names = list(PORTS.keys())

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Source Port",
        port_names,
        index=port_names.index("Singapore")
        if "Singapore" in port_names else 0
    )

with col2:
    destination = st.selectbox(
        "Destination Port",
        port_names,
        index=port_names.index("Rotterdam")
        if "Rotterdam" in port_names else min(1, len(port_names)-1)
    )

if source == destination:
    st.warning("Please select two different ports.")
    st.stop()

st.divider()

# ==================================================
# OPTIMIZATION PRIORITIES
# ==================================================

st.subheader("⚙️ Optimization Priorities")

st.caption(
    "Adjust the importance of each objective. "
    "Higher weight means greater importance."
)

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    distance_weight = st.slider(
        "Distance", 0, 100, 30
    )

with c2:
    fuel_weight = st.slider(
        "Fuel", 0, 100, 20
    )

with c3:
    carbon_weight = st.slider(
        "Carbon", 0, 100, 20
    )

with c4:
    weather_weight = st.slider(
        "Weather", 0, 100, 15
    )

with c5:
    congestion_weight = st.slider(
        "Congestion", 0, 100, 15
    )

weights = {
    "Distance": distance_weight,
    "Fuel": fuel_weight,
    "Carbon": carbon_weight,
    "Weather": weather_weight,
    "Congestion": congestion_weight
}

total_weight = sum(weights.values())

if total_weight == 0:
    st.error("Set at least one optimization weight above zero.")
    st.stop()

normalized_weights = {
    name: value / total_weight
    for name, value in weights.items()
}

st.write(f"Total priority weight: **{total_weight}**")

# ==================================================
# BUILD NETWORK
# ==================================================

st.divider()
st.subheader("🌐 Network Analysis")

try:
    # IMPORTANT: build_network returns the NetworkX graph.
    # Do not use graph.graph because that contains metadata.

    graph = build_network()

    if not isinstance(graph, nx.Graph):
        st.error(
            "build_network() did not return a NetworkX graph. "
            "Please check environment/logistics_network.py."
        )
        st.stop()

    if source not in graph or destination not in graph:
        st.error("Selected port is not present in the network.")
        st.stop()

    st.success(
        f"Network loaded successfully: "
        f"{graph.number_of_nodes()} ports and "
        f"{graph.number_of_edges()} connections."
    )

    # ==================================================
    # GENERATE CANDIDATE ROUTES
    # ==================================================

    candidates = []

    try:
        route_generator = nx.shortest_simple_paths(
            graph,
            source,
            destination,
            weight="weight"
        )

        for path in route_generator:
            candidates.append(path)

            if len(candidates) >= 8:
                break

    except (nx.NetworkXNoPath, nx.NodeNotFound):
        candidates = []

    if not candidates:
        st.error(
            "No route is available between the selected ports."
        )
        st.stop()

    # ==================================================
    # CALCULATE ROUTE METRICS
    # ==================================================

    route_records = []

    for path in candidates:

        distance = 0.0
        fuel = 0.0
        carbon = 0.0
        weather = 0.0
        congestion = 0.0

        for start, end in zip(path[:-1], path[1:]):

            edge = graph[start][end]

            edge_distance = float(
                edge.get(
                    "distance",
                    edge.get("weight", 0)
                )
            )

            distance += edge_distance

            # Illustrative fuel consumption
            edge_fuel = edge_distance * 0.30

            fuel += edge_fuel

            # Diesel emission factor
            carbon += edge_fuel * 2.68

            # Simulated weather risk
            weather += 30

            # Simulated port congestion
            congestion += (
                CONGESTION.get(start, 50)
                + CONGESTION.get(end, 50)
            ) / 2

        legs = max(len(path) - 1, 1)

        weather /= legs
        congestion /= legs

        route_records.append({
            "Route": " → ".join(path),
            "Path": path,
            "Distance": distance,
            "Fuel": fuel,
            "Carbon": carbon,
            "Weather": weather,
            "Congestion": congestion
        })

    df = pd.DataFrame(route_records)

    # ==================================================
    # NORMALIZE OBJECTIVES
    # ==================================================

    objectives = [
        "Distance",
        "Fuel",
        "Carbon",
        "Weather",
        "Congestion"
    ]

    for objective in objectives:

        maximum = df[objective].max()
        minimum = df[objective].min()

        if maximum == minimum:
            df[objective + "_Score"] = 0.0

        else:
            df[objective + "_Score"] = (
                (df[objective] - minimum)
                / (maximum - minimum)
            )

    # ==================================================
    # MULTI-OBJECTIVE SCORING
    # ==================================================

    df["Total Score"] = 0.0

    for objective in objectives:

        df["Total Score"] += (
            df[objective + "_Score"]
            * normalized_weights[objective]
        )

    # Lower score is better
    df = df.sort_values(
        "Total Score"
    ).reset_index(drop=True)

    best = df.iloc[0]

    # ==================================================
    # RECOMMENDED ROUTE
    # ==================================================

    st.divider()
    st.subheader("🏆 AI Recommended Route")

    st.success(
        "Recommended Route: " + best["Route"]
    )

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Distance",
        f"{best['Distance']:,.2f} km"
    )

    k2.metric(
        "Estimated Fuel",
        f"{best['Fuel']:,.2f} L"
    )

    k3.metric(
        "Estimated CO₂",
        f"{best['Carbon']:,.2f} kg"
    )

    k4.metric(
        "Optimization Score",
        f"{best['Total Score']:.4f}"
    )

    # ==================================================
    # ROUTE COMPARISON TABLE
    # ==================================================

    st.divider()
    st.subheader("📊 Candidate Route Comparison")

    display_df = df[
        [
            "Route",
            "Distance",
            "Fuel",
            "Carbon",
            "Weather",
            "Congestion",
            "Total Score"
        ]
    ].copy()

    st.dataframe(
        display_df.style.format({
            "Distance": "{:,.2f}",
            "Fuel": "{:,.2f}",
            "Carbon": "{:,.2f}",
            "Weather": "{:.2f}",
            "Congestion": "{:.2f}",
            "Total Score": "{:.4f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    # ==================================================
    # ROUTE SCORE CHART
    # ==================================================

    st.divider()
    st.subheader("📈 Route Optimization Scores")

    chart = go.Figure()

    chart.add_trace(
        go.Bar(
            x=df["Total Score"],
            y=[
                f"Route {i+1}"
                for i in range(len(df))
            ],
            orientation="h",
            text=df["Total Score"].round(4),
            textposition="auto"
        )
    )

    chart.update_layout(
        height=400,
        xaxis_title="Weighted Score (Lower is Better)",
        yaxis_title="Candidate Route"
    )

    st.plotly_chart(
        chart,
        use_container_width=True,
        key="ai_route_scores"
    )

    # ==================================================
    # ROUTE DETAILS
    # ==================================================

    st.divider()
    st.subheader("🛳️ Recommended Route Details")

    for index, port in enumerate(best["Path"]):

        if index == 0:
            st.write(f"🟢 START: **{port}**")

        elif index == len(best["Path"]) - 1:
            st.write(f"🏁 DESTINATION: **{port}**")

        else:
            st.write(f"🔵 STOP {index}: **{port}**")

    # ==================================================
    # EXPLAINABLE AI
    # ==================================================

    st.divider()
    st.subheader("💡 Decision Explanation")

    st.write(
        "The recommendation is selected by comparing candidate "
        "routes using normalized multi-objective scores."
    )

    st.write("**Optimization priorities:**")

    for objective, weight in normalized_weights.items():

        st.write(
            f"- {objective}: {weight * 100:.1f}%"
        )

    st.write(
        f"**Selected route score:** {best['Total Score']:.4f}"
    )

    st.caption(
        "This is a simulated weighted optimization model, "
        "not a trained reinforcement learning policy. "
        "Fuel, carbon, weather and congestion values are illustrative."
    )

except Exception as error:

    st.error(
        f"Route recommendation error: {error}"
    )

    st.exception(error)
