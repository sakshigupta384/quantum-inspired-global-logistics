import time
import tracemalloc
import statistics

from environment.logistics_network import build_network, find_route
from agents.tensor_network.multi_objective_optimizer import optimize_routes


DEFAULT_WEIGHTS = {
    "distance": 0.30,
    "fuel": 0.20,
    "carbon": 0.20,
    "weather": 0.15,
    "congestion": 0.15
}


def measure_execution_time(function, iterations=10):
    """Measure average execution time over repeated runs."""

    times = []

    for _ in range(iterations):
        start = time.perf_counter()
        function()
        end = time.perf_counter()

        times.append((end - start) * 1000)

    return {
        "average_ms": statistics.mean(times),
        "minimum_ms": min(times),
        "maximum_ms": max(times)
    }


def measure_peak_memory(function):
    """Measure peak Python-tracked memory allocation in MB."""

    tracemalloc.start()

    try:
        function()
        current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return peak / (1024 * 1024)


def run_benchmark(
    source="Singapore",
    destination="Rotterdam",
    iterations=10,
    weights=None
):
    if iterations < 1:
        raise ValueError("Iterations must be at least 1.")

    if weights is None:
        weights = DEFAULT_WEIGHTS.copy()

    graph = build_network()

    # Classical shortest-path operation
    def classical_run():
        return find_route(
            graph,
            source,
            destination,
            algorithm="dijkstra"
        )

    # MPS multi-objective optimization operation
    def mps_run():
        return optimize_routes(
            source=source,
            destination=destination,
            weights=weights
        )

    # Warm-up runs
    classical_run()
    mps_run()

    # Execution-time measurements
    classical_time = measure_execution_time(
        classical_run,
        iterations
    )

    mps_time = measure_execution_time(
        mps_run,
        iterations
    )

    # Memory measurements
    classical_memory = measure_peak_memory(classical_run)
    mps_memory = measure_peak_memory(mps_run)

    # Get final optimization result for parameter and route comparison
    result = mps_run()

    dense_parameters = int(result["tensor"].size)
    mps_parameters = int(result["optimizer"].parameter_count())

    parameter_reduction = (
        (1 - mps_parameters / dense_parameters) * 100
        if dense_parameters else 0
    )

    return {
        "source": source,
        "destination": destination,
        "iterations": iterations,

        "classical_route": classical_run()[0],
        "mps_route": result["best"]["route"],

        "classical_distance_km": classical_run()[1],
        "mps_metrics": result["best"]["metrics"],

        "classical_time": classical_time,
        "mps_time": mps_time,

        "classical_memory_mb": classical_memory,
        "mps_memory_mb": mps_memory,

        "dense_parameters": dense_parameters,
        "mps_parameters": mps_parameters,
        "parameter_reduction_percent": parameter_reduction,

        "candidate_routes": result["candidate_count"]
    }


def main():
    print("=" * 65)
    print("GLOBAL LOGISTICS - PERFORMANCE BENCHMARK")
    print("=" * 65)

    result = run_benchmark(iterations=10)

    print("\nROUTE COMPARISON")
    print("-" * 65)

    print("Classical route:", " -> ".join(result["classical_route"]))
    print("MPS route      :", " -> ".join(result["mps_route"]))

    print("\nEXECUTION TIME")
    print("-" * 65)

    print(
        f"Classical Dijkstra average: "
        f"{result['classical_time']['average_ms']:.4f} ms"
    )

    print(
        f"MPS optimizer average     : "
        f"{result['mps_time']['average_ms']:.4f} ms"
    )

    print("\nPARAMETER COMPARISON")
    print("-" * 65)

    print("Dense parameters:", result["dense_parameters"])
    print("MPS parameters  :", result["mps_parameters"])

    print(
        f"Parameter reduction: "
        f"{result['parameter_reduction_percent']:.2f}%"
    )

    print("\nPEAK PYTHON MEMORY ALLOCATION")
    print("-" * 65)

    print(
        f"Classical: {result['classical_memory_mb']:.4f} MB"
    )

    print(
        f"MPS      : {result['mps_memory_mb']:.4f} MB"
    )

    print("\nOTHER INFORMATION")
    print("-" * 65)

    print("Candidate routes evaluated:", result["candidate_routes"])
    print("Benchmark iterations:", result["iterations"])

    print("\nNote:")
    print("These are measurements of the current implementation.")
    print("Memory values are Python-tracked peak allocations,")
    print("not total process RAM.")
    print("Dijkstra and MPS solve different optimization objectives.")
    print("Results may vary between runs and machines.")

    print("\nBenchmark completed successfully!")


if __name__ == "__main__":
    main()
