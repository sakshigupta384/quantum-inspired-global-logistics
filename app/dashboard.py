
import copy
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.components.theme import apply_custom_theme

from environment.logistics_network import PORTS, build_network
from environment.ships import SHIPS, CARGOS, assign_cargo
from environment.carbon_analytics import (
    calculate_fleet_analytics,
    compare_routes,
)
from intelligence.delay_prediction import (
    train_models,
    predict_shipment,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Global Logistics Intelligence",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_custom_theme()


# --------------------------------------------------
# MACHINE LEARNING MODEL
# --------------------------------------------------

@st.cache_resource
def load_ml_models():
    classifier, regressor, accuracy, mae, _ = train_models()
    return classifier, regressor, accuracy, mae


# --------------------------------------------------
# SIMULATION DATA
# --------------------------------------------------

def load_simulation():

    graph = build_network()

    ships = copy.deepcopy(SHIPS)
    cargos = copy.deepcopy(CARGOS)

    assignments = {}

    for cargo in cargos:

        for ship in ships:

            result = assign_cargo(ship, cargo, graph)

            if result:

                assignments[cargo.cargo_id] = {
                    "ship": ship.name,
                    "route": result["route"],
                    "distance": result["distance"],
                    "fuel": result["fuel"],
                    "hours": result["estimated_hours"],
                }

                break

    reports, fleet = calculate_fleet_analytics(ships)

    return graph, ships, cargos, assignments, reports, fleet


# --------------------------------------------------
# GLOBAL NETWORK MAP
# --------------------------------------------------

def create_network_map(graph, shortest_route, green_route):

    fig = go.Figure()

    edge_lons = []
    edge_lats = []

    # Draw shipping connections
    for p1, p2 in graph.edges():

        lat1, lon1 = PORTS[p1]
        lat2, lon2 = PORTS[p2]

        edge_lons.extend([lon1, lon2, None])
        edge_lats.extend([lat1, lat2, None])

    fig.add_trace(
        go.Scattergeo(
            lon=edge_lons,
            lat=edge_lats,
            mode="lines",
            line=dict(width=1, color="#456078"),
            name="Shipping connections",
            hoverinfo="skip",
        )
    )

    # Draw shortest and lowest-emission routes
    for route, color, name in [
        (shortest_route, "#2196F3", "Shortest route"),
        (green_route, "#00D4A0", "Lowest-emission route"),
    ]:

        fig.add_trace(
            go.Scattergeo(
                lon=[PORTS[p][1] for p in route],
                lat=[PORTS[p][0] for p in route],
                mode="lines+markers",
                line=dict(width=3, color=color),
                marker=dict(size=7, color=color),
                name=name,
            )
        )

    # Draw global ports
    fig.add_trace(
        go.Scattergeo(
            lon=[c[1] for c in PORTS.values()],
            lat=[c[0] for c in PORTS.values()],
            text=list(PORTS.keys()),
            mode="markers+text",
            textposition="top center",
            marker=dict(size=8, color="#00D4FF"),
            name="Global ports",
        )
    )

    fig.update_layout(
        height=550,
        margin=dict(l=0, r=0, t=30, b=0),
        paper_bgcolor="#07111F",
        font=dict(color="#EAF6FF"),
        legend=dict(
            orientation="h",
            y=-0.1,
        ),
        geo=dict(
            bgcolor="#07111F",
            projection_type="natural earth",
            showland=True,
            landcolor="#102238",
            showocean=True,
            oceancolor="#07111F",
            showcountries=True,
            countrycolor="#30465C",
            showcoastlines=True,
            coastlinecolor="#456078",
        ),
    )

    return fig


# --------------------------------------------------
# LOAD PROJECT DATA
# --------------------------------------------------

graph, ships, cargos, assignments, reports, fleet = load_simulation()

comparison = compare_routes(
    graph,
    "Singapore",
    "Rotterdam",
)

classifier, regressor, model_accuracy, model_mae = load_ml_models()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🚢 LOGISTICS CONTROL")

st.sidebar.caption(
    "QUANTUM-INSPIRED GLOBAL SHIPPING"
)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Global Network",
        "Fleet Management",
        "Green Logistics",
        "Predictive Analytics",
    ],
)

st.sidebar.divider()

st.sidebar.caption("SYSTEM STATUS: SIMULATION")
st.sidebar.caption("DATA SOURCE: SYNTHETIC")


# ==================================================
# 1. OVERVIEW
# ==================================================

if page == "Overview":

    st.title("🌍 GLOBAL LOGISTICS INTELLIGENCE")

    st.caption(
        "AI-POWERED SHIPPING AND OPTIMIZATION CONTROL CENTRE"
    )

    st.write(
        "A simulation platform for intelligent shipping, "
        "fleet analytics, green logistics and predictive intelligence."
    )

    # KPI CARDS

    st.subheader("📊 GLOBAL OPERATIONS")

    cols = st.columns(4)

    values = [
        ("GLOBAL PORTS", graph.number_of_nodes()),
        ("CONNECTIONS", graph.number_of_edges()),
        ("ACTIVE SHIPS", len(ships)),
        ("CARGO ORDERS", len(cargos)),
    ]

    for col, (label, value) in zip(cols, values):

        col.metric(label, value)

    st.divider()

    # FLEET PERFORMANCE

    st.subheader("🚢 FLEET PERFORMANCE")

    cols = st.columns(3)

    cols[0].metric(
        "Fuel Consumption",
        f"{fleet['total_fuel']:,.2f} L",
    )

    cols[1].metric(
        "CO₂ Emissions",
        f"{fleet['total_co2'] / 1000:.3f} tonnes",
    )

    cols[2].metric(
        "Estimated Fuel Cost",
        f"₹{fleet['total_cost']:,.2f}",
    )

    st.divider()

    # CARGO ASSIGNMENT

    st.subheader("📦 CARGO ASSIGNMENT")

    assigned_count = len(assignments)
    waiting_count = len(cargos) - assigned_count

    cols = st.columns(2)

    cols[0].metric(
        "Assigned Cargo",
        assigned_count,
    )

    cols[1].metric(
        "Waiting Cargo",
        waiting_count,
    )

    # Cargo table

    rows = []

    for cargo in cargos:

        assignment = assignments.get(cargo.cargo_id)

        rows.append({
            "Cargo ID": cargo.cargo_id,
            "Origin": cargo.origin,
            "Destination": cargo.destination,
            "Weight (tons)": cargo.weight_tons,
            "Status": "Assigned" if assignment else "Waiting",
            "Ship": (
                assignment["ship"]
                if assignment
                else "Not assigned"
            ),
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True,
    )

    # Assignment progress

    if cargos:

        progress = assigned_count / len(cargos)

        st.write("Cargo Assignment Progress")

        st.progress(progress)

        st.caption(
            f"{assigned_count} out of {len(cargos)} "
            "cargo orders assigned."
        )

    st.divider()

    # GLOBAL SHIPPING MAP

    st.subheader("🌍 GLOBAL SHIPPING NETWORK")

    st.caption(
        "Blue: Shortest-distance route | "
        "Green: Lowest-emission route"
    )

    overview_map = create_network_map(
        graph,
        comparison["shortest_path"],
        comparison["green_path"],
    )

    st.plotly_chart(
        overview_map,
        use_container_width=True,
        key="overview_global_map",
    )

    st.info(
        "All operational values are generated by the project "
        "simulation and are not live shipping data."
    )


# ==================================================
# 2. GLOBAL NETWORK
# ==================================================

elif page == "Global Network":

    st.title("🗺️ GLOBAL SHIPPING NETWORK")

    st.caption(
        "WORLDWIDE PORT CONNECTIVITY AND ROUTE INTELLIGENCE"
    )

    shortest = comparison["shortest_path"]
    green = comparison["green_path"]

    fig = create_network_map(
        graph,
        shortest,
        green,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    c1, c2 = st.columns(2)

    with c1:

        st.subheader("Shortest-distance route")

        st.write(" → ".join(shortest))

        st.metric(
            "Distance",
            f"{comparison['shortest']['distance']:,.2f} km",
        )

    with c2:

        st.subheader("Lowest-emission route")

        st.write(" → ".join(green))

        st.metric(
            "Distance",
            f"{comparison['green']['distance']:,.2f} km",
        )

    st.caption(
        "Port coordinates and shipping connections are simulated."
    )


# ==================================================
# 3. FLEET MANAGEMENT
# ==================================================

elif page == "Fleet Management":

    st.title("🚢 FLEET AND CARGO MANAGEMENT")

    # Ship fleet

    st.subheader("SHIP FLEET")

    ship_rows = []

    for ship in ships:

        ship_rows.append({

            "Ship ID": ship.ship_id,

            "Ship Name": ship.name,

            "Current Port": ship.current_port,

            "Capacity (tons)": ship.capacity_tons,

            "Speed (km/h)": ship.speed_kmph,

            "Status": ship.status,

            "Fuel Remaining (L)": round(
                ship.fuel_remaining_liters,
                2,
            ),

        })

    st.dataframe(
        pd.DataFrame(ship_rows),
        use_container_width=True,
        hide_index=True,
    )

    # Cargo orders

    st.subheader("CARGO ORDERS")

    cargo_rows = []

    for cargo in cargos:

        assignment = assignments.get(cargo.cargo_id)

        cargo_rows.append({

            "Cargo ID": cargo.cargo_id,

            "Origin": cargo.origin,

            "Destination": cargo.destination,

            "Weight (tons)": cargo.weight_tons,

            "Deadline (hours)": cargo.deadline_hours,

            "Status": (
                "Assigned"
                if assignment
                else "Waiting"
            ),

            "Assigned Ship": (
                assignment["ship"]
                if assignment
                else "None"
            ),

            "Estimated Time (hours)": (
                round(assignment["hours"], 2)
                if assignment
                else None
            ),

        })

    st.dataframe(
        pd.DataFrame(cargo_rows),
        use_container_width=True,
        hide_index=True,
    )

    # Fuel and emissions

    st.subheader("SHIP-WISE FUEL AND EMISSIONS")

    emission_rows = []

    for report in reports:

        emission_rows.append({

            "Ship": report["ship"],

            "Fuel Used (L)": round(
                report["fuel_used"],
                2,
            ),

            "CO₂ (kg)": round(
                report["co2_kg"],
                2,
            ),

            "Fuel Cost (₹)": round(
                report["fuel_cost"],
                2,
            ),

        })

    st.dataframe(
        pd.DataFrame(emission_rows),
        use_container_width=True,
        hide_index=True,
    )


# ==================================================
# 4. GREEN LOGISTICS
# ==================================================

elif page == "Green Logistics":

    st.title("🌱 GREEN ROUTE OPTIMIZATION")

    st.caption(
        "MULTI-OBJECTIVE ENVIRONMENTAL ROUTING ANALYSIS"
    )

    c1, c2 = st.columns(2)

    with c1:

        st.subheader("Shortest-distance route")

        st.write(
            " → ".join(comparison["shortest_path"])
        )

        st.metric(
            "Distance",
            f"{comparison['shortest']['distance']:,.2f} km",
        )

        st.metric(
            "Estimated CO₂",
            f"{comparison['shortest']['co2']:,.2f} kg",
        )

    with c2:

        st.subheader("Lowest-emission route")

        st.write(
            " → ".join(comparison["green_path"])
        )

        st.metric(
            "Distance",
            f"{comparison['green']['distance']:,.2f} km",
        )

        st.metric(
            "Estimated CO₂",
            f"{comparison['green']['co2']:,.2f} kg",
        )

    st.divider()

    st.metric(
        "Estimated CO₂ Savings",
        f"{comparison['co2_savings']:,.2f} kg",
        delta=(
            f"{comparison['savings_percent']:.2f}% reduction"
        ),
    )

    chart = pd.DataFrame({

        "Route": [
            "Shortest-distance",
            "Lowest-emission",
        ],

        "CO₂ emissions (kg)": [
            comparison["shortest"]["co2"],
            comparison["green"]["co2"],
        ],

    })

    st.subheader("EMISSION COMPARISON")

    st.bar_chart(
        chart,
        x="Route",
        y="CO₂ emissions (kg)",
    )

    st.warning(
        "Fuel multipliers are illustrative simulation assumptions, "
        "not real-world emission measurements."
    )


# ==================================================
# 5. PREDICTIVE ANALYTICS
# ==================================================

elif page == "Predictive Analytics":

    st.title("🤖 AI CARGO DELAY PREDICTION")

    st.caption(
        "RANDOM FOREST CLASSIFICATION AND REGRESSION"
    )

    st.subheader("MODEL PERFORMANCE")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Synthetic Test Accuracy",
        f"{model_accuracy * 100:.2f}%",
    )

    c2.metric(
        "Regression MAE",
        f"{model_mae:.2f} hours",
    )

    c3.metric(
        "Training Samples",
        "3,000",
    )

    st.divider()

    st.subheader("SHIPMENT INFORMATION")

    c1, c2 = st.columns(2)

    with c1:

        distance = st.number_input(
            "Distance (km)",
            min_value=500.0,
            max_value=25000.0,
            value=9307.36,
        )

        speed = st.number_input(
            "Ship Speed (km/h)",
            min_value=18.0,
            max_value=40.0,
            value=32.0,
        )

        weight = st.number_input(
            "Cargo Weight (tons)",
            min_value=500.0,
            max_value=15000.0,
            value=8500.0,
        )

        deadline = st.number_input(
            "Delivery Deadline (hours)",
            min_value=1.0,
            value=400.0,
        )

    with c2:

        weather = st.slider(
            "Weather Severity",
            min_value=0,
            max_value=5,
            value=3,
        )

        congestion = st.slider(
            "Port Congestion",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
        )

        fuel = st.slider(
            "Fuel Availability",
            min_value=0.4,
            max_value=1.0,
            value=0.9,
        )

    if st.button(
        "PREDICT SHIPMENT RISK",
        type="primary",
    ):

        result = predict_shipment(

            classifier=classifier,

            regressor=regressor,

            distance_km=distance,

            ship_speed_kmph=speed,

            cargo_weight_tons=weight,

            weather_severity=weather,

            port_congestion=congestion,

            fuel_availability=fuel,

            deadline_hours=deadline,

        )

        st.divider()

        st.subheader("PREDICTION RESULTS")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Predicted Delivery Time",
            f"{result['predicted_delivery_hours']:.2f} hours",
        )

        c2.metric(
            "Delay Probability",
            f"{result['delay_probability'] * 100:.2f}%",
        )

        c3.metric(
            "Risk Category",
            result["risk"],
        )

        if result["predicted_delay"]:

            st.error(
                "ML classifier predicts a possible delay."
            )

        else:

            st.success(
                "ML classifier predicts no delay."
            )

        if result["time_based_late"]:

            st.warning(
                "Regression estimate exceeds the delivery deadline."
            )

        else:

            st.info(
                "Regression estimate is within the delivery deadline."
            )

        st.caption(
            "Synthetic training data is used. These predictions are "
            "demonstrations, not validated operational forecasts."
        )


# --------------------------------------------------
# SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "PROJECT PROTOTYPE | SIMULATION ONLY"
)
