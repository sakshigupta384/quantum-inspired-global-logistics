import pytest

from environment.logistics_network import build_network
from environment.ships import Ship
from environment.carbon_analytics import (
    DIESEL_CO2_KG_PER_LITRE,
    FUEL_PRICE_PER_LITRE,
    get_fuel_multiplier,
    calculate_ship_analytics,
    calculate_fleet_analytics,
    calculate_route_metrics,
    compare_routes,
)


def test_default_fuel_multiplier():
    assert get_fuel_multiplier("Singapore", "Mumbai") == 3.0


def test_fuel_multiplier_is_direction_independent():
    assert get_fuel_multiplier("Mumbai", "Singapore") == 3.0


def test_normal_corridor_multiplier():
    assert get_fuel_multiplier("Shanghai", "Tokyo") == 1.0


def test_ship_fuel_consumption():
    ship = Ship("S100", "Test Ship", "Singapore", 10000, 30, 20000, 15000, 0.1)
    result = calculate_ship_analytics(ship)

    assert result["fuel_used"] == 5000


def test_ship_carbon_emissions():
    ship = Ship("S100", "Test Ship", "Singapore", 10000, 30, 20000, 15000, 0.1)
    result = calculate_ship_analytics(ship)

    assert result["co2_kg"] == pytest.approx(
        5000 * DIESEL_CO2_KG_PER_LITRE
    )


def test_ship_emissions_in_tonnes():
    ship = Ship("S100", "Test Ship", "Singapore", 10000, 30, 20000, 15000, 0.1)
    result = calculate_ship_analytics(ship)

    assert result["co2_tonnes"] == pytest.approx(result["co2_kg"] / 1000)


def test_ship_fuel_cost():
    ship = Ship("S100", "Test Ship", "Singapore", 10000, 30, 20000, 15000, 0.1)
    result = calculate_ship_analytics(ship)

    assert result["fuel_cost"] == pytest.approx(
        5000 * FUEL_PRICE_PER_LITRE
    )


def test_fleet_totals():
    ships = [
        Ship("S100", "Ship A", "Singapore", 10000, 30, 20000, 15000, 0.1),
        Ship("S101", "Ship B", "Mumbai", 8000, 28, 10000, 8000, 0.1),
    ]

    reports, fleet = calculate_fleet_analytics(ships)

    assert len(reports) == 2
    assert fleet["total_fuel"] == 7000
    assert fleet["total_co2"] == pytest.approx(7000 * 2.68)
    assert fleet["total_cost"] == pytest.approx(7000 * 90)


def test_route_metrics():
    graph = build_network()
    route = ["Singapore", "Mumbai"]

    metrics = calculate_route_metrics(graph, route, 0.12)

    distance = graph["Singapore"]["Mumbai"]["distance"]

    assert metrics["distance"] == pytest.approx(distance)
    assert metrics["fuel"] == pytest.approx(distance * 0.12 * 3.0)
    assert metrics["co2"] == pytest.approx(metrics["fuel"] * 2.68)


def test_route_comparison():
    graph = build_network()

    result = compare_routes(graph, "Singapore", "Rotterdam")

    assert result["shortest_path"][0] == "Singapore"
    assert result["shortest_path"][-1] == "Rotterdam"
    assert result["green_path"][0] == "Singapore"
    assert result["green_path"][-1] == "Rotterdam"
    assert result["shortest"]["co2"] > 0
    assert result["green"]["co2"] > 0


def test_savings_calculation():
    graph = build_network()

    result = compare_routes(graph, "Singapore", "Rotterdam")

    expected_savings = (
        result["shortest"]["co2"] - result["green"]["co2"]
    )

    assert result["co2_savings"] == pytest.approx(expected_savings)


def test_savings_percentage():
    graph = build_network()

    result = compare_routes(graph, "Singapore", "Rotterdam")

    expected = (
        result["co2_savings"] / result["shortest"]["co2"] * 100
    )

    assert result["savings_percent"] == pytest.approx(expected)


def test_zero_fuel_consumption():
    ship = Ship("S102", "Unused Ship", "Singapore", 10000, 30, 20000, 20000, 0.1)
    result = calculate_ship_analytics(ship)

    assert result["fuel_used"] == 0
    assert result["co2_kg"] == 0
    assert result["fuel_cost"] == 0
