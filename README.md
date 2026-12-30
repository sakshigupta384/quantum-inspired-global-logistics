# Quantum-Inspired Deep Reinforcement Learning for Global Logistics

## Project Overview

This project demonstrates an intelligent global logistics optimization platform that combines classical graph algorithms, quantum-inspired tensor network techniques, predictive analytics, and interactive visualization.

The system models a global shipping network and explores route optimization under multiple operational objectives, including distance, fuel consumption, carbon emissions, weather conditions, and port congestion.

**Important:** The quantum-inspired component uses classical tensor-network and Matrix Product State (MPS) techniques. It does not require quantum hardware.

## Key Features

1. **Global Shipping Network**
   - 15 global ports
   - 18 shipping connections
   - Network graph visualization
   - Dijkstra and A* route planning

2. **Fleet and Cargo Management**
   - Ship information
   - Cargo assignment
   - Estimated delivery time and fuel consumption

3. **Quantum-Inspired Optimization**
   - Matrix Product State (MPS) representation
   - Tensor decomposition using SVD
   - Multi-objective route scoring
   - Dense versus compressed parameter comparison

4. **Predictive Analytics**
   - Random Forest classification
   - Delivery delay probability
   - Estimated delivery time
   - Risk categorization

5. **Environmental Analytics**
   - Fuel consumption estimates
   - Carbon emission calculations
   - Green route comparison

6. **Weather and Disaster Simulation**
   - Severe weather scenarios
   - Port closures
   - Shipping route disruptions
   - Alternative route planning

7. **Advanced Visualization**
   - Global 3D-style network visualization
   - Animated ship tracking
   - Port congestion heatmap
   - Shipment activity center

8. **AI Route Recommendation**
   - Multi-objective route scoring
   - Congestion-aware route recommendations

9. **Performance Benchmarking and Explainability**
   - Classical versus MPS comparisons
   - Parameter reduction analysis
   - Explainable optimization results

## Technology Stack

- Python
- NumPy
- Pandas
- PyTorch
- TensorNetwork
- NetworkX
- Scikit-learn
- Gymnasium
- Streamlit
- Plotly

## Project Structure

```text
quantum-inspired-global-logistics/
│
├── agents/
│   ├── classical/
│   ├── maddpg/
│   └── tensor_network/
│
├── app/
│   ├── components/
│   ├── pages/
│   └── dashboard.py
│
├── environment/
├── evaluation/
├── intelligence/
├── simulation/
├── visualization/
├── data/
├── training/
├── tests/
├── docs/
├── models/
├── results/
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/sakshigupta384/quantum-inspired-global-logistics.git
```

Move into the project directory:

```bash
cd quantum-inspired-global-logistics
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Install dependencies:

```bash
python -m pip install numpy pandas torch gymnasium networkx scikit-learn streamlit plotly tensornetwork
```

## Run the Dashboard

```bash
python -m streamlit run app/dashboard.py
```

Open the local URL displayed in the terminal.

## Example Results

- Global network: 15 ports and 18 connections.
- MPS multi-objective representation: 224 parameters versus 1024 dense parameters in the tested example.
- Parameter reduction: 78.12%.
- Delay prediction classifier accuracy: 77.50% on the synthetic test dataset.
- Delay prediction regression MAE: 9.50 hours on the synthetic test dataset.
- Disaster simulation demonstrates alternative route planning.

These results are from illustrative simulations and synthetic datasets, not live shipping operations.

## Important Research Limitations

- The logistics data and operational scenarios are simulated.
- The delay prediction model uses synthetic training data.
- The MPS optimizer demonstrates tensor-network compression and scoring; it is not a fully trained reinforcement-learning policy.
- A complete trained MADDPG-to-MPS multi-agent reinforcement-learning pipeline is not yet integrated.
- Benchmark results depend on the tested implementation and hardware.

## Future Scope

- Train and integrate a complete multi-agent reinforcement-learning system.
- Integrate real-world shipping, weather, and port datasets.
- Improve MPS-based policy learning.
- Add real-time vessel tracking.
- Deploy the platform as a cloud-based logistics decision-support system.

## Author

**Sakshi Gupta**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: https://github.com/sakshigupta384

---

**Project:** Quantum-Inspired Deep Reinforcement Learning for Global Logistics

**Year:** 2026
