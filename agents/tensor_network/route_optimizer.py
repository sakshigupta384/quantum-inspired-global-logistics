import time
import numpy as np
import networkx as nx

from environment.logistics_network import build_network
from agents.tensor_network.mps_optimizer import MPSOptimizer


def calculate_route_features(graph, route):
    """Calculate normalized route features."""

    distance = sum(
        graph[a][b]["distance"]
        for a, b in zip(route[:-1], route[1:])
    )

    cost = sum(
        graph[a][b]["cost"]
        for a, b in zip(route[:-1], route[1:])
    )

    edges = max(len(route) - 1, 1)

    congestion = np.mean([
        graph[a][b].get("congestion", 0.3)
        for a, b in zip(route[:-1], route[1:])
    ])

    weather = np.mean([
        graph[a][b].get("weather", 0.2)
        for a, b in zip(route[:-1], route[1:])
    ])

    fuel_risk = np.mean([
        graph[a][b].get("fuel_risk", 0.2)
        for a, b in zip(route[:-1], route[1:])
    ])

    return distance, cost, congestion, weather, fuel_risk


def build_reward_tensor():
    """Create a synthetic MPS reward tensor."""

    levels = np.linspace(0, 1, 4)
    tensor = np.zeros((4, 4, 4, 4))

    for i, distance in enumerate(levels):
        for j, congestion in enumerate(levels):
            for k, weather in enumerate(levels):
                for l, fuel_risk in enumerate(levels):

                    penalty = (
                        0.30 * distance
                        + 0.25 * congestion
                        + 0.25 * weather
                        + 0.20 * fuel_risk
                    )

                    tensor[i, j, k, l] = 1.0 - penalty

    return tensor


def normalize_distance(distance, max_distance):
    return min(distance / max_distance, 1.0)


def feature_index(value):
    return int(np.clip(round(value * 3), 0, 3))


def run_comparison(source="Singapore", destination="Rotterdam"):
    print("=" * 65)
    print("CLASSICAL VS QUANTUM-INSPIRED ROUTE OPTIMIZATION")
    print("=" * 65)

    graph = build_network()

    # Classical Dijkstra baseline.
    classical_start = time.perf_counter()

    classical_route = nx.shortest_path(
        graph,
        source,
        destination,
        weight="distance",
        method="dijkstra",
    )

    classical_time = time.perf_counter() - classical_start

    distance, cost, congestion, weather, fuel_risk = (
        calculate_route_features(graph, classical_route)
    )

    # MPS reward model.
    tensor = build_reward_tensor()

    mps_start = time.perf_counter()

    optimizer = MPSOptimizer(max_bond_dimension=4)
    optimizer.fit(tensor)

    # Generate candidate routes using NetworkX.
    candidates = list(nx.all_simple_paths(
        graph,
        source=source,
        target=destination,
        cutoff=7,
    ))

    max_distance = max(
        sum(
            graph[a][b]["distance"]
            for a, b in zip(route[:-1], route[1:])
        )
        for route in candidates
    )

    scored_routes = []

    for route in candidates:
        route_distance, route_cost, congestion, weather, fuel_risk = (
            calculate_route_features(graph, route)
        )

        indices = [
            feature_index(
                normalize_distance(route_distance, max_distance)
            ),
            feature_index(congestion),
            feature_index(weather),
            feature_index(fuel_risk),
        ]

        reward = optimizer.predict(indices)

        scored_routes.append({
            "route": route,
            "distance": route_distance,
            "cost": route_cost,
            "reward": reward,
        })

    best_route = max(
        scored_routes,
        key=lambda item: item["reward"],
    )

    mps_time = time.perf_counter() - mps_start

    print("\nCLASSICAL DIJKSTRA RESULT")
    print("-" * 65)
    print("Route:", " -> ".join(classical_route))
    print(f"Distance: {distance:.2f} km")
    print(f"Estimated cost weight: {cost:.2f}")
    print(f"Execution time: {classical_time * 1000:.4f} ms")

    print("\nMPS-BASED ROUTE SCORING")
    print("-" * 65)
    print("Selected route:", " -> ".join(best_route["route"]))
    print(f"Distance: {best_route['distance']:.2f} km")
    print(f"Reward score: {best_route['reward']:.6f}")
    print(f"Execution time: {mps_time * 1000:.4f} ms")

    print("\nMODEL INFORMATION")
    print("-" * 65)
    print("Candidate routes evaluated:", len(scored_routes))
    print("MPS parameters:", optimizer.parameter_count())
    print("Dense tensor parameters:", tensor.size)

    print("\nIMPORTANT")
    print("-" * 65)
    print("Dijkstra is the classical shortest-distance baseline.")
    print("MPS scores candidate routes using a synthetic reward tensor.")
    print("This is not yet a trained reinforcement-learning policy.")
    print("Execution times include different amounts of work and")
    print("must not be interpreted as a fair speed benchmark.")


if __name__ == "__main__":
    run_comparison()
