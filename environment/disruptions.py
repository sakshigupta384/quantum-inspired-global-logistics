
import networkx as nx

from environment.logistics_network import build_network, find_route


def simulate_disruptions(
    original_graph,
    weather_conditions=None,
    closed_ports=None,
    closed_routes=None
):
    """Create a disrupted copy of the logistics network."""

    graph = original_graph.copy()

    weather_conditions = weather_conditions or {}
    closed_ports = closed_ports or []
    closed_routes = closed_routes or []

    # Apply weather-related cost increases
    for (port1, port2), multiplier in weather_conditions.items():

        if graph.has_edge(port1, port2):
            graph[port1][port2]["cost"] *= multiplier

    # Close shipping routes
    for port1, port2 in closed_routes:

        if graph.has_edge(port1, port2):
            graph.remove_edge(port1, port2)

    # Close ports
    for port in closed_ports:

        if port in graph:
            graph.remove_node(port)

    return graph


def main():

    graph = build_network()

    print("GLOBAL LOGISTICS DISASTER SIMULATION")
    print("------------------------------------")

    source = "Singapore"
    destination = "Rotterdam"

    # Original route
    print("\n1. NORMAL CONDITIONS")

    route, distance = find_route(
        graph, source, destination, "dijkstra"
    )

    print("Route:", " -> ".join(route))
    print(f"Distance: {distance:.2f} km")

    # Simulate severe storm and port disruption
    print("\n2. DISASTER CONDITIONS")

    disrupted_graph = simulate_disruptions(
        graph,
        weather_conditions={
            ("Singapore", "Mumbai"): 2.5
        },
        closed_routes=[
            ("Dubai", "Rotterdam")
        ]
    )

    route, distance = find_route(
        disrupted_graph, source, destination, "dijkstra"
    )

    print("Alternative route:", " -> ".join(route))
    print(f"Distance: {distance:.2f} km")

    print("\n3. DISRUPTION SUMMARY")
    print("Severe storm: Singapore-Mumbai")
    print("Closed route: Dubai-Rotterdam")
    print("Automatic rerouting: Successful")


if __name__ == "__main__":
    main()
