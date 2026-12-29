import streamlit as st
import pandas as pd
import plotly.express as px

from evaluation.benchmark import run_benchmark
from visualization.global_3d import PORTS


st.set_page_config(
    page_title="Performance Benchmark",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Performance Benchmarking")
st.write("Compare classical routing with quantum-inspired MPS optimization.")

col1, col2, col3 = st.columns(3)

with col1:
    source = st.selectbox("Origin", list(PORTS.keys()), index=1)

with col2:
    destination = st.selectbox("Destination", list(PORTS.keys()), index=2)

with col3:
    iterations = st.slider("Benchmark iterations", 5, 30, 10, 5)

if st.button("Run Performance Benchmark", type="primary"):

    if source == destination:
        st.error("Select two different ports.")
        st.stop()

    with st.spinner("Running benchmark..."):
        result = run_benchmark(
            source=source,
            destination=destination,
            iterations=iterations
        )

    st.session_state["benchmark_result"] = result

if "benchmark_result" in st.session_state:

    result = st.session_state["benchmark_result"]

    st.divider()
    st.subheader("Execution Time Comparison")

    c1, c2 = st.columns(2)

    c1.metric(
        "Dijkstra Average",
        f"{result['classical_time']['average_ms']:.4f} ms"
    )

    c2.metric(
        "MPS Average",
        f"{result['mps_time']['average_ms']:.4f} ms"
    )

    time_df = pd.DataFrame([
        {"Algorithm": "Classical Dijkstra",
         "Time (ms)": result["classical_time"]["average_ms"]},
        {"Algorithm": "MPS Optimizer",
         "Time (ms)": result["mps_time"]["average_ms"]}
    ])

    fig = px.bar(
        time_df,
        x="Algorithm",
        y="Time (ms)",
        title="Average Execution Time"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Tensor Parameter Compression")

    c1, c2, c3 = st.columns(3)

    c1.metric("Dense Parameters", result["dense_parameters"])
    c2.metric("MPS Parameters", result["mps_parameters"])
    c3.metric(
        "Parameter Reduction",
        f"{result['parameter_reduction_percent']:.2f}%"
    )

    parameter_df = pd.DataFrame([
        {"Representation": "Dense Tensor",
         "Parameters": result["dense_parameters"]},
        {"Representation": "MPS",
         "Parameters": result["mps_parameters"]}
    ])

    fig = px.bar(
        parameter_df,
        x="Representation",
        y="Parameters",
        title="Dense Tensor vs MPS Parameters"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Memory Allocation Comparison")

    memory_df = pd.DataFrame([
        {"Algorithm": "Classical Dijkstra",
         "Memory (MB)": result["classical_memory_mb"]},
        {"Algorithm": "MPS Optimizer",
         "Memory (MB)": result["mps_memory_mb"]}
    ])

    st.dataframe(memory_df, use_container_width=True, hide_index=True)

    fig = px.bar(
        memory_df,
        x="Algorithm",
        y="Memory (MB)",
        title="Peak Python-Tracked Memory Allocation"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Route Comparison")

    st.write("**Classical route:**")
    st.info(" → ".join(result["classical_route"]))

    st.write("**MPS route:**")
    st.success(" → ".join(result["mps_route"]))

    st.metric(
        "Candidate Routes Evaluated",
        result["candidate_routes"]
    )

    st.subheader("Benchmark Interpretation")

    st.markdown("""
    - Parameter reduction demonstrates compression of the reward tensor.
    - Execution time measures the current implementations.
    - Memory values represent Python-tracked peak allocations.
    - Dijkstra and MPS optimize different objectives.
    - Results depend on network size, hardware and implementation.
    """)

    st.warning(
        "This experiment does not establish that MPS is faster or "
        "more accurate than classical routing. The parameter counts "
        "refer to the tensor representation, not a trained neural network."
    )

else:
    st.info("Click Run Performance Benchmark to generate the charts.")
