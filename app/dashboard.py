import copy
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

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


st.set_page_config(
    page_title="Global Logistics Intelligence",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def load_ml_models():
    classifier, regressor, accuracy, mae, _ = train_models()
    return classifier, regressor, accuracy, mae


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


def create_network_map(graph, shortest_route, green_route):
    fig = go.Figure()

    # Draw all shipping connections.
    edge_lons = []
    edge_lats = []

    for port1, port2 in graph.edges():
        lat1, lon1 = PORTS[port1]
        lat2, lon2 = PORTS[port2]

        edge_lons.extend([lon1, lon2, None])
        edge_lats.extend([lat1, lat2, None])

    fig.add_trace(go.Scattergeo(
        lon=edge_lons,
        lat=edge_lats,
        mode="lines",
        line=dict(width=1, color="#78909C"),
        name="Shipping connections",
        hoverinfo="skip",
    ))

    # Highlight shortest route.
    short_lons = [PORTS[p][1] for p in shortest_route]
    short_lats = [PORTS[p][0] for p in shortest_route]

    fig.add_trace(go.Scattergeo(
        lon=short_lons,
        lat=short_lats,
        mode="lines+markers",
        line=dict(width=3, color="#2196F3"),
        marker=dict(size=7),
        name="Shortest route",
    ))

    # Highlight lowest-emission route.
    green_lons = [PORTS[p][1] for p in green_route]
    green_lats = [PORTS[p][0] for p in green_route]

    fig.add_trace(go.Scattergeo(
        lon=green_lons,
        lat=green_lats,
        mode="lines+markers",
        line=dict(width=3, color="#00A86B"),
        marker=dict(size=7),
        name="Lowest-emission route",
    ))

    # Draw port locations.
    fig.add_trace(go.Scattergeo(
        lon=[coords[1] for coords in PORTS.values()],
        lat=[coords[0] for coords in PORTS.values()],
        text=list(PORTS.keys()),
        mode="markers+text",
        textposition="top center",
        marker=dict(size=8, color="#FFB74D"),
        name="Global ports",
    ))

    fig.update_layout(
        height=550,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", y=-0.1),
        geo=dict(
            projection_type="natural earth",
            showland=True,
            landcolor="#E8EDEB",
            showocean=True,
            oceancolor="#DCEAF5",
            showcountries=True,
            countrycolor="#FFFFFF",
            showcoastlines=True,
        ),
    )

    return fig


# Load application data.
graph, ships, cargos, assignments, reports, fleet = load_simulation()
comparison = compare_routes(graph, "Singapore", "Rotterdam")

classifier, regressor, model_accuracy, model_mae = load_ml_models()


# Sidebar navigation.
st.sidebar.title("🚢 Logistics Control")
st.sidebar.caption("Intelligent Global Shipping Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Global Network",
        "Fleet Management",
        "Green Logistics",
        "Predictive Analytics",
    ],
)

st.sidebar.divider()
st.sidebar.caption("Simulation environment")
st.sidebar.caption("Data: Synthetic / illustrative")


# ---------------- OVERVIEW ----------------

if page == "Overview":
    st.title("🌍 Global Logistics Intelligence")
    st.write(
        "A simulation-based platform for intelligent shipping, "
        "fleet analytics, environmental optimization and ML predictions."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Global Ports", graph.number_of_nodes())
    col2.metric("Shipping Connections", graph.number_of_edges())
    col3.metric("Ships", len(ships))
    col4.metric("Cargo Orders", len(cargos))

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Fleet Fuel Consumption",
        f"{fleet['total_fuel']:,.2f} L"
    )

    col2.metric(
        "Fleet CO₂ Emissions",
        f"{fleet['total_co2'] / 1000:.3f} tonnes"
    )

    col3.metric(
        "Estimated Fuel Cost",
        f"₹{fleet['total_cost']:,.2f}"
    )

    st.subheader("Cargo Assignment Summary")

    assigned_count = len(assignments)
    waiting_count = len(cargos) - assigned_count

    col1, col2 = st.columns(2)
    col1.metric("Assigned Cargo", assigned_count)
    col2.metric("Waiting Cargo", waiting_count)

    cargo_rows = []

    for cargo in cargos:
        assignment = assignments.get(cargo.cargo_id)

        cargo_rows.append({
            "Cargo ID": cargo.cargo_id,
            "Origin": cargo.origin,
            "Destination": cargo.destination,
            "Weight (tons)": cargo.weight_tons,
            "Status": "Assigned" if assignment else "Waiting",
            "Ship": assignment["ship"] if assignment else "Not assigned",
        })

    st.dataframe(
        pd.DataFrame(cargo_rows),
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "All displayed operational values are generated by the "
        "project simulation and are not live shipping data."
    )


# ---------------- GLOBAL NETWORK ----------------

elif page == "Global Network":
    st.title("🗺️ Global Shipping Network")
    st.write("Explore simulated ports and shipping connections.")

    shortest = comparison["shortest_path"]
    green = comparison["green_path"]

    fig = create_network_map(graph, shortest, green)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Shortest-distance route")
        st.write(" → ".join(shortest))
        st.metric(
            "Distance",
            f"{comparison['shortest']['distance']:,.2f} km"
        )

    with col2:
        st.subheader("Lowest-emission route")
        st.write(" → ".join(green))
        st.metric(
            "Distance",
            f"{comparison['green']['distance']:,.2f} km"
        )

    st.caption(
        "Port coordinates are illustrative network locations. "
        "Connections are simulated shipping links."
    )


# ---------------- FLEET MANAGEMENT ----------------

elif page == "Fleet Management":
    st.title("🚢 Fleet and Cargo Management")

    ship_rows = []

    for ship in ships:
        ship_rows.append({
            "Ship ID": ship.ship_id,
            "Ship Name": ship.name,
            "Current Port": ship.current_port,
            "Capacity (tons)": ship.capacity_tons,
            "Speed (km/h)": ship.speed_kmph,
            "Status": ship.status,
            "Fuel Remaining (L)": round(ship.fuel_remaining_liters, 2),
        })

    st.subheader("Ship Fleet")
    st.dataframe(
        pd.DataFrame(ship_rows),
        use_container_width=True,
        hide_index=True,
    )

    cargo_rows = []

    for cargo in cargos:
        assignment = assignments.get(cargo.cargo_id)

        cargo_rows.append({
            "Cargo ID": cargo.cargo_id,
            "Origin": cargo.origin,
            "Destination": cargo.destination,
            "Weight (tons)": cargo.weight_tons,
            "Deadline (hours)": cargo.deadline_hours,
            "Status": "Assigned" if assignment else "Waiting",
            "Assigned Ship": assignment["ship"] if assignment else "None",
            "Estimated Time (hours)": (
                round(assignment["hours"], 2) if assignment else None
            ),
        })

    st.subheader("Cargo Orders")
    st.dataframe(
        pd.DataFrame(cargo_rows),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Ship-wise Fuel and Emissions")

    emission_rows = []

    for report in reports:
        emission_rows.append({
            "Ship": report["ship"],
            "Fuel Used (L)": round(report["fuel_used"], 2),
            "CO₂ (kg)": round(report["co2_kg"], 2),
            "Fuel Cost (₹)": round(report["fuel_cost"], 2),
        })

    st.dataframe(
        pd.DataFrame(emission_rows),
        use_container_width=True,
        hide_index=True,
    )


# ---------------- GREEN LOGISTICS ----------------

elif page == "Green Logistics":
    st.title("🌱 Green Route Optimization")
    st.write(
        "Compare minimum-distance routing with "
        "minimum estimated-emission routing."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Shortest-distance route")
        st.write(" → ".join(comparison["shortest_path"]))
        st.metric(
            "Distance",
            f"{comparison['shortest']['distance']:,.2f} km"
        )
        st.metric(
            "Estimated CO₂",
            f"{comparison['shortest']['co2']:,.2f} kg"
        )

    with col2:
        st.subheader("Lowest-emission route")
        st.write(" → ".join(comparison["green_path"]))
        st.metric(
            "Distance",
            f"{comparison['green']['distance']:,.2f} km"
        )
        st.metric(
            "Estimated CO₂",
            f"{comparison['green']['co2']:,.2f} kg"
        )

    st.divider()

    st.metric(
        "Estimated CO₂ Savings",
        f"{comparison['co2_savings']:,.2f} kg",
        delta=f"{comparison['savings_percent']:.2f}% reduction",
    )

    chart_data = pd.DataFrame({
        "Route": ["Shortest-distance", "Lowest-emission"],
        "CO₂ emissions (kg)": [
            comparison["shortest"]["co2"],
            comparison["green"]["co2"],
        ],
    })

    st.subheader("Emission Comparison")
    st.bar_chart(
        chart_data,
        x="Route",
        y="CO₂ emissions (kg)",
    )

    st.warning(
        "The route optimizer uses illustrative corridor fuel multipliers. "
        "The emissions comparison is a simulation, not a real-world estimate."
    )


# ---------------- PREDICTIVE ANALYTICS ----------------

elif page == "Predictive Analytics":
    st.title("🤖 AI Cargo Delay Prediction")
    st.write(
        "Estimate delivery time and shipment delay risk using "
        "a Random Forest machine-learning prototype."
    )

    st.subheader("Model Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric("Synthetic Test Accuracy", f"{model_accuracy * 100:.2f}%")
    col2.metric("Regression MAE", f"{model_mae:.2f} hours")
    col3.metric("Training Samples", "3,000")

    st.divider()
    st.subheader("Enter Shipment Information")

    col1, col2 = st.columns(2)

    with col1:
        distance = st.number_input(
            "Distance (km)", min_value=500.0,
            max_value=25000.0, value=9307.36
        )

        speed = st.number_input(
            "Ship Speed (km/h)", min_value=18.0,
            max_value=40.0, value=32.0
        )

        weight = st.number_input(
            "Cargo Weight (tons)", min_value=500.0,
            max_value=15000.0, value=8500.0
        )

        deadline = st.number_input(
            "Delivery Deadline (hours)",
            min_value=1.0, value=400.0
        )

    with col2:
        weather = st.slider(
            "Weather Severity (0 = clear, 5 = severe)",
            min_value=0, max_value=5, value=3
        )

        congestion = st.slider(
            "Port Congestion",
            min_value=0.0, max_value=1.0, value=0.7
        )

        fuel = st.slider(
            "Fuel Availability",
            min_value=0.4, max_value=1.0, value=0.9
        )

    if st.button("Predict Shipment Risk", type="primary"):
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
        st.subheader("Prediction Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Predicted Delivery Time",
            f"{result['predicted_delivery_hours']:.2f} hours"
        )

        col2.metric(
            "Delay Probability",
            f"{result['delay_probability'] * 100:.2f}%"
        )

        col3.metric("Risk Category", result["risk"])

        if result["predicted_delay"]:
            st.error("ML classifier predicts a possible delay.")
        else:
            st.success("ML classifier predicts no delay.")

        if result["time_based_late"]:
            st.warning(
                "The regression delivery-time estimate exceeds the deadline."
            )
        else:
            st.info(
                "The regression delivery-time estimate is within the deadline."
            )

        st.caption(
            "Classifier probability and regression estimate are separate "
            "model outputs. Training data is synthetic; predictions are "
            "demonstrations, not validated operational forecasts."
        )


st.sidebar.divider()
st.sidebar.caption("Project prototype | Simulation only")

