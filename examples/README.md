# Quantum Particle Simulator - Examples

This directory contains comprehensive examples demonstrating the capabilities of the Quantum Particle Simulator.

## 📁 Example Files

### 1. Particle in a Box (`example_01_particle_in_box.py`)
**Topics**: Energy eigenstates, time evolution, ground state calculation

**What it demonstrates**:
- Energy eigenstates of infinite potential well
- Time evolution of Gaussian wave packet
- Ground state via imaginary time evolution
- Comparison with analytical solutions

**Run time**: ~30 seconds

```bash
python example_01_particle_in_box.py
```

**Output**:
- `eigenstates.png` - First three energy eigenstates
- `energy_conservation.png` - Energy and probability conservation
- `particle_in_box.mp4` - Animation of wave packet evolution
- `ground_state.png` - Numerical vs analytical ground state

---

### 2. Harmonic Oscillator (`example_02_harmonic_oscillator.py`)
**Topics**: Quantum harmonic oscillator, energy levels, coherent states

**What it demonstrates**:
- Energy levels of harmonic oscillator
- Ground state and excited states
- Coherent state (displaced Gaussian)
- Classical oscillation of expectation value

**Run time**: ~2 minutes

```bash
python example_02_harmonic_oscillator.py
```

**Output**:
- `harmonic_oscillator_states.png` - First five energy eigenstates
- `coherent_state_oscillation.png` - Position expectation vs time
- `coherent_state.mp4` - Animation of coherent state

---

### 3. Quantum Tunneling (`example_03_quantum_tunneling.py`)
**Topics**: Barrier penetration, transmission coefficient, energy dependence

**What it demonstrates**:
- Wave packet tunneling through potential barrier
- Transmission and reflection coefficients
- Energy-dependent tunneling probability
- Quantum vs classical behavior

**Run time**: ~3 minutes

```bash
python example_03_quantum_tunneling.py
```

**Output**:
- `tunneling_energy.png` - Energy and probability conservation
- `quantum_tunneling.mp4` - Animation of tunneling process
- `tunneling_vs_energy.png` - Transmission coefficient vs energy

---

### 4. Double-Slit Experiment (`example_04_double_slit.py`)
**Topics**: Wave-particle duality, interference, diffraction

**What it demonstrates**:
- Famous double-slit experiment
- Wave interference patterns
- 2D quantum simulation
- Comparison with single-slit diffraction

**Run time**: ~5 minutes (2D simulation)

```bash
python example_04_double_slit.py
```

**Output**:
- `double_slit_initial.png` - Initial wave packet
- `double_slit_final.png` - Final probability distribution
- `double_slit.mp4` - Animation of wave propagation
- `interference_pattern.png` - Interference fringes
- `single_slit_final.png` - Single slit for comparison

---

### 5. Quantum Entanglement (`example_05_entanglement.py`)
**Topics**: Bell states, entanglement entropy, EPR correlations

**What it demonstrates**:
- Four Bell states (|Φ⁺⟩, |Φ⁻⟩, |Ψ⁺⟩, |Ψ⁻⟩)
- Entanglement entropy calculation
- Separable vs entangled states
- Reduced density matrices

**Run time**: ~1 minute

```bash
python example_05_entanglement.py
```

**Output**:
- `bell_states.png` - Joint probability for all Bell states
- `separable_vs_entangled.png` - Comparison of states
- `reduced_density_matrices.png` - Reduced density matrix visualization

---

### 6. Quantum Circuits (`example_06_quantum_circuits.py`)
**Topics**: Qubits, quantum gates, Bloch sphere

**What it demonstrates**:
- Qubit representation on Bloch sphere
- Rotation gates (Rx, Ry, Rz)
- Standard gates (H, X, Y, Z, S, T)
- Bell state creation via circuit
- Quantum interference

**Run time**: ~30 seconds

```bash
python example_06_quantum_circuits.py
```

**Output**:
- `bloch_sphere.png` - Various qubit states on Bloch sphere
- `qubit_rotations.png` - Rotation trajectories
- `quantum_gates.png` - Effect of different gates
- `bell_state_circuit.png` - Bell state creation process
- `quantum_interference.png` - Quantum interference demonstration

---

## 🎯 How to Use

### Run All Examples
```bash
# Run all examples sequentially
for file in example_*.py; do python $file; done
```

### Run Individual Example
```bash
cd examples
python example_01_particle_in_box.py
```

### Modify Parameters
Edit the example files to change:
- Grid resolution (`nx`, `ny`, `nz`)
- Time parameters (`t_max`, `dt`)
- Physical parameters (`hbar`, `mass`, `omega`)
- Potential parameters (barrier height, slit width, etc.)
- Initial conditions (wave packet position, momentum)

### Example Modification
```python
# In example_01_particle_in_box.py
# Change wave packet parameters
system.initialize_gaussian_wavepacket(
    x0=0.7,      # Center position (was 0.3)
    sigma=0.1,   # Width (was 0.05)
    k0=100       # Momentum (was 50)
)
```

## 📊 Expected Outputs

Each example generates:
1. **PNG images** - Static plots and visualizations
2. **MP4 videos** - Animations of quantum evolution (requires FFmpeg)
3. **Console output** - Numerical results and statistics

### Output Location
All outputs are saved in the `examples/` directory where the script is run.

### File Sizes
- PNG images: ~50-200 KB each
- MP4 videos: ~500 KB - 5 MB each
- Total for all examples: ~20-50 MB

## 🚀 Performance Tips

### For Faster Execution
1. **Reduce grid size**: `nx=256` instead of `nx=512`
2. **Use fewer timesteps**: Increase `store_every` parameter
3. **Enable GPU**: `sim = Simulator(system, use_gpu=True)`
4. **Shorter simulation time**: Reduce `t_max`

### For Better Quality
1. **Increase grid size**: `nx=1024` or higher
2. **Smaller time step**: Reduce `dt`
3. **More frames**: Reduce `store_every`
4. **Higher DPI**: `plt.savefig('plot.png', dpi=300)`

## 📚 Learning Path

### Beginner
1. Start with **Example 1** (Particle in a Box)
   - Simplest quantum system
   - Clear analytical solutions
   - Good for understanding basics

2. Then **Example 6** (Quantum Circuits)
   - Visual Bloch sphere
   - Discrete quantum states
   - Interactive understanding

### Intermediate
3. **Example 2** (Harmonic Oscillator)
   - More complex potential
   - Multiple energy levels
   - Coherent states

4. **Example 3** (Quantum Tunneling)
   - Quantum vs classical behavior
   - Probability interpretation
   - Energy dependence

### Advanced
5. **Example 4** (Double-Slit)
   - 2D simulation
   - Wave-particle duality
   - Interference patterns

6. **Example 5** (Entanglement)
   - Two-particle systems
   - Non-classical correlations
   - Quantum information

## 🔧 Troubleshooting

### FFmpeg Not Found
**Problem**: Animation saving fails  
**Solution**: 
```bash
# Windows
choco install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Mac
brew install ffmpeg
```

### GPU Not Detected
**Problem**: Simulations slow despite having GPU  
**Solution**:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### Out of Memory
**Problem**: Large 2D/3D simulations crash  
**Solution**:
- Reduce grid size: `nx=256` instead of `nx=512`
- Use GPU: `use_gpu=True`
- Store fewer frames: Increase `store_every`

### Import Errors
**Problem**: Cannot import modules  
**Solution**:
```bash
cd ..  # Go to QPS root directory
python examples/example_01_particle_in_box.py
```

## 📖 Additional Resources

### Documentation
- **Main README**: `../README.md`
- **Quick Start**: `../QUICKSTART.md`
- **Features**: `../FEATURES.md`

### Source Code
- **QuantumSystem**: `../src/quantum_system.py`
- **Simulator**: `../src/simulator.py`
- **Visualizer**: `../src/visualizer.py`

### Tests
- See `../tests/` for more usage examples
- Run tests: `pytest ../tests/ -v`

## 🎓 Educational Use

These examples are designed for:
- **Quantum mechanics courses** - Visual demonstrations
- **Computational physics labs** - Hands-on coding
- **Research projects** - Starting point for custom simulations
- **Self-study** - Learn quantum mechanics through coding

### Suggested Assignments
1. Modify initial conditions and observe changes
2. Implement custom potentials
3. Calculate and plot additional observables
4. Compare numerical and analytical results
5. Explore parameter dependence

## 🤝 Contributing Examples

Want to add your own example?

1. Follow the naming convention: `example_XX_description.py`
2. Include comprehensive comments
3. Print useful information to console
4. Save visualization outputs
5. Document what it demonstrates
6. Test that it runs successfully

Example template:
```python
"""
Example N: Title

Demonstrates:
- Feature 1
- Feature 2
"""

import sys
sys.path.append('..')

from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer

def main():
    print("="*60)
    print("Example N: Title")
    print("="*60)
    
    # Your code here
    
if __name__ == "__main__":
    main()
```

## 📞 Support

For questions about examples:
1. Check comments in the example files
2. Review main documentation (`../README.md`)
3. Look at test files for more patterns
4. Modify and experiment!

---

**Happy quantum computing!** ⚛️🚀

