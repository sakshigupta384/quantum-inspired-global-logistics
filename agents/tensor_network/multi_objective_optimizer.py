import time
import numpy as np
import networkx as nx

from environment.logistics_network import build_network
from agents.tensor_network.mps_optimizer import MPSOptimizer


# Illustrative simulation assumptions.
CO2_PER_LITER = 2.68

# Change these weights to prioritize different objectives.
DEFAULT_WEIGHTS = {
    "distance": 0.30,
    "fuel": 0.20,
    "carbon": 0.20,
    "weather": 0.15,
    "congestion": 0.15,
}


def normalize_weights(weights):
    total = sum(weights.values())

    if total <= 0:
        raise ValueError("Objective weights must have a positive total.")

    return {key: value / total for key, value in weights.items()}


def generate_edge_conditions(graph):
    """
    Generate deterministic synthetic conditions for each connection.
    These are simulation values, not live shipping measurements.
    """

    conditions = {}

    edges = sorted(
        (min(a, b), max(a, b))
        for a, b in graph.edges()
    )

    for index, (a, b) in enumerate(edges):
        conditions[(a, b)] = {
            "fuel_rate": 0.10 + (index % 5) * 0.01,
            "weather": ((index * 3) % 5) / 4,
            "congestion": ((index * 2) % 5) / 4,
        }

    return conditions


def route_metrics(graph, route, conditions):
    distance = 0
    fuel = 0
    weather = 0
    congestion = 0

    for a, b in zip(route[:-1], route[1:]):
        edge = graph[a][b]
        key = (min(a, b), max(a, b))
        condition = conditions[key]

        edge_distance = edge["distance"]

        distance += edge_distance
        fuel += edge_distance * condition["fuel_rate"]
        weather += condition["weather"]
        congestion += condition["congestion"]

    edge_count = max(len(route) - 1, 1)

    return {
        "distance": distance,
        "fuel": fuel,
        "carbon": fuel * CO2_PER_LITER,
        "weather": weather / edge_count,
        "congestion": congestion / edge_count,
    }


def build_reward_tensor(weights):
    """
    Construct a five-dimensional reward tensor.

    Dimensions:
    distance, fuel, carbon, weather, congestion.
    """

    levels = np.linspace(0, 1, 4)

    tensor = np.zeros((4, 4, 4, 4, 4))

    for i, distance in enumerate(levels):
        for j, fuel in enumerate(levels):
            for k, carbon in enumerate(levels):
                for l, weather in enumerate(levels):
                    for m, congestion in enumerate(levels):

                        penalty = (
                            weights["distance"] * distance
                            + weights["fuel"] * fuel
                            + weights["carbon"] * carbon
                            + weights["weather"] * weather
                            + weights["congestion"] * congestion
                        )

                        tensor[i, j, k, l, m] = 1 - penalty

    return tensor


def feature_index(value):
    return int(np.clip(round(value * 3), 0, 3))


def optimize_routes(
    source="Singapore",
    destination="Rotterdam",
    weights=None,
):
    if weights is None:
        weights = DEFAULT_WEIGHTS.copy()

    weights = normalize_weights(weights)

    graph = build_network()
    conditions = generate_edge_conditions(graph)

    # Generate candidate routes.
    candidates = list(nx.all_simple_paths(
        graph,
        source=source,
        target=destination,
        cutoff=7,
    ))

    if not candidates:
        raise ValueError("No candidate routes found.")

    metrics = [
        route_metrics(graph, route, conditions)
        for route in candidates
    ]

    # Normalize each objective across the candidate routes.
    objective_names = list(weights.keys())

    maximums = {
        name: max(item[name] for item in metrics) or 1
        for name in objective_names
    }

    tensor = build_reward_tensor(weights)

    optimizer = MPSOptimizer(max_bond_dimension=4)

    start = time.perf_counter()
    optimizer.fit(tensor)

    scored_routes = []

    for route, item in zip(candidates, metrics):
        indices = [
            feature_index(item[name] / maximums[name])
            for name in objective_names
        ]

        score = optimizer.predict(indices)

        scored_routes.append({
            "route": route,
            "metrics": item,
            "score": score,
        })

    elapsed = time.perf_counter() - start

    best = max(scored_routes, key=lambda item: item["score"])

    # Classical shortest-distance baseline.
    classical_start = time.perf_counter()

    classical_route = nx.shortest_path(
        graph,
        source,
        destination,
        weight="distance",
    )

    classical_time = time.perf_counter() - classical_start

    classical_metrics = route_metrics(
        graph, classical_route, conditions
    )

    return {
        "best": best,
        "classical_route": classical_route,
        "classical_metrics": classical_metrics,
        "candidate_count": len(candidates),
        "weights": weights,
        "mps_time": elapsed,
        "classical_time": classical_time,
        "optimizer": optimizer,
        "tensor": tensor,
    }


def main():
    print("=" * 65)
    print("MULTI-OBJECTIVE QUANTUM-INSPIRED OPTIMIZATION")
    print("=" * 65)

    result = optimize_routes()

    best = result["best"]
    classical = result["classical_metrics"]

    print("\nOBJECTIVE PRIORITIES")
    print("-" * 65)

    for name, weight in result["weights"].items():
        print(f"{name.capitalize():15}: {weight:.2f}")

    print("\nCLASSICAL DIJKSTRA")
    print("-" * 65)
    print("Route:", " -> ".join(result["classical_route"]))
    print(f"Distance: {classical['distance']:.2f} km")
    print(f"Fuel: {classical['fuel']:.2f} L")
    print(f"CO2: {classical['carbon']:.2f} kg")
    print(f"Weather risk: {classical['weather']:.3f}")
    print(f"Congestion: {classical['congestion']:.3f}")

    print("\nMULTI-OBJECTIVE MPS")
    print("-" * 65)
    print("Selected route:", " -> ".join(best["route"]))
    print(f"Reward score: {best['score']:.6f}")

    for name, value in best["metrics"].items():
        unit = {
            "distance": "km",
            "fuel": "L",
            "carbon": "kg",
        }.get(name, "")

        print(f"{name.capitalize():15}: {value:.3f} {unit}")

    print("\nMODEL INFORMATION")
    print("-" * 65)
    print("Candidate routes:", result["candidate_count"])
    print("Tensor dimensions:", result["tensor"].shape)
    print("Dense parameters:", result["tensor"].size)
    print("MPS parameters:", result["optimizer"].parameter_count())
    print(
        "Parameter reduction:",
        f"{(1 - result['optimizer'].parameter_count() / result['tensor'].size) * 100:.2f}%"
    )

    print("\nTIMING")
    print("-" * 65)
    print(f"Dijkstra: {result['classical_time'] * 1000:.4f} ms")
    print(f"MPS scoring: {result['mps_time'] * 1000:.4f} ms")

    print("\nIMPORTANT")
    print("-" * 65)
    print("Fuel, weather and congestion values are synthetic.")
    print("MPS scores discretized candidate-route features.")
    print("This is a prototype, not a trained RL policy.")
    print("Timing values are not a fair performance comparison.")


if __name__ == "__main__":
    main()
