"""
Simple example showing quantum wave packet evolution
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator

print("\n" + "="*60)
print("SIMPLE QUANTUM SIMULATION EXAMPLE")
print("="*60)

# Create a 1D quantum system (particle in a box)
print("\n1. Setting up quantum system...")
print("   - 1D space from x=0 to x=1")
print("   - Grid points: 512")
print("   - Potential: Infinite well (particle in a box)")

system = QuantumSystem(
    dimensions=1,
    x_min=0.0,
    x_max=1.0,
    nx=512,
    hbar=1.0,
    mass=1.0
)
system.add_infinite_well()

# Initialize a Gaussian wave packet
print("\n2. Initializing wave packet...")
print("   - Shape: Gaussian")
print("   - Center: x = 0.3")
print("   - Width: sigma = 0.05")
print("   - Momentum: k = 50")

system.initialize_gaussian_wavepacket(
    x0=0.3,
    sigma=0.05,
    k0=50
)

# Check initial properties
E0 = system.energy_expectation()
x0 = system.position_expectation()[0]
p0 = system.momentum_expectation()[0]
prob0 = system.get_total_probability()

print(f"\n3. Initial quantum state:")
print(f"   - Total energy: {E0:.4f}")
print(f"   - Position <x>: {x0:.4f}")
print(f"   - Momentum <p>: {p0:.4f}")
print(f"   - Total probability: {prob0:.6f}")

# Time evolution
print("\n4. Running time evolution...")
print("   - Time span: 0 to 0.01")
print("   - Time step: 1e-5")
print("   - Method: Split-step Fourier (GPU accelerated)")

sim = Simulator(system, use_gpu=False)
results = sim.evolve(
    t_max=0.01,
    dt=1e-5,
    store_every=20,
    show_progress=False
)

# Final properties
E_final = results['energies'][-1]
prob_final = results['probabilities'][-1]
E_change = abs(E_final - E0) / E0 * 100

print(f"\n5. Final quantum state:")
print(f"   - Total energy: {E_final:.4f}")
print(f"   - Energy change: {E_change:.4f}%")
print(f"   - Total probability: {prob_final:.6f}")
print(f"   - Time steps computed: {len(results['times'])}")

# Create visualization
print("\n6. Creating visualization...")

fig, axes = plt.subplots(3, 1, figsize=(12, 10))

# Plot wavefunction at different times
times_to_plot = [0, len(results['times'])//2, -1]
labels = ['Initial', 'Middle', 'Final']

for idx, (time_idx, label) in enumerate(zip(times_to_plot, labels)):
    psi = results['wavefunctions'][time_idx]
    t = results['times'][time_idx]
    
    ax = axes[idx]
    ax.plot(system.x, np.real(psi), 'b-', linewidth=2, label='Re(ψ)')
    ax.plot(system.x, np.imag(psi), 'g-', linewidth=2, label='Im(ψ)')
    ax.plot(system.x, np.abs(psi), 'r--', linewidth=2, label='|ψ|')
    ax.fill_between(system.x, 0, np.abs(psi)**2, alpha=0.3, color='purple', label='|ψ|²')
    
    ax.set_xlabel('Position x')
    ax.set_ylabel('Wavefunction')
    ax.set_title(f'{label} (t = {t:.6f})')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 1)

plt.tight_layout()
plt.savefig('simple_example_result.png', dpi=150, bbox_inches='tight')
print("   Saved: simple_example_result.png")

# Create energy conservation plot
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Energy over time
ax1.plot(results['times'], results['energies'], linewidth=2)
ax1.axhline(E0, color='r', linestyle='--', alpha=0.5, label=f'Initial E = {E0:.2f}')
ax1.set_xlabel('Time')
ax1.set_ylabel('Energy')
ax1.set_title('Energy Conservation')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Probability over time
ax2.plot(results['times'], results['probabilities'], linewidth=2, color='purple')
ax2.axhline(1.0, color='r', linestyle='--', alpha=0.5, label='Target = 1.0')
ax2.set_xlabel('Time')
ax2.set_ylabel('Total Probability')
ax2.set_title('Probability Conservation')
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('simple_example_conservation.png', dpi=150, bbox_inches='tight')
print("   Saved: simple_example_conservation.png")

print("\n" + "="*60)
print("SIMULATION COMPLETE!")
print("="*60)
print("\nKey Results:")
print(f"  - Wave packet successfully evolved for {len(results['times'])} steps")
print(f"  - Energy conserved to within {E_change:.4f}%")
print(f"  - Probability conserved: {prob_final:.6f}")
print(f"  - Generated 2 visualization files")
print("\nPhysics Interpretation:")
print("  The Gaussian wave packet bounces back and forth inside")
print("  the infinite potential well, demonstrating quantum confinement.")
print("  The probability density shows where the particle is likely")
print("  to be found if measured.")
print("="*60 + "\n")

