import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
import plotly.graph_objects as go

from visualization.ship_animation import create_ship_animation
from visualization.global_3d import PORTS
from environment.logistics_network import build_network, find_route


st.title("🚢 Animated Global Ship Tracking")

st.write(
    "Simulate vessel movement across the global logistics network "
    "with interactive route visualization and journey progress."
)

st.info(
    "This is a simulated ship-tracking demonstration. "
    "It does not use live GPS or real vessel positions."
)

# --------------------------------------------------
# NETWORK OVERVIEW
# --------------------------------------------------

graph = build_network()

col1, col2, col3 = st.columns(3)

col1.metric("Global Ports", len(PORTS))
col2.metric("Shipping Connections", graph.number_of_edges())
col3.metric("Tracking Mode", "Simulation")

st.divider()

# --------------------------------------------------
# ROUTE SELECTION
# --------------------------------------------------

st.header("1. Select Ship Journey")

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Starting Port",
        list(PORTS.keys()),
        index=list(PORTS.keys()).index("Singapore"),
    )

with col2:
    destination = st.selectbox(
        "Destination Port",
        list(PORTS.keys()),
        index=list(PORTS.keys()).index("Rotterdam"),
    )

# --------------------------------------------------
# SIMULATION
# --------------------------------------------------

if source == destination:

    st.warning("Select two different ports.")

else:

    try:

        route, distance = find_route(
            graph,
            source,
            destination,
            algorithm="dijkstra",
        )

        st.header("2. Ship Journey Information")

        col1, col2, col3 = st.columns(3)

        col1.metric("Route Distance", f"{distance:,.2f} km")
        col2.metric("Number of Ports", len(route))
        col3.metric("Transit Stops", len(route) - 2)

        st.markdown(" → ".join(route))

        # ------------------------------------------
        # SHIP ANIMATION
        # ------------------------------------------

        st.divider()

        st.header("3. Animated Ship Movement")

        st.caption(
            "Press Play to simulate vessel movement. "
            "Use the timeline slider to inspect journey progress."
        )

        animation = create_ship_animation(route)

        st.plotly_chart(
            animation,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True,
            },
        )

        # ------------------------------------------
        # JOURNEY STAGES
        # ------------------------------------------

        st.header("4. Journey Stages")

        for index, port in enumerate(route):

            if index == 0:
                stage = "Departure"
            elif index == len(route) - 1:
                stage = "Arrival"
            else:
                stage = "Transit"

            st.write(
                f"**Stage {index + 1}: {port}** — {stage}"
            )

        # ------------------------------------------
        # JOURNEY PROGRESS
        # ------------------------------------------

        st.divider()

        st.header("5. Journey Progress Example")

        progress = st.slider(
            "Manually inspect simulated journey progress",
            min_value=0,
            max_value=100,
            value=0,
            step=5,
        )

        st.progress(progress / 100)

        completed_distance = distance * progress / 100
        remaining_distance = distance - completed_distance

        col1, col2 = st.columns(2)

        col1.metric(
            "Simulated Distance Covered",
            f"{completed_distance:,.2f} km",
        )

        col2.metric(
            "Simulated Distance Remaining",
            f"{remaining_distance:,.2f} km",
        )

        st.caption(
            "The progress slider is a demonstration control. "
            "It does not represent actual vessel telemetry."
        )

    except Exception as error:

        st.error(f"Ship tracking error: {error}")


st.divider()

st.caption(
    "Quantum-Inspired Global Logistics | "
    "Animated Ship Tracking | Simulation Prototype"
)
