import pytest
import networkx as nx

from environment.logistics_network import (
    PORTS,
    CONNECTIONS,
    calculate_distance,
    build_network,
    find_route
)


def test_port_count():
    assert len(PORTS) == 15


def test_connection_count():
    assert len(CONNECTIONS) == 18


def test_distance_is_positive():
    distance = calculate_distance("Singapore", "Mumbai")
    assert distance > 0


def test_same_port_distance_is_zero():
    assert calculate_distance("Singapore", "Singapore") == 0


def test_network_nodes():
    graph = build_network()
    assert graph.number_of_nodes() == 15


def test_network_edges():
    graph = build_network()
    assert graph.number_of_edges() == 18


def test_all_ports_are_connected():
    graph = build_network()
    assert nx.is_connected(graph)


def test_edge_has_distance_and_cost():
    graph = build_network()
    edge_data = graph["Singapore"]["Mumbai"]

    assert edge_data["distance"] > 0
    assert edge_data["cost"] > 0


def test_dijkstra_route():
    graph = build_network()

    route, distance = find_route(
        graph, "Singapore", "Rotterdam", "dijkstra"
    )

    assert route[0] == "Singapore"
    assert route[-1] == "Rotterdam"
    assert distance > 0


def test_astar_route():
    graph = build_network()

    route, distance = find_route(
        graph, "Singapore", "Rotterdam", "astar"
    )

    assert route[0] == "Singapore"
    assert route[-1] == "Rotterdam"
    assert distance > 0


def test_dijkstra_and_astar_same_distance():
    graph = build_network()

    _, dijkstra_distance = find_route(
        graph, "Singapore", "Rotterdam", "dijkstra"
    )

    _, astar_distance = find_route(
        graph, "Singapore", "Rotterdam", "astar"
    )

    assert dijkstra_distance == pytest.approx(astar_distance)


def test_invalid_source():
    graph = build_network()

    with pytest.raises(ValueError):
        find_route(graph, "InvalidPort", "Rotterdam")


def test_invalid_destination():
    graph = build_network()

    with pytest.raises(ValueError):
        find_route(graph, "Singapore", "InvalidPort")


def test_invalid_algorithm():
    graph = build_network()

    with pytest.raises(ValueError):
        find_route(graph, "Singapore", "Rotterdam", "invalid")


def test_route_to_same_port():
    graph = build_network()

    route, distance = find_route(
        graph, "Singapore", "Singapore"
    )

    assert route == ["Singapore"]
    assert distance == 0
