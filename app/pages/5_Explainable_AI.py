import streamlit as st
import pandas as pd

from agents.tensor_network.multi_objective_optimizer import optimize_routes
from intelligence.explainable_ai import explain_route_decision
from visualization.global_3d import PORTS


st.set_page_config(
    page_title="Explainable AI",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Explainable AI - Logistics Route Decisions")

st.write(
    "Understand why the quantum-inspired MPS optimizer "
    "selects a particular shipping route."
)

st.info(
    "Explanations are generated from the implemented synthetic "
    "MPS route-scoring model."
)

# Route selection
col1, col2 = st.columns(2)

with col1:
    source = st.selectbox(
        "Origin",
        list(PORTS.keys()),
        index=list(PORTS.keys()).index("Singapore")
    )

with col2:
    destination = st.selectbox(
        "Destination",
        list(PORTS.keys()),
        index=list(PORTS.keys()).index("Rotterdam")
    )

st.subheader("Optimization Priorities")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    distance = st.slider("Distance %", 0, 100, 30, 5)

with col2:
    fuel = st.slider("Fuel %", 0, 100, 20, 5)

with col3:
    carbon = st.slider("Carbon %", 0, 100, 20, 5)

with col4:
    weather = st.slider("Weather %", 0, 100, 15, 5)

with col5:
    congestion = st.slider("Congestion %", 0, 100, 15, 5)

total = distance + fuel + carbon + weather + congestion

st.write(f"**Total priority weight: {total}%**")

if total == 0:
    st.error("At least one objective must have a non-zero weight.")
    st.stop()

weights = {
    "distance": distance / total,
    "fuel": fuel / total,
    "carbon": carbon / total,
    "weather": weather / total,
    "congestion": congestion / total
}

if st.button("🧠 Explain Route Decision", type="primary"):

    if source == destination:
        st.error("Please select two different ports.")
        st.stop()

    with st.spinner("Analyzing candidate routes..."):

        result = optimize_routes(
            source=source,
            destination=destination,
            weights=weights
        )

    best = result["best"]

    explanation = explain_route_decision(
        route=best["route"],
        metrics=best["metrics"],
        weights=result["weights"],
        alternative_route=result["classical_route"],
        alternative_metrics=result["classical_metrics"]
    )

    st.divider()
    st.subheader("🏆 Selected MPS Route")

    st.success(" → ".join(best["route"]))

    st.metric(
        "MPS Reward Score",
        f"{best['score']:.6f}"
    )

    st.subheader("📊 Selected Route Performance")

    metrics = best["metrics"]

    metric_data = pd.DataFrame([
        {"Objective": key.replace("_", " ").title(), "Value": value}
        for key, value in metrics.items()
    ])

    st.dataframe(
        metric_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("⚖️ MPS vs Classical Route")

    comparison = pd.DataFrame([
        {
            "Metric": key,
            "MPS": value,
            "Classical": result["classical_metrics"][key]
        }
        for key, value in metrics.items()
        if key in result["classical_metrics"]
    ])

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("🔍 AI Decision Explanation")

    st.code(explanation, language="text")

    st.subheader("⚙️ Optimization Information")

    a, b, c = st.columns(3)

    a.metric("Candidate Routes", result["candidate_count"])
    b.metric("MPS Parameters", result["optimizer"].parameter_count())
    c.metric("Dense Parameters", result["tensor"].size)

    st.caption(
        "This page explains the current MPS scoring implementation. "
        "It does not represent a trained DRL agent or prove causal feature importance."
    )
