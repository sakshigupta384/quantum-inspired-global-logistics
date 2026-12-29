"""
Carbon Emission and Fuel Analytics
Includes a simulated emissions-weighted green route optimizer.
"""

import networkx as nx

from environment.logistics_network import build_network, find_route
from environment.ships import SHIPS, CARGOS, assign_cargo

DIESEL_CO2_KG_PER_LITRE = 2.68
FUEL_PRICE_PER_LITRE = 90.0

# Illustrative corridor fuel penalties for simulation.
# A value of 3.0 means 3 times the normal fuel consumption
# per kilometre on that corridor.
CORRIDOR_FUEL_MULTIPLIERS = {
    frozenset(("Singapore", "Mumbai")): 3.0,
    frozenset(("Dubai", "Rotterdam")): 3.0,
}


def get_fuel_multiplier(port1, port2):
    return CORRIDOR_FUEL_MULTIPLIERS.get(
        frozenset((port1, port2)), 1.0
    )


def calculate_ship_analytics(ship):
    fuel_used = ship.fuel_capacity_liters - ship.fuel_remaining_liters
    emissions = fuel_used * DIESEL_CO2_KG_PER_LITRE

    return {
        "ship": ship.name,
        "fuel_used": fuel_used,
        "co2_kg": emissions,
        "co2_tonnes": emissions / 1000,
        "fuel_cost": fuel_used * FUEL_PRICE_PER_LITRE,
    }


def calculate_fleet_analytics(ships):
    reports = [calculate_ship_analytics(ship) for ship in ships]

    return reports, {
        "total_fuel": sum(r["fuel_used"] for r in reports),
        "total_co2": sum(r["co2_kg"] for r in reports),
        "total_cost": sum(r["fuel_cost"] for r in reports),
    }


def calculate_route_metrics(graph, route, fuel_per_km):
    total_distance = 0
    total_fuel = 0

    for i in range(len(route) - 1):
        port1 = route[i]
        port2 = route[i + 1]

        distance = graph[port1][port2]["distance"]
        multiplier = get_fuel_multiplier(port1, port2)

        total_distance += distance
        total_fuel += distance * fuel_per_km * multiplier

    return {
        "distance": total_distance,
        "fuel": total_fuel,
        "co2": total_fuel * DIESEL_CO2_KG_PER_LITRE,
    }


def compare_routes(graph, source, destination, fuel_per_km=0.12):
    # Route 1: Minimum distance
    shortest_path, _ = find_route(
        graph, source, destination, "dijkstra"
    )

    # Route 2: Minimum estimated emissions
    def emissions_weight(u, v, edge_data):
        distance = edge_data["distance"]
        multiplier = get_fuel_multiplier(u, v)
        return distance * multiplier

    green_path = nx.dijkstra_path(
        graph,
        source,
        destination,
        weight=emissions_weight
    )

    shortest_metrics = calculate_route_metrics(
        graph, shortest_path, fuel_per_km
    )

    green_metrics = calculate_route_metrics(
        graph, green_path, fuel_per_km
    )

    savings = shortest_metrics["co2"] - green_metrics["co2"]

    savings_percent = (
        savings / shortest_metrics["co2"] * 100
        if shortest_metrics["co2"] > 0 else 0
    )

    return {
        "shortest_path": shortest_path,
        "shortest": shortest_metrics,
        "green_path": green_path,
        "green": green_metrics,
        "co2_savings": savings,
        "savings_percent": savings_percent,
    }


def main():
    # Reset simulation objects before each run.
    for ship in SHIPS:
        ship.fuel_remaining_liters = ship.fuel_capacity_liters
        ship.status = "Available"

    for cargo in CARGOS:
        cargo.status = "Waiting"
        cargo.assigned_ship = "Not assigned"

    graph = build_network()

    print("=" * 60)
    print("CARBON EMISSION AND FUEL ANALYTICS")
    print("=" * 60)

    print("\nASSIGNING CARGO")

    for cargo in CARGOS:
        for ship in SHIPS:
            result = assign_cargo(ship, cargo, graph)

            if result:
                print(
                    f"{cargo.cargo_id} | {ship.name} | "
                    f"Fuel: {result['fuel']:.2f} L"
                )
                break

    reports, fleet = calculate_fleet_analytics(SHIPS)

    print("\nSHIP-WISE CARBON REPORT")
    print("-" * 60)

    for report in reports:
        print(f"\nShip: {report['ship']}")
        print(f"Fuel consumed: {report['fuel_used']:.2f} litres")
        print(f"CO2 emissions: {report['co2_kg']:.2f} kg")
        print(f"Fuel cost: Rs. {report['fuel_cost']:.2f}")

    print("\nTOTAL FLEET ANALYTICS")
    print("-" * 60)
    print(f"Total fuel: {fleet['total_fuel']:.2f} litres")
    print(f"Total CO2: {fleet['total_co2']:.2f} kg")
    print(f"Total CO2: {fleet['total_co2'] / 1000:.3f} tonnes")
    print(f"Estimated fuel cost: Rs. {fleet['total_cost']:.2f}")

    print("\nEMISSIONS-WEIGHTED ROUTE OPTIMIZATION")
    print("-" * 60)

    comparison = compare_routes(
        graph, "Singapore", "Rotterdam"
    )

    print("\nSHORTEST-DISTANCE ROUTE")
    print(" -> ".join(comparison["shortest_path"]))
    print(f"Distance: {comparison['shortest']['distance']:.2f} km")
    print(f"Estimated fuel: {comparison['shortest']['fuel']:.2f} L")
    print(f"Estimated CO2: {comparison['shortest']['co2']:.2f} kg")

    print("\nLOWEST-EMISSION ROUTE")
    print(" -> ".join(comparison["green_path"]))
    print(f"Distance: {comparison['green']['distance']:.2f} km")
    print(f"Estimated fuel: {comparison['green']['fuel']:.2f} L")
    print(f"Estimated CO2: {comparison['green']['co2']:.2f} kg")

    print("\nENVIRONMENTAL IMPROVEMENT")
    print(f"Estimated CO2 savings: {comparison['co2_savings']:.2f} kg")
    print(f"Estimated reduction: {comparison['savings_percent']:.2f}%")

    print("\nNOTE:")
    print("Fuel multipliers are illustrative simulation assumptions.")
    print("Results are not live vessel or real-world emission measurements.")


if __name__ == "__main__":
    main()
