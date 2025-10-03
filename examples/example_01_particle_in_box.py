"""
Example 1: Particle in a Box

Demonstrates:
- Energy eigenstates
- Time evolution of Gaussian wave packet
- Ground state calculation via imaginary time evolution
"""

import sys
sys.path.append('..')

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer


def example_eigenstates():
    """Plot energy eigenstates"""
    print("=" * 60)
    print("Example 1: Energy Eigenstates")
    print("=" * 60)
    
    # Create 1D system
    system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
    system.add_infinite_well()
    
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    
    for n in [1, 2, 3]:
        system.initialize_eigenstate(n)
        energy = system.energy_expectation()
        
        ax = axes[n-1]
        ax.plot(system.x, np.real(system.psi), label='Re(ψ)', linewidth=2)
        ax.plot(system.x, system.get_probability_density(), label='|ψ|²', linewidth=2)
        ax.set_xlabel('Position x')
        ax.set_ylabel('Wavefunction')
        ax.set_title(f'n = {n} eigenstate, E = {energy:.4f}')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('eigenstates.png', dpi=150)
    print("Saved: eigenstates.png")
    plt.show()


def example_time_evolution():
    """Simulate time evolution of wave packet"""
    print("\n" + "=" * 60)
    print("Example 2: Time Evolution")
    print("=" * 60)
    
    # Create system
    system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
    system.add_infinite_well()
    
    # Initialize Gaussian wave packet
    system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=50)
    
    # Simulate
    sim = Simulator(system, use_gpu=True)
    print("Simulating time evolution...")
    results = sim.evolve(t_max=0.02, dt=1e-5, store_every=20)
    
    print(f"\nFinal probability: {system.get_total_probability():.6f}")
    print(f"Energy conservation: ΔE = {np.std(results['energies']):.6e}")
    
    # Visualize
    viz = Visualizer(system)
    
    # Energy conservation plot
    viz.plot_energy_evolution(results)
    plt.savefig('energy_conservation.png', dpi=150)
    print("Saved: energy_conservation.png")
    plt.show()
    
    # Animate
    print("Creating animation...")
    viz.animate_wavefunction(results, filename='particle_in_box.mp4', fps=30)
    print("Saved: particle_in_box.mp4")


def example_ground_state():
    """Find ground state via imaginary time evolution"""
    print("\n" + "=" * 60)
    print("Example 3: Ground State Calculation")
    print("=" * 60)
    
    # Create system
    system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
    system.add_infinite_well()
    system.initialize_gaussian_wavepacket(x0=0.5, sigma=0.1, k0=0)
    
    # Find ground state
    sim = Simulator(system, use_gpu=True)
    print("Finding ground state...")
    ground_state = sim.evolve_to_ground_state(n_iterations=500, dt=0.001)
    
    # Compare with analytical solution
    analytical = np.sqrt(2) * np.sin(np.pi * system.x)
    
    plt.figure(figsize=(12, 6))
    plt.plot(system.x, np.real(ground_state), label='Numerical', linewidth=2)
    plt.plot(system.x, analytical, 'r--', label='Analytical', linewidth=2, alpha=0.7)
    plt.xlabel('Position x')
    plt.ylabel('Wavefunction')
    plt.title('Ground State: Numerical vs Analytical')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('ground_state.png', dpi=150)
    print("Saved: ground_state.png")
    plt.show()
    
    # Calculate error
    error = np.max(np.abs(np.real(ground_state) - analytical))
    print(f"Maximum error: {error:.6e}")


if __name__ == "__main__":
    example_eigenstates()
    example_time_evolution()
    example_ground_state()

