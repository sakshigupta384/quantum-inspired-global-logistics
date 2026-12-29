import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st
import pandas as pd

from agents.tensor_network.multi_objective_optimizer import optimize_routes


st.set_page_config(
    page_title="Multi-Objective Route Optimizer",
    page_icon="🌱",
    layout="wide",
)

st.title("🌱 Multi-Objective Quantum-Inspired Optimizer")

st.write(
    "Optimize global shipping routes using five objectives: "
    "distance, fuel, carbon emissions, weather and congestion."
)

st.info(
    "Simulation environment: fuel, weather and congestion values "
    "are synthetic assumptions, not live shipping measurements."
)

# --------------------------------------------------
# OBJECTIVE PRIORITIES
# --------------------------------------------------

st.header("1. Set Optimization Priorities")

st.caption(
    "Adjust each objective from 0% to 100%. "
    "You can change priorities in increments of 5%."
)

col1, col2 = st.columns(2)

with col1:
    distance_weight = st.slider(
        "Distance Priority (%)",
        min_value=0,
        max_value=100,
        value=30,
        step=5,
    )

    fuel_weight = st.slider(
        "Fuel Priority (%)",
        min_value=0,
        max_value=100,
        value=20,
        step=5,
    )

    carbon_weight = st.slider(
        "Carbon Emission Priority (%)",
        min_value=0,
        max_value=100,
        value=20,
        step=5,
    )

with col2:
    weather_weight = st.slider(
        "Weather Risk Priority (%)",
        min_value=0,
        max_value=100,
        value=15,
        step=5,
    )

    congestion_weight = st.slider(
        "Port Congestion Priority (%)",
        min_value=0,
        max_value=100,
        value=15,
        step=5,
    )

# --------------------------------------------------
# OBJECTIVE WEIGHTS
# --------------------------------------------------

weights = {
    "distance": distance_weight,
    "fuel": fuel_weight,
    "carbon": carbon_weight,
    "weather": weather_weight,
    "congestion": congestion_weight,
}

total_weight = sum(weights.values())

st.divider()

col1, col2 = st.columns(2)

col1.metric("Total Selected Weight", f"{total_weight}%")

if total_weight == 0:
    st.error(
        "Please assign a positive priority to at least one objective."
    )
    st.stop()

normalized_weights = {
    key: value / total_weight
    for key, value in weights.items()
}

st.subheader("2. Normalized Optimization Priorities")

weight_df = pd.DataFrame({
    "Objective": list(normalized_weights.keys()),
    "Weight (%)": [
        value * 100 for value in normalized_weights.values()
    ],
})

st.bar_chart(
    weight_df,
    x="Objective",
    y="Weight (%)",
)

if total_weight != 100:
    st.warning(
        f"Your total is {total_weight}%. The optimizer will "
        "automatically normalize all selected weights to 100%."
    )
else:
    st.success("Your objective priorities total 100%.")

# --------------------------------------------------
# ROUTE SELECTION
# --------------------------------------------------

st.divider()
st.header("3. Select Shipping Route")

col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Origin Port",
        ["Singapore", "Mumbai", "Shanghai", "Dubai"],
    )

with col2:
    destination = st.selectbox(
        "Destination Port",
        ["Rotterdam", "New York", "Los Angeles", "Tokyo"],
    )

# --------------------------------------------------
# OPTIMIZATION
# --------------------------------------------------

st.divider()

if st.button(
    "🚀 Run Multi-Objective Optimization",
    type="primary",
    use_container_width=True,
):

    if source == destination:
        st.error("Origin and destination must be different.")

    else:
        with st.spinner("Evaluating candidate shipping routes..."):

            try:
                result = optimize_routes(
                    source=source,
                    destination=destination,
                    weights=weights,
                )

                best = result["best"]
                classical = result["classical_metrics"]
                mps = best["metrics"]

                st.success("Optimization completed successfully!")

                # ------------------------------------------
                # SELECTED ROUTE
                # ------------------------------------------

                st.header("4. MPS Selected Route")

                st.markdown(
                    " → ".join(best["route"])
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "MPS Reward Score",
                    f"{best['score']:.6f}",
                )

                col2.metric(
                    "Route Distance",
                    f"{mps['distance']:,.2f} km",
                )

                col3.metric(
                    "Candidate Routes",
                    result["candidate_count"],
                )

                # ------------------------------------------
                # ROUTE METRICS
                # ------------------------------------------

                st.header("5. Classical vs MPS Comparison")

                comparison_df = pd.DataFrame({
                    "Objective": [
                        "Distance (km)",
                        "Fuel (L)",
                        "CO2 (kg)",
                        "Weather Risk",
                        "Port Congestion",
                    ],
                    "Classical Dijkstra": [
                        classical["distance"],
                        classical["fuel"],
                        classical["carbon"],
                        classical["weather"],
                        classical["congestion"],
                    ],
                    "MPS Selected Route": [
                        mps["distance"],
                        mps["fuel"],
                        mps["carbon"],
                        mps["weather"],
                        mps["congestion"],
                    ],
                })

                st.dataframe(
                    comparison_df,
                    use_container_width=True,
                    hide_index=True,
                )

                # ------------------------------------------
                # PERFORMANCE
                # ------------------------------------------

                st.header("6. Tensor Network Performance")

                dense_parameters = result["tensor"].size

                mps_parameters = (
                    result["optimizer"].parameter_count()
                )

                reduction = (
                    1 - mps_parameters / dense_parameters
                ) * 100

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Dense Parameters",
                    f"{dense_parameters:,}",
                )

                col2.metric(
                    "MPS Parameters",
                    f"{mps_parameters:,}",
                )

                col3.metric(
                    "Parameter Reduction",
                    f"{reduction:.2f}%",
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Classical Dijkstra Time",
                    f"{result['classical_time'] * 1000:.4f} ms",
                )

                col2.metric(
                    "MPS Fitting + Scoring Time",
                    f"{result['mps_time'] * 1000:.4f} ms",
                )

                # ------------------------------------------
                # INTERPRETATION
                # ------------------------------------------

                st.header("7. Optimization Analysis")

                if best["route"] == result["classical_route"]:
                    st.info(
                        "MPS and Classical Dijkstra selected "
                        "the same route for the current priorities."
                    )
                else:
                    st.success(
                        "MPS selected a different route from "
                        "the shortest-distance classical baseline."
                    )

                st.write(
                    f"The selected route received an MPS reward "
                    f"of {best['score']:.4f} based on the "
                    "normalized objective priorities."
                )

                st.warning(
                    "This is a synthetic candidate-route scoring "
                    "prototype. It does not yet demonstrate a trained "
                    "reinforcement-learning policy or proven real-world "
                    "performance improvement."
                )

            except Exception as error:
                st.error(f"Optimization failed: {error}")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Quantum-Inspired Global Logistics Optimization | "
    "MPS Tensor Network | Simulation Prototype"
)
