"""
Cargo Delay Prediction
Machine learning prototype using synthetic training data.
"""

import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_absolute_error

BASE_FEATURES = [
    "distance_km",
    "ship_speed_kmph",
    "cargo_weight_tons",
    "weather_severity",
    "port_congestion",
    "fuel_availability"
]

CLASSIFIER_FEATURES = BASE_FEATURES + ["deadline_hours"]


def generate_training_data(samples=3000, random_state=42):
    rng = np.random.default_rng(random_state)

    distance = rng.uniform(500, 25000, samples)
    speed = rng.uniform(18, 40, samples)
    weight = rng.uniform(500, 15000, samples)
    weather = rng.integers(0, 6, samples)
    congestion = rng.uniform(0, 1, samples)
    fuel = rng.uniform(0.4, 1.0, samples)

    travel_time = distance / speed

    estimated_time = (
        travel_time
        + weather * 3.0
        + congestion * 30.0
        + (1 - fuel) * 40.0
        + (weight / 15000) * 8.0
    )

    deadline = travel_time * rng.uniform(0.85, 1.35, samples)

    delayed = (estimated_time > deadline).astype(int)

    return pd.DataFrame({
        "distance_km": distance,
        "ship_speed_kmph": speed,
        "cargo_weight_tons": weight,
        "weather_severity": weather,
        "port_congestion": congestion,
        "fuel_availability": fuel,
        "estimated_delivery_hours": estimated_time,
        "deadline_hours": deadline,
        "delayed": delayed
    })


def train_models():
    data = generate_training_data()

    # Classifier receives deadline because delay depends on it.
    X_classifier = data[CLASSIFIER_FEATURES]
    y_classifier = data["delayed"]

    X_train, X_test, y_train, y_test = train_test_split(
        X_classifier,
        y_classifier,
        test_size=0.2,
        random_state=42,
        stratify=y_classifier
    )

    classifier = RandomForestClassifier(
        n_estimators=150,
        max_depth=10,
        random_state=42,
        class_weight="balanced"
    )

    classifier.fit(X_train, y_train)

    predictions = classifier.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    # Regressor predicts delivery time from operational conditions.
    X_reg = data[BASE_FEATURES]
    y_reg = data["estimated_delivery_hours"]

    X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(
        X_reg,
        y_reg,
        test_size=0.2,
        random_state=42
    )

    regressor = RandomForestRegressor(
        n_estimators=150,
        max_depth=10,
        random_state=42
    )

    regressor.fit(X_train_reg, y_train_reg)

    time_predictions = regressor.predict(X_test_reg)
    mae = mean_absolute_error(y_test_reg, time_predictions)

    return classifier, regressor, accuracy, mae, data


def predict_shipment(
    classifier,
    regressor,
    distance_km,
    ship_speed_kmph,
    cargo_weight_tons,
    weather_severity,
    port_congestion,
    fuel_availability,
    deadline_hours
):
    shipment = {
        "distance_km": distance_km,
        "ship_speed_kmph": ship_speed_kmph,
        "cargo_weight_tons": cargo_weight_tons,
        "weather_severity": weather_severity,
        "port_congestion": port_congestion,
        "fuel_availability": fuel_availability
    }

    regression_input = pd.DataFrame(
        [shipment], columns=BASE_FEATURES
    )

    classification_input = pd.DataFrame(
        [{**shipment, "deadline_hours": deadline_hours}],
        columns=CLASSIFIER_FEATURES
    )

    predicted_time = float(regressor.predict(regression_input)[0])

    probabilities = classifier.predict_proba(classification_input)[0]
    delay_probability = float(
        probabilities[list(classifier.classes_).index(1)]
    )

    predicted_delay = bool(
        classifier.predict(classification_input)[0]
    )

    if delay_probability < 0.35:
        risk = "LOW"
    elif delay_probability < 0.65:
        risk = "MEDIUM"
    else:
        risk = "HIGH"

    return {
        "predicted_delivery_hours": predicted_time,
        "deadline_hours": deadline_hours,
        "delay_probability": delay_probability,
        "risk": risk,
        "predicted_delay": predicted_delay,
        "time_based_late": predicted_time > deadline_hours
    }


def main():
    print("=" * 60)
    print("MACHINE LEARNING - CARGO DELAY PREDICTION")
    print("=" * 60)

    classifier, regressor, accuracy, mae, data = train_models()

    print("\nMODEL TRAINING RESULTS")
    print("-" * 60)
    print("Synthetic training samples:", len(data))
    print(f"Classifier test accuracy: {accuracy * 100:.2f}%")
    print(f"Regression MAE: {mae:.2f} hours")

    print("\nSAMPLE SHIPMENT PREDICTION")
    print("-" * 60)

    result = predict_shipment(
        classifier,
        regressor,
        distance_km=9307.36,
        ship_speed_kmph=32,
        cargo_weight_tons=8500,
        weather_severity=3,
        port_congestion=0.7,
        fuel_availability=0.9,
        deadline_hours=400
    )

    print(
        f"Predicted delivery time: "
        f"{result['predicted_delivery_hours']:.2f} hours"
    )
    print(f"Deadline: {result['deadline_hours']:.2f} hours")
    print(
        f"ML delay probability: "
        f"{result['delay_probability'] * 100:.2f}%"
    )
    print("ML delay prediction:", "YES" if result["predicted_delay"] else "NO")
    print("ML risk category:", result["risk"])
    print(
        "Regression deadline comparison:",
        "LATE" if result["time_based_late"] else "ON TIME"
    )

    print("\nNOTE: Training data is synthetic.")
    print("These metrics do not establish real-world accuracy.")
    print("Classifier and regression outputs are separate model estimates.")


if __name__ == "__main__":
    main()
