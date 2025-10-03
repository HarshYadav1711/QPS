# Quick Start Guide

## Installation

1. **Clone the repository and navigate to the directory:**
   ```bash
   cd QPS
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **For GPU support (optional but recommended):**
   ```bash
   # For CUDA 11.8
   pip install torch --index-url https://download.pytorch.org/whl/cu118
   
   # Or for CUDA 12.1
   pip install torch --index-url https://download.pytorch.org/whl/cu121
   ```

## Basic Usage

### Example 1: Particle in a Box

```python
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer
import matplotlib.pyplot as plt

# Create 1D system
system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
system.add_infinite_well()

# Initialize wave packet
system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=50)

# Simulate with GPU acceleration
sim = Simulator(system, use_gpu=True)
results = sim.evolve(t_max=0.02, dt=1e-5, store_every=20)

# Visualize
viz = Visualizer(system)
viz.animate_wavefunction(results, filename="particle_in_box.mp4")
plt.show()
```

### Example 2: Double-Slit Experiment

```python
# Create 2D system
system = QuantumSystem(
    dimensions=2,
    x_min=-10, x_max=10, nx=512,
    y_min=-10, y_max=10, ny=512
)

# Add double-slit barrier
system.add_double_slit(
    slit_separation=2.0,
    slit_width=0.5,
    barrier_thickness=0.3,
    barrier_height=1000.0
)

# Initialize wave packet
system.initialize_gaussian_wavepacket(x0=-6.0, y0=0.0, sigma=1.0, k0=15.0)

# Simulate
sim = Simulator(system, use_gpu=True)
results = sim.evolve(t_max=1.5, dt=0.001, store_every=20)

# Animate
viz = Visualizer(system)
viz.animate_2d_probability(results, filename="double_slit.mp4")
```

### Example 3: Quantum Circuits and Bloch Sphere

```python
from src.quantum_circuits import Qubit, QuantumCircuit, plot_bloch_sphere

# Create qubits
q0 = Qubit(1, 0)  # |0⟩
q1 = Qubit(1/np.sqrt(2), 1/np.sqrt(2))  # |+⟩

# Visualize on Bloch sphere
plot_bloch_sphere([q0, q1], labels=['|0⟩', '|+⟩'])

# Create quantum circuit
circuit = QuantumCircuit(2)
circuit.hadamard(0)  # Create superposition
circuit.cnot(0, 1)   # Create entanglement (Bell state)

print(circuit.state)  # (|00⟩ + |11⟩)/√2
```

### Example 4: Quantum Tunneling

```python
# Create system with barrier
system = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=2048)
system.add_barrier(x_start=-0.5, x_end=0.5, height=0.5)

# Initialize wave packet approaching barrier
system.initialize_gaussian_wavepacket(x0=-5.0, sigma=0.5, k0=4.0)

# Simulate tunneling
sim = Simulator(system, use_gpu=True)
results = sim.evolve(t_max=5.0, dt=0.001, store_every=20)

# Animate
viz = Visualizer(system)
viz.animate_wavefunction(results, filename="tunneling.mp4")
```

## Running Examples

Run pre-built examples:

```bash
cd examples

# Particle in a box
python example_01_particle_in_box.py

# Harmonic oscillator
python example_02_harmonic_oscillator.py

# Quantum tunneling
python example_03_quantum_tunneling.py

# Double-slit experiment
python example_04_double_slit.py

# Entanglement
python example_05_entanglement.py

# Quantum circuits
python example_06_quantum_circuits.py
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_quantum_system.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## GPU Configuration

Check if GPU is available:

```python
from src.utils import print_system_info
from src.simulator import Simulator

print_system_info()
Simulator.check_gpu()
```

Output will show:
```
✓ GPU available: NVIDIA GeForce RTX 3090
  CUDA version: 11.8
  Memory: 24.00 GB
```

## Performance Tips

1. **Use GPU acceleration** for large grids (nx > 256)
2. **Optimize grid size**: Start small, increase as needed
3. **Adjust time step**: Smaller dt = more accurate but slower
4. **Store less frequently**: Use `store_every` parameter to reduce memory
5. **Use appropriate methods**: Split-step Fourier is fastest for most cases

## Common Issues

### Issue: GPU not detected
**Solution**: Install CUDA-enabled PyTorch:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Animation not saving
**Solution**: Install FFmpeg:
```bash
# Windows
choco install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Mac
brew install ffmpeg
```

### Issue: Memory error on large grids
**Solution**: Reduce grid size or use GPU:
```python
system = QuantumSystem(dimensions=2, nx=256, ny=256)  # Instead of 512x512
sim = Simulator(system, use_gpu=True)
```

## Next Steps

1. Explore example files in `examples/`
2. Read full documentation in `README.md`
3. Check `tests/` for more usage patterns
4. Modify potentials and initial conditions
5. Create custom simulations

## Advanced Features

### Custom Potentials

```python
def custom_potential(x):
    """Double well potential"""
    return 0.1 * (x**2 - 1)**2

system.add_custom_potential(custom_potential)
```

### Data Export

```python
from src.utils import save_data_hdf5

save_data_hdf5('simulation.h5', {
    'times': results['times'],
    'wavefunctions': results['wavefunctions'],
    'energies': results['energies'],
    'parameters': {
        'nx': system.nx,
        'dx': system.dx,
        'hbar': system.hbar
    }
})
```

### Interactive Visualization

```python
# Use Plotly for interactive plots
viz = Visualizer(system)
fig = viz.plot_2d_probability(use_plotly=True)
fig.show()  # Interactive 3D plot in browser
```

## Resources

- **Documentation**: `README.md`
- **Examples**: `examples/`
- **Tests**: `tests/`
- **API Reference**: See docstrings in source files

## Support

For questions or issues:
1. Check `README.md` for detailed information
2. Review example files
3. Run tests to verify installation
4. Open GitHub issue for bugs

Happy quantum computing! 🚀⚛️

