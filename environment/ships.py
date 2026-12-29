from dataclasses import dataclass
from environment.logistics_network import build_network, find_route


@dataclass
class Ship:
    ship_id: str
    name: str
    current_port: str
    capacity_tons: float
    speed_kmph: float
    fuel_capacity_liters: float
    fuel_remaining_liters: float
    fuel_per_km: float
    status: str = "Available"


@dataclass
class Cargo:
    cargo_id: str
    origin: str
    destination: str
    weight_tons: float
    deadline_hours: float
    status: str = "Waiting"
    assigned_ship: str = "Not assigned"


SHIPS = [
    Ship("S001", "Ocean Titan", "Singapore", 12000, 32, 50000, 50000, 0.12),
    Ship("S002", "Blue Horizon", "Mumbai", 8000, 28, 40000, 40000, 0.10),
    Ship("S003", "Atlantic Star", "Rotterdam", 15000, 30, 60000, 60000, 0.13),
    Ship("S004", "Pacific Voyager", "Shanghai", 10000, 35, 50000, 50000, 0.11),
    Ship("S005", "Coastal Explorer", "Los Angeles", 6000, 25, 30000, 30000, 0.09),
]


CARGOS = [
    Cargo("C001", "Singapore", "Rotterdam", 8500, 400),
    Cargo("C002", "Mumbai", "Dubai", 4000, 100),
    Cargo("C003", "Rotterdam", "New York", 7000, 250),
    Cargo("C004", "Shanghai", "Los Angeles", 9000, 350),
    Cargo("C005", "Los Angeles", "Tokyo", 5000, 300),
]


def assign_cargo(ship, cargo, graph):

    if ship.status != "Available":
        return None

    if ship.current_port != cargo.origin:
        return None

    if cargo.weight_tons > ship.capacity_tons:
        return None

    route, distance = find_route(
        graph, cargo.origin, cargo.destination, "dijkstra"
    )

    required_fuel = distance * ship.fuel_per_km

    if required_fuel > ship.fuel_remaining_liters:
        return None

    estimated_hours = distance / ship.speed_kmph

    ship.fuel_remaining_liters -= required_fuel
    ship.status = "Assigned"

    cargo.status = "Assigned"
    cargo.assigned_ship = ship.name

    return {
        "route": route,
        "distance": distance,
        "fuel": required_fuel,
        "estimated_hours": estimated_hours
    }


def main():

    graph = build_network()

    print("SHIP AND CARGO MANAGEMENT SYSTEM")
    print("--------------------------------")
    print("Total ships:", len(SHIPS))
    print("Total cargo orders:", len(CARGOS))

    for cargo in CARGOS:

        print(f"\nCargo ID: {cargo.cargo_id}")
        print("Origin:", cargo.origin)
        print("Destination:", cargo.destination)
        print("Weight:", cargo.weight_tons, "tons")
        print("Deadline:", cargo.deadline_hours, "hours")

        assigned = False

        for ship in SHIPS:

            result = assign_cargo(ship, cargo, graph)

            if result:

                assigned = True

                print("Assigned ship:", ship.name)
                print("Route:", " -> ".join(result["route"]))
                print(f"Distance: {result['distance']:.2f} km")
                print(f"Fuel required: {result['fuel']:.2f} liters")
                print(f"Estimated time: {result['estimated_hours']:.2f} hours")

                if result["estimated_hours"] <= cargo.deadline_hours:
                    print("Deadline status: ON TIME (estimated)")
                else:
                    print("Deadline status: DELAY RISK")

                break

        if not assigned:
            print("Cargo status: WAITING - No suitable ship")

    print("\nSHIP STATUS SUMMARY")
    print("-------------------")

    for ship in SHIPS:
        print(
            ship.ship_id,
            "|", ship.name,
            "|", ship.status,
            "| Remaining fuel:",
            f"{ship.fuel_remaining_liters:.2f} liters"
        )


if __name__ == "__main__":
    main()
