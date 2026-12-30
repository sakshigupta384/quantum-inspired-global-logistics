import pytest
import pandas as pd

from intelligence.delay_prediction import (
    BASE_FEATURES,
    CLASSIFIER_FEATURES,
    generate_training_data,
    train_models,
    predict_shipment,
)


def test_training_data_default_sample_count():
    data = generate_training_data()
    assert len(data) == 3000


def test_training_data_custom_sample_count():
    data = generate_training_data(samples=500)
    assert len(data) == 500


def test_training_data_required_columns():
    data = generate_training_data()
    expected = BASE_FEATURES + [
        "estimated_delivery_hours",
        "deadline_hours",
        "delayed",
    ]
    assert list(data.columns) == expected


def test_training_data_is_reproducible():
    first = generate_training_data(samples=100)
    second = generate_training_data(samples=100)
    pd.testing.assert_frame_equal(first, second)


def test_training_data_values_are_valid():
    data = generate_training_data(samples=500)

    assert data["distance_km"].between(500, 25000).all()
    assert data["ship_speed_kmph"].between(18, 40).all()
    assert data["cargo_weight_tons"].between(500, 15000).all()
    assert data["weather_severity"].between(0, 5).all()
    assert data["port_congestion"].between(0, 1).all()
    assert data["fuel_availability"].between(0.4, 1).all()
    assert set(data["delayed"].unique()).issubset({0, 1})


@pytest.fixture(scope="module")
def trained_models():
    return train_models()


def test_model_training_returns_expected_values(trained_models):
    classifier, regressor, accuracy, mae, data = trained_models

    assert classifier is not None
    assert regressor is not None
    assert 0 <= accuracy <= 1
    assert mae >= 0
    assert len(data) == 3000


def test_classifier_and_regressor_have_expected_features(trained_models):
    classifier, regressor, accuracy, mae, data = trained_models

    assert list(classifier.feature_names_in_) == CLASSIFIER_FEATURES
    assert list(regressor.feature_names_in_) == BASE_FEATURES


def test_shipment_prediction_output_structure(trained_models):
    classifier, regressor, accuracy, mae, data = trained_models

    result = predict_shipment(
        classifier, regressor,
        distance_km=9307.36,
        ship_speed_kmph=32,
        cargo_weight_tons=8500,
        weather_severity=3,
        port_congestion=0.7,
        fuel_availability=0.9,
        deadline_hours=400,
    )

    expected_keys = {
        "predicted_delivery_hours",
        "deadline_hours",
        "delay_probability",
        "risk",
        "predicted_delay",
        "time_based_late",
    }

    assert set(result.keys()) == expected_keys


def test_shipment_prediction_values_are_valid(trained_models):
    classifier, regressor, accuracy, mae, data = trained_models

    result = predict_shipment(
        classifier, regressor,
        distance_km=9307.36,
        ship_speed_kmph=32,
        cargo_weight_tons=8500,
        weather_severity=3,
        port_congestion=0.7,
        fuel_availability=0.9,
        deadline_hours=400,
    )

    assert result["predicted_delivery_hours"] > 0
    assert result["deadline_hours"] == 400
    assert 0 <= result["delay_probability"] <= 1
    assert result["risk"] in {"LOW", "MEDIUM", "HIGH"}
    assert isinstance(result["predicted_delay"], bool)
    assert isinstance(result["time_based_late"], bool)


def test_prediction_is_reproducible(trained_models):
    classifier, regressor, accuracy, mae, data = trained_models

    arguments = {
        "distance_km": 9307.36,
        "ship_speed_kmph": 32,
        "cargo_weight_tons": 8500,
        "weather_severity": 3,
        "port_congestion": 0.7,
        "fuel_availability": 0.9,
        "deadline_hours": 400,
    }

    first = predict_shipment(classifier, regressor, **arguments)
    second = predict_shipment(classifier, regressor, **arguments)

    assert first == second
