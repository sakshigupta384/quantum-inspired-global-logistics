
import math
import networkx as nx


# 15 simulated global shipping ports
PORTS = {
    "Shanghai": (31.2304, 121.4737),
    "Singapore": (1.3521, 103.8198),
    "Rotterdam": (51.9244, 4.4777),
    "Los Angeles": (33.7405, -118.2720),
    "New York": (40.7128, -74.0060),
    "Dubai": (25.2048, 55.2708),
    "Mumbai": (19.0760, 72.8777),
    "Durban": (-29.8587, 31.0218),
    "Santos": (-23.9608, -46.3331),
    "Sydney": (-33.8688, 151.2093),
    "Tokyo": (35.6762, 139.6503),
    "Busan": (35.1796, 129.0756),
    "Hong Kong": (22.3193, 114.1694),
    "Felixstowe": (51.9540, 1.3510),
    "Cape Town": (-33.9249, 18.4241),
}


# Simulated shipping connections between ports
CONNECTIONS = [
    ("Shanghai", "Hong Kong"),
    ("Shanghai", "Tokyo"),
    ("Shanghai", "Busan"),
    ("Hong Kong", "Singapore"),
    ("Singapore", "Mumbai"),
    ("Singapore", "Sydney"),
    ("Mumbai", "Dubai"),
    ("Dubai", "Rotterdam"),
    ("Rotterdam", "Felixstowe"),
    ("Rotterdam", "New York"),
    ("Felixstowe", "New York"),
    ("New York", "Los Angeles"),
    ("Los Angeles", "Tokyo"),
    ("Los Angeles", "Sydney"),
    ("Dubai", "Durban"),
    ("Durban", "Cape Town"),
    ("Cape Town", "Santos"),
    ("Santos", "New York"),
]


def calculate_distance(port1, port2):
    """Calculate approximate great-circle distance in kilometers."""

    lat1, lon1 = PORTS[port1]
    lat2, lon2 = PORTS[port2]

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    return 2 * earth_radius * math.asin(math.sqrt(a))


def build_network():
    """Create the global shipping graph."""

    graph = nx.Graph()

    for name, (lat, lon) in PORTS.items():
        graph.add_node(name, latitude=lat, longitude=lon)

    for port1, port2 in CONNECTIONS:
        distance = calculate_distance(port1, port2)

        graph.add_edge(
            port1,
            port2,
            distance=distance,
            cost=distance
        )

    return graph


def find_route(graph, source, destination, algorithm="dijkstra"):
    """Find the shortest route using Dijkstra or A*."""

    if source not in graph or destination not in graph:
        raise ValueError("Source or destination port does not exist.")

    if algorithm == "dijkstra":
        route = nx.dijkstra_path(
            graph, source, destination, weight="cost"
        )

    elif algorithm == "astar":
        route = nx.astar_path(
            graph,
            source,
            destination,
            heuristic=calculate_distance,
            weight="cost"
        )

    else:
        raise ValueError("Choose dijkstra or astar.")

    total_distance = nx.path_weight(
        graph, route, weight="distance"
    )

    return route, total_distance


if __name__ == "__main__":
    shipping_graph = build_network()

    print("GLOBAL LOGISTICS NETWORK")
    print("------------------------")
    print("Total ports:", shipping_graph.number_of_nodes())
    print("Total connections:", shipping_graph.number_of_edges())

    source = "Singapore"
    destination = "Rotterdam"

    for algorithm in ["dijkstra", "astar"]:
        route, distance = find_route(
            shipping_graph, source, destination, algorithm
        )

        print(f"\n{algorithm.upper()} ROUTE")
        print(" -> ".join(route))
        print(f"Approximate distance: {distance:.2f} km")

