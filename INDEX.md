# Quantum Particle Simulator (QPS) - Documentation Index

## 📖 Quick Navigation

### Getting Started
1. **[README.md](README.md)** - Main documentation (start here!)
   - Installation instructions
   - Feature overview
   - Quick examples
   - Performance benchmarks

2. **[QUICKSTART.md](QUICKSTART.md)** - Step-by-step guide
   - Installation walkthrough
   - Basic usage examples
   - Common issues and solutions
   - Advanced features

3. **[verify_installation.py](verify_installation.py)** - Installation checker
   ```bash
   python verify_installation.py
   ```

4. **[demo.py](demo.py)** - Quick demo script
   ```bash
   python demo.py
   ```

### Documentation
- **[FEATURES.md](FEATURES.md)** - Complete feature list and technical details
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Project overview and deliverables
- **[LICENSE](LICENSE)** - MIT License

### Source Code (`src/`)
1. **[quantum_system.py](src/quantum_system.py)** (590 lines)
   - `QuantumSystem` class
   - Grid management
   - Operators and potentials
   - Expectation values

2. **[simulator.py](src/simulator.py)** (400 lines)
   - `Simulator` class (GPU/CPU)
   - `TwoParticleSimulator` class
   - Time evolution methods
   - Ground state finder

3. **[visualizer.py](src/visualizer.py)** (480 lines)
   - `Visualizer` class
   - Static and interactive plots
   - Animation generation
   - Data visualization

4. **[quantum_circuits.py](src/quantum_circuits.py)** (520 lines)
   - `Qubit` class
   - `QuantumCircuit` class
   - Quantum gates
   - Bloch sphere visualization

5. **[utils.py](src/utils.py)** (210 lines)
   - Helper functions
   - GPU utilities
   - Data export/import
   - System information

### Examples (`examples/`)
1. **[example_01_particle_in_box.py](examples/example_01_particle_in_box.py)**
   - Energy eigenstates
   - Time evolution
   - Ground state calculation

2. **[example_02_harmonic_oscillator.py](examples/example_02_harmonic_oscillator.py)**
   - Energy levels
   - Coherent states
   - Classical oscillation

3. **[example_03_quantum_tunneling.py](examples/example_03_quantum_tunneling.py)**
   - Barrier penetration
   - Transmission coefficients
   - Energy dependence

4. **[example_04_double_slit.py](examples/example_04_double_slit.py)**
   - 2D interference
   - Single vs double slit
   - Diffraction patterns

5. **[example_05_entanglement.py](examples/example_05_entanglement.py)**
   - Bell states
   - Entanglement entropy
   - Reduced density matrices

6. **[example_06_quantum_circuits.py](examples/example_06_quantum_circuits.py)**
   - Qubit operations
   - Quantum gates
   - Bloch sphere
   - Circuit simulation

### Tests (`tests/`)
1. **[test_quantum_system.py](tests/test_quantum_system.py)**
   - System initialization tests
   - Wavefunction tests
   - Operator tests

2. **[test_simulator.py](tests/test_simulator.py)**
   - Evolution tests
   - Conservation tests
   - GPU/CPU comparison

3. **[test_accuracy.py](tests/test_accuracy.py)**
   - Convergence tests
   - Analytical comparisons
   - Symmetry tests

## 🎯 Use Cases

### Learning Quantum Mechanics
→ Start with [QUICKSTART.md](QUICKSTART.md)  
→ Run [example_01_particle_in_box.py](examples/example_01_particle_in_box.py)  
→ Explore [example_04_double_slit.py](examples/example_04_double_slit.py)

### Research & Development
→ Read [FEATURES.md](FEATURES.md) for capabilities  
→ Check [tests/](tests/) for usage patterns  
→ Customize examples for your research

### Teaching & Demos
→ Run [demo.py](demo.py) for quick visualization  
→ Use examples in lectures  
→ Modify parameters interactively

### Software Development
→ Review [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)  
→ Read source code documentation  
→ Run tests with `pytest tests/ -v`

## 📚 Documentation by Topic

### Installation & Setup
- [README.md § Installation](README.md#installation)
- [QUICKSTART.md § Installation](QUICKSTART.md#installation)
- [verify_installation.py](verify_installation.py)

### Basic Usage
- [QUICKSTART.md § Basic Usage](QUICKSTART.md#basic-usage)
- [demo.py](demo.py)
- [examples/example_01_particle_in_box.py](examples/example_01_particle_in_box.py)

### GPU Acceleration
- [README.md § GPU Setup](README.md#gpu-setup)
- [QUICKSTART.md § GPU Configuration](QUICKSTART.md#gpu-configuration)
- [FEATURES.md § GPU Acceleration](FEATURES.md#2-gpu-acceleration-)

### Quantum Systems
- [src/quantum_system.py](src/quantum_system.py) - Implementation
- [FEATURES.md § Dimensional Support](FEATURES.md#dimensional-support)
- [examples/](examples/) - Usage examples

### Visualization
- [src/visualizer.py](src/visualizer.py) - Implementation
- [FEATURES.md § Visualization](FEATURES.md#4-visualization-)
- [examples/](examples/) - Examples with plots

### Quantum Circuits
- [src/quantum_circuits.py](src/quantum_circuits.py) - Implementation
- [examples/example_06_quantum_circuits.py](examples/example_06_quantum_circuits.py)
- [FEATURES.md § Quantum Circuits](FEATURES.md#5-quantum-circuits-)

### Testing
- [tests/](tests/) - All tests
- [README.md § Testing](README.md#testing)
- [PROJECT_SUMMARY.md § Testing](PROJECT_SUMMARY.md#-testing--validation)

### Performance
- [README.md § Performance Notes](README.md#performance-notes)
- [FEATURES.md § Performance](FEATURES.md#-performance-characteristics)
- [PROJECT_SUMMARY.md § Performance](PROJECT_SUMMARY.md#-performance-metrics)

## 🔍 Find Information By...

### By Task
| Task | Document |
|------|----------|
| Install the package | [README.md](README.md), [QUICKSTART.md](QUICKSTART.md) |
| Run first simulation | [QUICKSTART.md](QUICKSTART.md), [demo.py](demo.py) |
| Setup GPU | [README.md § GPU Setup](README.md#gpu-setup) |
| Create custom potential | [src/quantum_system.py](src/quantum_system.py) docstrings |
| Visualize results | [src/visualizer.py](src/visualizer.py), [examples/](examples/) |
| Run tests | [tests/](tests/), `pytest tests/ -v` |
| Understand physics | [examples/](examples/), comments in code |
| Performance optimization | [FEATURES.md](FEATURES.md#-performance-characteristics) |

### By Physics Topic
| Topic | Example File |
|-------|--------------|
| Particle in a box | [example_01_particle_in_box.py](examples/example_01_particle_in_box.py) |
| Harmonic oscillator | [example_02_harmonic_oscillator.py](examples/example_02_harmonic_oscillator.py) |
| Quantum tunneling | [example_03_quantum_tunneling.py](examples/example_03_quantum_tunneling.py) |
| Wave interference | [example_04_double_slit.py](examples/example_04_double_slit.py) |
| Entanglement | [example_05_entanglement.py](examples/example_05_entanglement.py) |
| Qubits & gates | [example_06_quantum_circuits.py](examples/example_06_quantum_circuits.py) |

### By Code Component
| Component | File | Description |
|-----------|------|-------------|
| System setup | [quantum_system.py](src/quantum_system.py) | Grid, potential, operators |
| Time evolution | [simulator.py](src/simulator.py) | GPU/CPU simulation |
| Visualization | [visualizer.py](src/visualizer.py) | Plots and animations |
| Quantum gates | [quantum_circuits.py](src/quantum_circuits.py) | Qubits and circuits |
| Utilities | [utils.py](src/utils.py) | Helper functions |

## 📖 Reading Order

### For Beginners
1. [README.md](README.md) - Overview
2. [QUICKSTART.md](QUICKSTART.md) - Get started
3. Run [demo.py](demo.py)
4. Try [example_01_particle_in_box.py](examples/example_01_particle_in_box.py)
5. Explore other examples

### For Researchers
1. [FEATURES.md](FEATURES.md) - Capabilities
2. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Technical details
3. [tests/](tests/) - Validation
4. Source code ([src/](src/)) - Implementation
5. Customize for your research

### For Developers
1. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Architecture
2. Source code ([src/](src/)) - Implementation
3. [tests/](tests/) - Test suite
4. [examples/](examples/) - Usage patterns
5. Contribute improvements

### For Educators
1. [README.md](README.md) - Overview
2. [demo.py](demo.py) - Quick demo
3. [examples/](examples/) - Teaching materials
4. [FEATURES.md](FEATURES.md) - Educational value
5. Adapt for your course

## 🚀 Quick Commands

```bash
# Verify installation
python verify_installation.py

# Run demo
python demo.py

# Run example
cd examples
python example_01_particle_in_box.py

# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_quantum_system.py -v

# Install dependencies
pip install -r requirements.txt

# Install with GPU support
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

## 📊 Project Statistics

- **Total Lines of Code**: ~2,200 lines (well-documented Python)
- **Source Files**: 5 core modules
- **Example Scripts**: 6 comprehensive examples
- **Test Cases**: 40+ unit tests
- **Documentation**: 1,000+ lines across 5 documents
- **Features Implemented**: 50+ major features
- **Physics Simulations**: 1D, 2D, 3D quantum systems

## 🎯 Project Status

✅ **COMPLETE** - All deliverables implemented and tested!

### Implemented
- ✅ Core quantum physics engine
- ✅ GPU acceleration (PyTorch/CUDA)
- ✅ 1D/2D/3D simulations
- ✅ Multiple potentials
- ✅ Visualization (static & animated)
- ✅ Quantum circuits
- ✅ Entanglement
- ✅ Comprehensive tests
- ✅ Extensive documentation

### Ready For
- Research projects
- Educational use
- Algorithm development
- Publication-quality results
- Production deployment

## 🆘 Getting Help

1. **Quick start**: [QUICKSTART.md](QUICKSTART.md)
2. **Examples**: [examples/](examples/)
3. **API docs**: Docstrings in [src/](src/)
4. **Tests**: [tests/](tests/) for usage patterns
5. **Issues**: Check documentation first

## 📞 Contact & Contribution

- **License**: MIT (see [LICENSE](LICENSE))
- **Contributions**: Welcome! See [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- **Citation**: See [README.md § Citation](README.md#citation)

---

**Built with ❤️ for quantum mechanics education and research** ⚛️🚀

Last updated: 2025

