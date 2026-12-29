import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from environment.logistics_network import build_network, find_route
from environment.disruptions import simulate_disruptions
from visualization.global_3d import PORTS, ROUTES


st.set_page_config(
    page_title="Weather & Disaster Simulation",
    page_icon="🌪️",
    layout="wide"
)

st.title("🌪️ Weather & Disaster Simulation")
st.write(
    "Simulate severe weather and shipping route closures "
    "and observe how the logistics network responds."
)

st.info(
    "This module uses simulated weather multipliers and port-route "
    "disruptions. It does not use live weather information."
)

# --------------------------------------------------
# SCENARIO SELECTION
# --------------------------------------------------

scenario = st.selectbox(
    "Select a disaster scenario",
    [
        "Normal Conditions",
        "Severe Storm: Singapore - Mumbai",
        "Route Closure: Dubai - Rotterdam",
        "Combined Storm + Route Closure"
    ]
)

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Origin Port",
        list(PORTS.keys()),
        index=list(PORTS.keys()).index("Singapore")
    )

with col2:
    destination = st.selectbox(
        "Destination Port",
        list(PORTS.keys()),
        index=list(PORTS.keys()).index("Rotterdam")
    )

# --------------------------------------------------
# APPLY DISRUPTIONS
# --------------------------------------------------

weather_conditions = {}
closed_routes = []

if scenario == "Severe Storm: Singapore - Mumbai":
    weather_conditions = {
        ("Singapore", "Mumbai"): 2.5
    }

elif scenario == "Route Closure: Dubai - Rotterdam":
    closed_routes = [
        ("Dubai", "Rotterdam")
    ]

elif scenario == "Combined Storm + Route Closure":
    weather_conditions = {
        ("Singapore", "Mumbai"): 2.5
    }
    closed_routes = [
        ("Dubai", "Rotterdam")
    ]

# --------------------------------------------------
# BUILD NETWORKS
# --------------------------------------------------

original_graph = build_network()

disrupted_graph = simulate_disruptions(
    original_graph,
    weather_conditions=weather_conditions,
    closed_routes=closed_routes
)

# --------------------------------------------------
# CALCULATE ROUTES
# --------------------------------------------------

try:
    normal_route, normal_distance = find_route(
        original_graph,
        source,
        destination
    )

    disrupted_route, disrupted_distance = find_route(
        disrupted_graph,
        source,
        destination
    )

except Exception as error:
    st.error(f"Route calculation failed: {error}")
    st.stop()

if not disrupted_route:
    st.error("No alternative route is available for this scenario.")
    st.stop()

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

st.divider()
st.subheader("📊 Route Impact Analysis")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Normal Route Distance",
    f"{normal_distance:,.2f} km"
)

c2.metric(
    "Disrupted Route Distance",
    f"{disrupted_distance:,.2f} km"
)

extra_distance = disrupted_distance - normal_distance

c3.metric(
    "Additional Distance",
    f"{extra_distance:,.2f} km",
    delta=f"{extra_distance:,.2f} km"
)

st.subheader("🚢 Route Comparison")

comparison = pd.DataFrame([
    {
        "Condition": "Normal",
        "Route": " → ".join(normal_route),
        "Distance (km)": round(normal_distance, 2)
    },
    {
        "Condition": "Disrupted",
        "Route": " → ".join(disrupted_route),
        "Distance (km)": round(disrupted_distance, 2)
    }
])

st.dataframe(comparison, use_container_width=True, hide_index=True)

st.write("**Recommended alternative route:**")
st.success(" → ".join(disrupted_route))

# --------------------------------------------------
# GLOBAL NETWORK VISUALIZATION
# --------------------------------------------------

st.divider()
st.subheader("🌍 Global Disaster Impact Map")

fig = go.Figure()

# Draw normal shipping connections
for route in ROUTES:
    start, end = route

    if start not in PORTS or end not in PORTS:
        continue

    lat1, lon1 = PORTS[start]
    lat2, lon2 = PORTS[end]

    is_weather_affected = (start, end) in weather_conditions or (
        end, start
    ) in weather_conditions

    is_closed = (start, end) in closed_routes or (
        end, start
    ) in closed_routes

    if is_closed:
        color = "red"
        dash = "dash"
        width = 2
    elif is_weather_affected:
        color = "orange"
        dash = "dot"
        width = 3
    else:
        color = "rgba(150,150,150,0.35)"
        dash = "solid"
        width = 1

    fig.add_trace(go.Scattergeo(
        lon=[lon1, lon2],
        lat=[lat1, lat2],
        mode="lines",
        line=dict(color=color, width=width, dash=dash),
        hoverinfo="text",
        text=f"{start} → {end}",
        showlegend=False
    ))

# Highlight recommended route
for i in range(len(disrupted_route) - 1):
    start = disrupted_route[i]
    end = disrupted_route[i + 1]

    lat1, lon1 = PORTS[start]
    lat2, lon2 = PORTS[end]

    fig.add_trace(go.Scattergeo(
        lon=[lon1, lon2],
        lat=[lat1, lat2],
        mode="lines",
        line=dict(color="#00CC66", width=4),
        hoverinfo="text",
        text=f"Recommended: {start} → {end}",
        showlegend=False
    ))

# Display ports
fig.add_trace(go.Scattergeo(
    lon=[coordinates[1] for coordinates in PORTS.values()],
    lat=[coordinates[0] for coordinates in PORTS.values()],
    text=list(PORTS.keys()),
    mode="markers+text",
    textposition="top center",
    marker=dict(size=7, color="royalblue"),
    name="Global Ports"
))

fig.update_layout(
    height=650,
    margin=dict(l=0, r=0, t=20, b=0),
    geo=dict(
        projection_type="orthographic",
        showland=True,
        landcolor="rgb(35,45,55)",
        showocean=True,
        oceancolor="rgb(10,25,45)",
        showcountries=True,
        countrycolor="gray",
        showcoastlines=True
    ),
    legend=dict(orientation="h")
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# DISRUPTION DETAILS
# --------------------------------------------------

st.subheader("⚠️ Active Disruptions")

if weather_conditions:
    st.warning(
        "Severe weather detected on Singapore - Mumbai. "
        "Shipping cost on this connection is increased."
    )

if closed_routes:
    st.error("Dubai - Rotterdam shipping connection is closed.")

if not weather_conditions and not closed_routes:
    st.success("No active disruptions. The network is operating normally.")

st.caption(
    "Green = recommended route | Orange = weather affected | "
    "Red = closed route | Grey = normal connection"
)
