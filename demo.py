"""
Quick Demo of Quantum Particle Simulator
Run this to verify installation and see basic functionality
"""

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer
from src.quantum_circuits import Qubit, QuantumCircuit, plot_bloch_sphere
from src.utils import print_system_info


def demo_1d_particle():
    """Demo: 1D particle in a box"""
    print("\n" + "="*60)
    print("DEMO 1: Particle in a Box (1D)")
    print("="*60)
    
    # Create system
    system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
    system.add_infinite_well()
    
    # Initialize wave packet
    system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=50)
    print(f"Initial energy: {system.energy_expectation():.4f}")
    
    # Simulate
    print("Simulating...")
    sim = Simulator(system, use_gpu=True)
    results = sim.evolve(t_max=0.01, dt=1e-5, store_every=50, show_progress=False)
    
    print(f"Final probability: {system.get_total_probability():.6f}")
    print(f"Energy conservation: ΔE = {np.std(results['energies']):.6e}")
    
    # Plot
    viz = Visualizer(system)
    fig = viz.plot_wavefunction_1d()
    plt.savefig('demo_particle_1d.png', dpi=150, bbox_inches='tight')
    print("Saved: demo_particle_1d.png")
    plt.close()
    
    return "✓ 1D simulation complete"


def demo_harmonic_oscillator():
    """Demo: Quantum harmonic oscillator"""
    print("\n" + "="*60)
    print("DEMO 2: Quantum Harmonic Oscillator")
    print("="*60)
    
    # Create system
    system = QuantumSystem(dimensions=1, x_min=-5, x_max=5, nx=512)
    system.add_harmonic_oscillator(omega=1.0, x0=0)
    
    # Find ground state
    system.initialize_gaussian_wavepacket(x0=0, sigma=0.5, k0=0)
    
    print("Finding ground state...")
    sim = Simulator(system, use_gpu=True)
    sim.evolve_to_ground_state(n_iterations=200, dt=0.01, tolerance=1e-6)
    
    energy = system.energy_expectation()
    print(f"Ground state energy: {energy:.6f}")
    print(f"Theoretical (ℏω/2): {0.5:.6f}")
    print(f"Error: {abs(energy - 0.5):.6e}")
    
    # Plot
    viz = Visualizer(system)
    fig = viz.plot_wavefunction_1d()
    plt.savefig('demo_harmonic_oscillator.png', dpi=150, bbox_inches='tight')
    print("Saved: demo_harmonic_oscillator.png")
    plt.close()
    
    return "✓ Harmonic oscillator complete"


def demo_tunneling():
    """Demo: Quantum tunneling"""
    print("\n" + "="*60)
    print("DEMO 3: Quantum Tunneling")
    print("="*60)
    
    # Create system with barrier
    system = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=1024)
    system.add_barrier(x_start=-0.5, x_end=0.5, height=0.5)
    
    # Initialize wave packet
    system.initialize_gaussian_wavepacket(x0=-5.0, sigma=0.5, k0=4.0)
    
    print("Simulating tunneling...")
    sim = Simulator(system, use_gpu=True)
    results = sim.evolve(t_max=3.0, dt=0.001, store_every=100, show_progress=False)
    
    # Calculate transmission
    final_prob = np.abs(results['wavefunctions'][-1])**2
    right_region = system.x > 0.5
    transmission = np.sum(final_prob[right_region]) * system.dx
    
    print(f"Transmission coefficient: {transmission:.4f}")
    print(f"Reflection coefficient: {1-transmission:.4f}")
    
    # Plot final state
    system.psi = results['wavefunctions'][-1]
    viz = Visualizer(system)
    fig = viz.plot_wavefunction_1d()
    plt.savefig('demo_tunneling.png', dpi=150, bbox_inches='tight')
    print("Saved: demo_tunneling.png")
    plt.close()
    
    return "✓ Tunneling simulation complete"


def demo_bloch_sphere():
    """Demo: Bloch sphere and qubits"""
    print("\n" + "="*60)
    print("DEMO 4: Quantum Circuits and Bloch Sphere")
    print("="*60)
    
    # Create various qubit states
    qubits = [
        Qubit(1, 0),  # |0⟩
        Qubit(0, 1),  # |1⟩
        Qubit(1/np.sqrt(2), 1/np.sqrt(2)),  # |+⟩
        Qubit(1/np.sqrt(2), -1/np.sqrt(2)),  # |-⟩
    ]
    labels = ['|0⟩', '|1⟩', '|+⟩', '|-⟩']
    
    print("Creating Bloch sphere visualization...")
    fig = plot_bloch_sphere(qubits, labels, use_plotly=False, figsize=(10, 10))
    plt.savefig('demo_bloch_sphere.png', dpi=150, bbox_inches='tight')
    print("Saved: demo_bloch_sphere.png")
    plt.close()
    
    # Create Bell state
    print("\nCreating Bell state (|00⟩ + |11⟩)/√2...")
    circuit = QuantumCircuit(2)
    circuit.hadamard(0)
    circuit.cnot(0, 1)
    
    print(f"State vector: {circuit.state}")
    probs = circuit.get_probabilities()
    print(f"Probabilities: |00⟩={probs[0]:.4f}, |01⟩={probs[1]:.4f}, "
          f"|10⟩={probs[2]:.4f}, |11⟩={probs[3]:.4f}")
    
    return "✓ Quantum circuits complete"


def main():
    """Run all demos"""
    print("\n" + "="*60)
    print("QUANTUM PARTICLE SIMULATOR - DEMO")
    print("="*60)
    
    # Print system info
    print_system_info()
    print()
    Simulator.check_gpu()
    
    # Run demos
    results = []
    
    try:
        results.append(demo_1d_particle())
    except Exception as e:
        results.append(f"✗ 1D simulation failed: {e}")
    
    try:
        results.append(demo_harmonic_oscillator())
    except Exception as e:
        results.append(f"✗ Harmonic oscillator failed: {e}")
    
    try:
        results.append(demo_tunneling())
    except Exception as e:
        results.append(f"✗ Tunneling failed: {e}")
    
    try:
        results.append(demo_bloch_sphere())
    except Exception as e:
        results.append(f"✗ Bloch sphere failed: {e}")
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for result in results:
        print(result)
    
    print("\n" + "="*60)
    print("Demo complete! Check the generated PNG files.")
    print("="*60)
    
    print("\nNext steps:")
    print("  1. Run examples: python examples/example_01_particle_in_box.py")
    print("  2. Run tests: pytest tests/ -v")
    print("  3. Read QUICKSTART.md for more examples")
    print("  4. Read README.md for full documentation")


if __name__ == "__main__":
    main()

