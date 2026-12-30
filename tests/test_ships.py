import pytest

from environment.logistics_network import build_network
from environment.ships import Ship, Cargo, SHIPS, CARGOS, assign_cargo


def test_ship_inventory():
    assert len(SHIPS) == 5


def test_cargo_inventory():
    assert len(CARGOS) == 5


def test_ship_default_status():
    ship = Ship("S100", "Test Ship", "Singapore", 10000, 30, 20000, 20000, 0.1)
    assert ship.status == "Available"


def test_cargo_default_status():
    cargo = Cargo("C100", "Singapore", "Mumbai", 1000, 100)
    assert cargo.status == "Waiting"
    assert cargo.assigned_ship == "Not assigned"


def test_successful_cargo_assignment():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Singapore", 12000, 32, 50000, 50000, 0.12)
    cargo = Cargo("C100", "Singapore", "Mumbai", 5000, 200)

    result = assign_cargo(ship, cargo, graph)

    assert result is not None
    assert ship.status == "Assigned"
    assert cargo.status == "Assigned"
    assert cargo.assigned_ship == "Test Ship"


def test_assigned_ship_cannot_take_another_cargo():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Singapore", 12000, 32, 50000, 50000, 0.12)
    cargo1 = Cargo("C100", "Singapore", "Mumbai", 5000, 200)
    cargo2 = Cargo("C101", "Singapore", "Dubai", 3000, 200)

    assign_cargo(ship, cargo1, graph)
    result = assign_cargo(ship, cargo2, graph)

    assert result is None


def test_ship_at_wrong_port_is_rejected():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Mumbai", 12000, 32, 50000, 50000, 0.12)
    cargo = Cargo("C100", "Singapore", "Mumbai", 5000, 200)

    assert assign_cargo(ship, cargo, graph) is None


def test_over_capacity_cargo_is_rejected():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Singapore", 4000, 32, 50000, 50000, 0.12)
    cargo = Cargo("C100", "Singapore", "Mumbai", 5000, 200)

    assert assign_cargo(ship, cargo, graph) is None


def test_insufficient_fuel_is_rejected():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Singapore", 12000, 32, 100, 100, 0.12)
    cargo = Cargo("C100", "Singapore", "Mumbai", 5000, 200)

    assert assign_cargo(ship, cargo, graph) is None
    assert ship.status == "Available"


def test_assignment_calculations():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Singapore", 12000, 32, 50000, 50000, 0.12)
    cargo = Cargo("C100", "Singapore", "Mumbai", 5000, 200)

    result = assign_cargo(ship, cargo, graph)

    assert result["distance"] > 0
    assert result["fuel"] == pytest.approx(result["distance"] * 0.12)
    assert result["estimated_hours"] == pytest.approx(result["distance"] / 32)


def test_fuel_is_reduced_after_assignment():
    graph = build_network()
    ship = Ship("S100", "Test Ship", "Singapore", 12000, 32, 50000, 50000, 0.12)
    cargo = Cargo("C100", "Singapore", "Mumbai", 5000, 200)

    initial_fuel = ship.fuel_remaining_liters
    result = assign_cargo(ship, cargo, graph)

    assert ship.fuel_remaining_liters == pytest.approx(
        initial_fuel - result["fuel"]
    )
