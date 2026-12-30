import numpy as np
import pytest

from agents.tensor_network.mps_optimizer import (
    MPSOptimizer,
    build_logistics_reward_tensor,
)


def test_reward_tensor_shape():
    tensor = build_logistics_reward_tensor()
    assert tensor.shape == (4, 4, 4, 4)


def test_reward_tensor_values_are_valid():
    tensor = build_logistics_reward_tensor()
    assert np.all(tensor >= 0)
    assert np.all(tensor <= 1)


def test_reward_tensor_is_deterministic():
    first = build_logistics_reward_tensor()
    second = build_logistics_reward_tensor()
    np.testing.assert_array_equal(first, second)


def test_fit_returns_optimizer():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    result = optimizer.fit(tensor)

    assert result is optimizer


def test_fit_creates_correct_number_of_cores():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    assert len(optimizer.cores) == tensor.ndim


def test_reconstruction_shape():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    reconstructed = optimizer.reconstruct()

    assert reconstructed.shape == tensor.shape


def test_reconstruction_accuracy():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer(max_bond_dimension=4)
    optimizer.fit(tensor)

    reconstructed = optimizer.reconstruct()

    np.testing.assert_allclose(
        reconstructed, tensor, rtol=1e-10, atol=1e-10
    )


def test_prediction_matches_dense_tensor():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    indices = [1, 2, 1, 0]

    assert optimizer.predict(indices) == pytest.approx(
        tensor[tuple(indices)]
    )


def test_parameter_count_is_positive():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    assert optimizer.parameter_count() > 0


def test_parameter_count_matches_cores():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    expected = sum(core.size for core in optimizer.cores)

    assert optimizer.parameter_count() == expected


def test_mps_compression():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    assert optimizer.parameter_count() < tensor.size


def test_reconstruct_before_fit_raises_error():
    optimizer = MPSOptimizer()

    with pytest.raises(ValueError, match="Call fit"):
        optimizer.reconstruct()


def test_one_dimensional_tensor_raises_error():
    optimizer = MPSOptimizer()

    with pytest.raises(ValueError, match="at least 2 dimensions"):
        optimizer.fit(np.array([1, 2, 3]))


def test_wrong_prediction_index_count_raises_error():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    with pytest.raises(ValueError, match="Number of indices"):
        optimizer.predict([1, 2])


def test_fit_supports_two_dimensional_tensor():
    tensor = np.arange(16, dtype=float).reshape(4, 4)
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    np.testing.assert_allclose(
        optimizer.reconstruct(), tensor, atol=1e-10
    )


def test_fit_supports_three_dimensional_tensor():
    tensor = np.arange(64, dtype=float).reshape(4, 4, 4)
    optimizer = MPSOptimizer()
    optimizer.fit(tensor)

    np.testing.assert_allclose(
        optimizer.reconstruct(), tensor, atol=1e-10
    )


def test_custom_bond_dimension():
    tensor = build_logistics_reward_tensor()
    optimizer = MPSOptimizer(max_bond_dimension=2)
    optimizer.fit(tensor)

    assert optimizer.max_bond_dimension == 2
    assert all(
        core.shape[-1] <= 2 for core in optimizer.cores[:-1]
    )
