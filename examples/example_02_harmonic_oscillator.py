"""
Example 2: Quantum Harmonic Oscillator

Demonstrates:
- Harmonic oscillator potential
- Ground state and excited states
- Coherent state evolution
"""

import sys
sys.path.append('..')

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer


def example_energy_levels():
    """Calculate and plot energy levels"""
    print("=" * 60)
    print("Quantum Harmonic Oscillator - Energy Levels")
    print("=" * 60)
    
    # Create system with harmonic potential
    system = QuantumSystem(dimensions=1, x_min=-5, x_max=5, nx=512)
    omega = 1.0
    system.add_harmonic_oscillator(omega=omega)
    
    # Find several energy levels
    sim = Simulator(system, use_gpu=True)
    energies = []
    
    fig, axes = plt.subplots(5, 1, figsize=(12, 14))
    
    for n in range(5):
        print(f"\nFinding energy level n = {n}...")
        system.initialize_gaussian_wavepacket(x0=0, sigma=0.5, k0=0)
        
        # Add small perturbation to break symmetry if needed
        if n > 0:
            system.psi += 0.1 * np.sin((n+1) * np.pi * (system.x + 5) / 10)
            system._normalize()
        
        # Evolve to eigenstate
        sim.system = system
        sim._setup_gpu_arrays()
        sim.evolve_to_ground_state(n_iterations=300, dt=0.01)
        
        energy = system.energy_expectation()
        energies.append(energy)
        
        # Analytical energy
        E_analytical = (n + 0.5) * system.hbar * omega
        
        print(f"Numerical: E_{n} = {energy:.6f}")
        print(f"Analytical: E_{n} = {E_analytical:.6f}")
        print(f"Error: {abs(energy - E_analytical):.6e}")
        
        # Plot wavefunction
        ax = axes[n]
        ax.plot(system.x, np.real(system.psi), linewidth=2, label='ψ(x)')
        ax.plot(system.x, system.get_probability_density(), linewidth=2, label='|ψ|²')
        ax.plot(system.x, system.potential / np.max(system.potential) * 0.5, 
                'r--', alpha=0.5, label='V(x)')
        ax.set_ylabel('ψ(x)')
        ax.set_title(f'n = {n}, E = {energy:.4f}')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    axes[-1].set_xlabel('Position x')
    plt.tight_layout()
    plt.savefig('harmonic_oscillator_states.png', dpi=150)
    print("\nSaved: harmonic_oscillator_states.png")
    plt.show()


def example_coherent_state():
    """Simulate coherent state (displaced ground state)"""
    print("\n" + "=" * 60)
    print("Coherent State Evolution")
    print("=" * 60)
    
    # Create system
    system = QuantumSystem(dimensions=1, x_min=-8, x_max=8, nx=1024)
    omega = 1.0
    system.add_harmonic_oscillator(omega=omega, x0=0)
    
    # Initialize displaced Gaussian (coherent state)
    system.initialize_gaussian_wavepacket(x0=2.0, sigma=0.5, k0=0)
    
    print("Simulating coherent state...")
    sim = Simulator(system, use_gpu=True)
    results = sim.evolve(t_max=20.0, dt=0.01, store_every=10)
    
    # Calculate position expectation
    x_exp_list = []
    for psi in results['wavefunctions']:
        system.psi = psi
        x_exp = system.position_expectation()[0]
        x_exp_list.append(x_exp)
    
    # Plot oscillation
    plt.figure(figsize=(12, 6))
    plt.plot(results['times'], x_exp_list, linewidth=2)
    plt.xlabel('Time')
    plt.ylabel('<x>')
    plt.title('Coherent State Oscillation')
    plt.grid(True, alpha=0.3)
    
    # Add analytical solution
    t_analytical = results['times']
    x_analytical = 2.0 * np.cos(omega * t_analytical)
    plt.plot(t_analytical, x_analytical, 'r--', linewidth=2, alpha=0.7, label='Classical')
    plt.legend()
    
    plt.savefig('coherent_state_oscillation.png', dpi=150)
    print("Saved: coherent_state_oscillation.png")
    plt.show()
    
    # Animate
    print("Creating animation...")
    viz = Visualizer(system)
    viz.animate_wavefunction(results, filename='coherent_state.mp4', fps=30)
    print("Saved: coherent_state.mp4")


if __name__ == "__main__":
    example_energy_levels()
    example_coherent_state()

