import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
import plotly.graph_objects as go

from visualization.global_3d import create_global_3d, PORTS
from environment.logistics_network import build_network, find_route


st.title("🌍 Global Logistics — 3D Visualization")

st.write(
    "Explore the global shipping network, select ports, "
    "and visualize optimized shipping routes on an interactive globe."
)

st.info(
    "This is a simulated logistics network. Port coordinates are "
    "geographic reference coordinates; routes are illustrative connections."
)

# --------------------------------------------------
# NETWORK OVERVIEW
# --------------------------------------------------

graph = build_network()

col1, col2, col3 = st.columns(3)

col1.metric("Global Ports", len(PORTS))
col2.metric("Shipping Connections", graph.number_of_edges())
col3.metric("Network Type", "Simulation")

st.divider()

# --------------------------------------------------
# ROUTE SELECTION
# --------------------------------------------------

st.header("1. Select Shipping Route")

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Origin Port",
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
# FIND ROUTE
# --------------------------------------------------

if source == destination:
    st.warning("Please select two different ports.")

else:

    try:
        route, distance = find_route(
            graph,
            source,
            destination,
            algorithm="dijkstra",
        )

        st.header("2. Optimized Shipping Route")

        st.success("Route calculated successfully.")

        st.markdown(" → ".join(route))

        col1, col2 = st.columns(2)

        col1.metric("Route Distance", f"{distance:,.2f} km")
        col2.metric("Number of Stops", len(route))

        # ------------------------------------------
        # 3D GLOBE
        # ------------------------------------------

        st.header("3. Interactive 3D Global Globe")

        figure = create_global_3d(route)

        st.plotly_chart(
            figure,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True,
            },
        )

        # ------------------------------------------
        # ROUTE DETAILS
        # ------------------------------------------

        st.header("4. Route Details")

        for index, port in enumerate(route):

            if index == 0:
                status = "Starting Port"
            elif index == len(route) - 1:
                status = "Destination"
            else:
                status = "Transit Port"

            st.write(f"**{index + 1}. {port}** — {status}")

        # ------------------------------------------
        # NETWORK INFORMATION
        # ------------------------------------------

        st.divider()

        st.header("5. Network Information")

        st.write(
            "The globe displays all simulated ports and their "
            "connections. The selected Dijkstra route is highlighted "
            "in green."
        )

        st.caption(
            "Note: This page uses the classical Dijkstra algorithm "
            "for route selection. The MPS optimizer is available "
            "on the separate Multi-Objective Optimizer page."
        )

    except Exception as error:
        st.error(f"Unable to calculate route: {error}")
