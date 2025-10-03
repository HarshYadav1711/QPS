"""
Example 3: Quantum Tunneling

Demonstrates:
- Wave packet tunneling through potential barrier
- Transmission and reflection coefficients
- Energy dependence of tunneling
"""

import sys
sys.path.append('..')

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer


def example_tunneling():
    """Simulate quantum tunneling through a barrier"""
    print("=" * 60)
    print("Quantum Tunneling")
    print("=" * 60)
    
    # Create system
    system = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=2048)
    
    # Add potential barrier
    barrier_height = 0.5
    system.add_barrier(x_start=-0.5, x_end=0.5, height=barrier_height)
    
    # Initialize wave packet approaching from left
    k0 = 4.0  # Wave number (related to energy)
    system.initialize_gaussian_wavepacket(x0=-5.0, sigma=0.5, k0=k0)
    
    # Calculate initial energy
    E_initial = system.energy_expectation()
    print(f"Initial energy: {E_initial:.6f}")
    print(f"Barrier height: {barrier_height:.6f}")
    print(f"E/V ratio: {E_initial/barrier_height:.6f}")
    
    # Simulate
    print("\nSimulating tunneling...")
    sim = Simulator(system, use_gpu=True)
    results = sim.evolve(t_max=5.0, dt=0.001, store_every=20, show_progress=True)
    
    # Visualize
    viz = Visualizer(system)
    viz.plot_energy_evolution(results)
    plt.savefig('tunneling_energy.png', dpi=150)
    plt.show()
    
    # Animate
    print("Creating animation...")
    viz.animate_wavefunction(results, filename='quantum_tunneling.mp4', fps=30)
    print("Saved: quantum_tunneling.mp4")
    
    # Calculate transmission coefficient
    final_psi = results['wavefunctions'][-1]
    prob_density = np.abs(final_psi)**2
    
    # Split into regions
    left_region = system.x < -0.5
    barrier_region = (system.x >= -0.5) & (system.x <= 0.5)
    right_region = system.x > 0.5
    
    P_left = np.sum(prob_density[left_region]) * system.dx
    P_barrier = np.sum(prob_density[barrier_region]) * system.dx
    P_right = np.sum(prob_density[right_region]) * system.dx
    
    print(f"\nProbability distribution:")
    print(f"  Left (reflected): {P_left:.4f}")
    print(f"  Barrier: {P_barrier:.4f}")
    print(f"  Right (transmitted): {P_right:.4f}")
    print(f"  Total: {P_left + P_barrier + P_right:.4f}")
    print(f"\nTransmission coefficient: T = {P_right:.4f}")
    print(f"Reflection coefficient: R = {P_left:.4f}")


def example_tunneling_vs_energy():
    """Study tunneling as function of energy"""
    print("\n" + "=" * 60)
    print("Tunneling vs Energy")
    print("=" * 60)
    
    barrier_height = 0.5
    k_values = np.linspace(2, 8, 7)
    transmission = []
    energies = []
    
    for k0 in k_values:
        print(f"\nTesting k0 = {k0:.2f}...")
        
        # Create fresh system
        system = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=2048)
        system.add_barrier(x_start=-0.5, x_end=0.5, height=barrier_height)
        system.initialize_gaussian_wavepacket(x0=-5.0, sigma=0.5, k0=k0)
        
        E_initial = system.energy_expectation()
        energies.append(E_initial)
        
        # Simulate
        sim = Simulator(system, use_gpu=True)
        results = sim.evolve(t_max=5.0, dt=0.001, store_every=50, show_progress=False)
        
        # Calculate transmission
        final_psi = results['wavefunctions'][-1]
        prob_density = np.abs(final_psi)**2
        right_region = system.x > 0.5
        T = np.sum(prob_density[right_region]) * system.dx
        transmission.append(T)
        
        print(f"  Energy: {E_initial:.4f}, Transmission: {T:.4f}")
    
    # Plot results
    plt.figure(figsize=(12, 6))
    plt.plot(energies, transmission, 'o-', linewidth=2, markersize=8)
    plt.axvline(barrier_height, color='r', linestyle='--', label=f'Barrier height = {barrier_height}')
    plt.xlabel('Energy E')
    plt.ylabel('Transmission Coefficient T')
    plt.title('Quantum Tunneling: Transmission vs Energy')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.savefig('tunneling_vs_energy.png', dpi=150)
    print("\nSaved: tunneling_vs_energy.png")
    plt.show()


if __name__ == "__main__":
    example_tunneling()
    example_tunneling_vs_energy()

