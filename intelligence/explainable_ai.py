def explain_route_decision(
    route,
    metrics,
    weights,
    alternative_route=None,
    alternative_metrics=None
):
    explanations = []

    explanations.append("EXPLAINABLE AI - ROUTE DECISION")
    explanations.append("=" * 55)

    explanations.append("\nSELECTED ROUTE")
    explanations.append(" -> ".join(route))

    explanations.append("\nOBJECTIVE PRIORITIES")

    for objective, weight in weights.items():
        explanations.append(
            f"{objective.title():15}: {weight * 100:.1f}%"
        )

    explanations.append("\nROUTE PERFORMANCE")

    for metric, value in metrics.items():
        explanations.append(
            f"{metric.replace('_', ' ').title():25}: {value:.3f}"
        )

    explanations.append("\nWHY THIS ROUTE WAS SELECTED")

    explanations.append(
        "The optimizer evaluated candidate shipping routes "
        "using multiple objectives."
    )

    explanations.append(
        "The selected route received the highest score "
        "from the current quantum-inspired MPS scoring model."
    )

    explanations.append(
        "The objective weights determine the relative importance "
        "of distance, fuel, carbon, weather and congestion."
    )

    if alternative_route and alternative_metrics:
        explanations.append("\nCLASSICAL ROUTE COMPARISON")

        explanations.append(
            "Classical route: " + " -> ".join(alternative_route)
        )

        explanations.append("\nMETRIC COMPARISON")

        for key in metrics:
            if key in alternative_metrics:
                explanations.append(
                    f"{key}: MPS={metrics[key]:.3f}, "
                    f"Classical={alternative_metrics[key]:.3f}"
                )

    explanations.append("\nIMPORTANT LIMITATION")

    explanations.append(
        "This explanation describes the implemented synthetic "
        "MPS route-scoring model. It is not a trained reinforcement "
        "learning policy or a causal explanation."
    )

    return "\n".join(explanations)


if __name__ == "__main__":
    example_metrics = {
        "distance_km": 9307.36,
        "fuel_liters": 1103.38,
        "carbon_kg": 2957.06,
        "weather_risk": 0.50,
        "congestion": 0.33
    }

    example_weights = {
        "distance": 0.30,
        "fuel": 0.20,
        "carbon": 0.20,
        "weather": 0.15,
        "congestion": 0.15
    }

    print(
        explain_route_decision(
            ["Singapore", "Mumbai", "Dubai", "Rotterdam"],
            example_metrics,
            example_weights
        )
    )
