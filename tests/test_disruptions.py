import pytest

from environment.logistics_network import build_network
from environment.disruptions import simulate_disruptions


def test_disruption_returns_separate_graph():
    original = build_network()
    disrupted = simulate_disruptions(original)

    assert disrupted is not original


def test_original_graph_remains_unchanged():
    original = build_network()
    original_cost = original["Singapore"]["Mumbai"]["cost"]

    simulate_disruptions(
        original,
        weather_conditions={
            ("Singapore", "Mumbai"): 2.5
        }
    )

    assert original["Singapore"]["Mumbai"]["cost"] == original_cost


def test_weather_increases_route_cost():
    original = build_network()
    old_cost = original["Singapore"]["Mumbai"]["cost"]

    disrupted = simulate_disruptions(
        original,
        weather_conditions={
            ("Singapore", "Mumbai"): 2.5
        }
    )

    assert disrupted["Singapore"]["Mumbai"]["cost"] == pytest.approx(
        old_cost * 2.5
    )


def test_closed_route_is_removed():
    original = build_network()

    disrupted = simulate_disruptions(
        original,
        closed_routes=[("Dubai", "Rotterdam")]
    )

    assert not disrupted.has_edge("Dubai", "Rotterdam")


def test_closed_port_is_removed():
    original = build_network()

    disrupted = simulate_disruptions(
        original,
        closed_ports=["Mumbai"]
    )

    assert "Mumbai" not in disrupted


def test_other_ports_remain_available():
    original = build_network()

    disrupted = simulate_disruptions(
        original,
        closed_ports=["Mumbai"]
    )

    assert "Singapore" in disrupted
    assert "Rotterdam" in disrupted


def test_multiple_disruptions():
    original = build_network()

    disrupted = simulate_disruptions(
        original,
        weather_conditions={
            ("Singapore", "Mumbai"): 2.5
        },
        closed_routes=[
            ("Dubai", "Rotterdam")
        ],
        closed_ports=["Mumbai"]
    )

    assert "Mumbai" not in disrupted
    assert not disrupted.has_edge("Dubai", "Rotterdam")
    assert original.has_edge("Dubai", "Rotterdam")


def test_unknown_closed_port_is_ignored():
    original = build_network()

    disrupted = simulate_disruptions(
        original,
        closed_ports=["UnknownPort"]
    )

    assert disrupted.number_of_nodes() == original.number_of_nodes()


def test_unknown_closed_route_is_ignored():
    original = build_network()

    disrupted = simulate_disruptions(
        original,
        closed_routes=[("UnknownPort", "Singapore")]
    )

    assert disrupted.number_of_edges() == original.number_of_edges()
