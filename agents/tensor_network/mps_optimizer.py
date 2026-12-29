import numpy as np


class MPSOptimizer:
    """
    Quantum-inspired Matrix Product State optimizer.

    Uses Tensor Train / MPS decomposition to compress
    a multi-dimensional logistics reward tensor.
    """

    def __init__(self, max_bond_dimension=4):
        self.max_bond_dimension = max_bond_dimension
        self.cores = []
        self.original_shape = None

    def fit(self, tensor):
        """Decompose a dense tensor into MPS cores using SVD."""

        tensor = np.asarray(tensor, dtype=float)

        if tensor.ndim < 2:
            raise ValueError("Tensor must have at least 2 dimensions.")

        self.original_shape = tensor.shape
        self.cores = []

        current = tensor
        left_rank = 1

        for axis in range(tensor.ndim - 1):
            current = current.reshape(
                left_rank * tensor.shape[axis], -1
            )

            u, singular_values, vh = np.linalg.svd(
                current, full_matrices=False
            )

            rank = min(
                self.max_bond_dimension,
                len(singular_values)
            )

            u = u[:, :rank]
            singular_values = singular_values[:rank]
            vh = vh[:rank, :]

            core = u.reshape(
                left_rank, tensor.shape[axis], rank
            )

            self.cores.append(core)

            current = np.diag(singular_values) @ vh
            left_rank = rank

        final_core = current.reshape(
            left_rank, tensor.shape[-1], 1
        )

        self.cores.append(final_core)

        return self

    def reconstruct(self):
        """Reconstruct an approximate dense tensor from MPS cores."""

        if not self.cores:
            raise ValueError("Call fit() before reconstruct().")

        result = self.cores[0]

        for core in self.cores[1:]:
            result = np.tensordot(
                result, core, axes=([-1], [0])
            )

        return result.reshape(self.original_shape)

    def predict(self, indices):
        """Evaluate the MPS tensor at selected feature indices."""

        if len(indices) != len(self.cores):
            raise ValueError("Number of indices must match tensor dimensions.")

        state = np.ones((1,))

        for core, index in zip(self.cores, indices):
            state = state @ core[:, index, :]

        return float(state.item())

    def parameter_count(self):
        """Count trainable values stored in MPS cores."""

        return sum(core.size for core in self.cores)


def build_logistics_reward_tensor():
    """
    Create a synthetic reward tensor.

    Dimensions:
    Distance, congestion, weather, fuel availability.

    Higher reward means a more desirable logistics state.
    """

    levels = np.linspace(0, 1, 4)

    tensor = np.zeros((4, 4, 4, 4))

    for i, distance in enumerate(levels):
        for j, congestion in enumerate(levels):
            for k, weather in enumerate(levels):
                for l, fuel_risk in enumerate(levels):

                    penalty = (
                        0.30 * distance
                        + 0.25 * congestion
                        + 0.25 * weather
                        + 0.20 * fuel_risk
                    )

                    tensor[i, j, k, l] = 1.0 - penalty

    return tensor


def run_experiment():
    print("=" * 60)
    print("QUANTUM-INSPIRED TENSOR NETWORK OPTIMIZATION")
    print("=" * 60)

    dense_tensor = build_logistics_reward_tensor()

    optimizer = MPSOptimizer(max_bond_dimension=4)
    optimizer.fit(dense_tensor)

    reconstructed = optimizer.reconstruct()

    dense_parameters = dense_tensor.size
    mps_parameters = optimizer.parameter_count()

    compression = (
        1 - mps_parameters / dense_parameters
    ) * 100

    error = np.linalg.norm(
        dense_tensor - reconstructed
    ) / np.linalg.norm(dense_tensor)

    print("\nMODEL INFORMATION")
    print("-" * 60)
    print("Tensor dimensions:", dense_tensor.shape)
    print("Dense parameters:", dense_parameters)
    print("MPS parameters:", mps_parameters)
    print("Maximum bond dimension:", optimizer.max_bond_dimension)

    print("\nCOMPRESSION RESULTS")
    print("-" * 60)
    print(f"Parameter reduction: {compression:.2f}%")
    print(f"Relative reconstruction error: {error:.8f}")

    print("\nSAMPLE LOGISTICS STATE")
    print("-" * 60)

    sample_indices = [1, 2, 1, 0]

    dense_score = dense_tensor[tuple(sample_indices)]
    mps_score = optimizer.predict(sample_indices)

    print("Feature indices:", sample_indices)
    print(f"Dense reward score: {dense_score:.6f}")
    print(f"MPS reward score: {mps_score:.6f}")

    print("\nEXPERIMENT COMPLETED")
    print("Note: This is a synthetic tensor-compression experiment.")
    print("It does not yet represent a trained shipping policy.")


if __name__ == "__main__":
    run_experiment()
