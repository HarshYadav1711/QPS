"""
Example 5: Quantum Entanglement

Demonstrates:
- Two-particle systems
- Bell states
- Entanglement entropy
- EPR correlations
"""

import sys
sys.path.append('..')

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import TwoParticleSimulator
from src.visualizer import Visualizer


def example_bell_states():
    """Create and visualize Bell states"""
    print("=" * 60)
    print("Bell States and Entanglement")
    print("=" * 60)
    
    # Create two 1D systems
    system1 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=128)
    system2 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=128)
    
    system1.add_infinite_well()
    system2.add_infinite_well()
    
    # Create two-particle simulator
    sim = TwoParticleSimulator(system1, system2, use_gpu=True)
    
    bell_states = ['phi_plus', 'phi_minus', 'psi_plus', 'psi_minus']
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    axes = axes.flatten()
    
    for idx, bell_type in enumerate(bell_states):
        print(f"\nAnalyzing {bell_type} state...")
        
        # Initialize Bell state
        sim.initialize_bell_state(bell_type=bell_type)
        
        # Calculate entanglement entropy
        entropy = sim.compute_entanglement_entropy()
        print(f"  Entanglement entropy: {entropy:.6f}")
        
        # Plot joint probability
        prob = np.abs(sim.joint_psi)**2
        
        ax = axes[idx]
        im = ax.imshow(prob, origin='lower', aspect='auto', cmap='viridis',
                      extent=[system2.x_min, system2.x_max,
                             system1.x_min, system1.x_max])
        ax.set_xlabel('Particle 2 Position (x₂)')
        ax.set_ylabel('Particle 1 Position (x₁)')
        ax.set_title(f'{bell_type}: S = {entropy:.4f}')
        plt.colorbar(im, ax=ax, label='|ψ(x₁,x₂)|²')
    
    plt.tight_layout()
    plt.savefig('bell_states.png', dpi=150)
    print("\nSaved: bell_states.png")
    plt.show()


def example_separable_vs_entangled():
    """Compare separable and entangled states"""
    print("\n" + "=" * 60)
    print("Separable vs Entangled States")
    print("=" * 60)
    
    # Create systems
    system1 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=128)
    system2 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=128)
    
    system1.add_infinite_well()
    system2.add_infinite_well()
    
    sim = TwoParticleSimulator(system1, system2, use_gpu=True)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Separable state
    print("\n1. Separable (product) state:")
    system1.initialize_eigenstate(1)
    system2.initialize_eigenstate(2)
    sim.initialize_product_state()
    
    entropy_sep = sim.compute_entanglement_entropy()
    print(f"   Entanglement entropy: {entropy_sep:.6f}")
    
    prob = np.abs(sim.joint_psi)**2
    im0 = axes[0].imshow(prob, origin='lower', aspect='auto', cmap='viridis')
    axes[0].set_xlabel('Particle 2 Position')
    axes[0].set_ylabel('Particle 1 Position')
    axes[0].set_title(f'Separable State\nS = {entropy_sep:.6f}')
    plt.colorbar(im0, ax=axes[0])
    
    # Entangled state
    print("\n2. Entangled (Bell) state:")
    sim.initialize_bell_state('phi_plus')
    
    entropy_ent = sim.compute_entanglement_entropy()
    print(f"   Entanglement entropy: {entropy_ent:.6f}")
    
    prob = np.abs(sim.joint_psi)**2
    im1 = axes[1].imshow(prob, origin='lower', aspect='auto', cmap='viridis')
    axes[1].set_xlabel('Particle 2 Position')
    axes[1].set_ylabel('Particle 1 Position')
    axes[1].set_title(f'Entangled State (Bell)\nS = {entropy_ent:.6f}')
    plt.colorbar(im1, ax=axes[1])
    
    plt.tight_layout()
    plt.savefig('separable_vs_entangled.png', dpi=150)
    print("\nSaved: separable_vs_entangled.png")
    plt.show()


def example_reduced_density_matrix():
    """Analyze reduced density matrices"""
    print("\n" + "=" * 60)
    print("Reduced Density Matrices")
    print("=" * 60)
    
    # Create systems
    system1 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=64)
    system2 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=64)
    
    system1.add_infinite_well()
    system2.add_infinite_well()
    
    sim = TwoParticleSimulator(system1, system2, use_gpu=True)
    sim.initialize_bell_state('phi_plus')
    
    # Get reduced density matrices
    rho1 = sim.get_reduced_density_matrix(particle=1)
    rho2 = sim.get_reduced_density_matrix(particle=2)
    
    print("\nReduced density matrix properties:")
    print(f"  Trace(ρ₁) = {np.trace(rho1):.6f}")
    print(f"  Trace(ρ₂) = {np.trace(rho2):.6f}")
    print(f"  Trace(ρ₁²) = {np.trace(rho1 @ rho1):.6f} (pure: 1, mixed: <1)")
    print(f"  Trace(ρ₂²) = {np.trace(rho2 @ rho2):.6f} (pure: 1, mixed: <1)")
    
    # Visualize
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    im0 = axes[0].imshow(np.abs(rho1), cmap='viridis')
    axes[0].set_title('Reduced Density Matrix ρ₁')
    axes[0].set_xlabel('Basis State')
    axes[0].set_ylabel('Basis State')
    plt.colorbar(im0, ax=axes[0])
    
    im1 = axes[1].imshow(np.abs(rho2), cmap='viridis')
    axes[1].set_title('Reduced Density Matrix ρ₂')
    axes[1].set_xlabel('Basis State')
    axes[1].set_ylabel('Basis State')
    plt.colorbar(im1, ax=axes[1])
    
    plt.tight_layout()
    plt.savefig('reduced_density_matrices.png', dpi=150)
    print("Saved: reduced_density_matrices.png")
    plt.show()


if __name__ == "__main__":
    example_bell_states()
    example_separable_vs_entangled()
    example_reduced_density_matrix()

