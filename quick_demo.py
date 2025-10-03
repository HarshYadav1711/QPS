"""Quick demonstration of the Quantum Particle Simulator"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer

print("\n" + "="*60)
print("QUANTUM PARTICLE SIMULATOR - QUICK DEMO")
print("="*60)

# Demo 1: Particle in a Box
print("\n[1/3] Simulating Particle in a Box...")
system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
system.add_infinite_well()
system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=50)

print(f"  Initial energy: {system.energy_expectation():.4f}")
print(f"  Initial probability: {system.get_total_probability():.6f}")

# Time evolution
sim = Simulator(system, use_gpu=False)
print("  Running simulation...")
results = sim.evolve(t_max=0.01, dt=1e-5, store_every=20, show_progress=False)

print(f"  Final energy: {system.energy_expectation():.4f}")
print(f"  Energy conservation: dE = {np.std(results['energies']):.2e}")
print(f"  Final probability: {system.get_total_probability():.6f}")

# Plot
viz = Visualizer(system)
fig = viz.plot_wavefunction_1d()
plt.savefig('demo_particle_in_box.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: demo_particle_in_box.png")

# Demo 2: Harmonic Oscillator Ground State
print("\n[2/3] Finding Harmonic Oscillator Ground State...")
system2 = QuantumSystem(dimensions=1, x_min=-5, x_max=5, nx=512)
system2.add_harmonic_oscillator(omega=1.0, x0=0)
system2.initialize_gaussian_wavepacket(x0=0, sigma=0.5, k0=0)

sim2 = Simulator(system2, use_gpu=False)
print("  Evolving to ground state...")
sim2.evolve_to_ground_state(n_iterations=200, dt=0.01, tolerance=1e-6)

energy = system2.energy_expectation()
print(f"  Ground state energy: {energy:.6f}")
print(f"  Theoretical (hbar*omega/2): {0.5:.6f}")
print(f"  Error: {abs(energy - 0.5):.2e}")

# Plot
viz2 = Visualizer(system2)
fig2 = viz2.plot_wavefunction_1d()
plt.savefig('demo_harmonic_oscillator.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: demo_harmonic_oscillator.png")

# Demo 3: Quantum Tunneling
print("\n[3/3] Demonstrating Quantum Tunneling...")
system3 = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=1024)
system3.add_barrier(x_start=-0.5, x_end=0.5, height=0.5)
system3.initialize_gaussian_wavepacket(x0=-5.0, sigma=0.5, k0=4.0)

sim3 = Simulator(system3, use_gpu=False)
print("  Simulating tunneling...")
results3 = sim3.evolve(t_max=3.0, dt=0.001, store_every=100, show_progress=False)

# Calculate transmission
final_prob = np.abs(results3['wavefunctions'][-1])**2
right_region = system3.x > 0.5
transmission = np.sum(final_prob[right_region]) * system3.dx

print(f"  Transmission coefficient: {transmission:.4f}")
print(f"  Reflection coefficient: {1-transmission:.4f}")

# Plot
system3.psi = results3['wavefunctions'][-1]
viz3 = Visualizer(system3)
fig3 = viz3.plot_wavefunction_1d()
plt.savefig('demo_tunneling.png', dpi=150, bbox_inches='tight')
plt.close()
print("  Saved: demo_tunneling.png")

print("\n" + "="*60)
print("DEMO COMPLETE!")
print("="*60)
print("\nGenerated files:")
print("  - demo_particle_in_box.png")
print("  - demo_harmonic_oscillator.png")
print("  - demo_tunneling.png")
print("\nNext steps:")
print("  1. View the generated PNG files")
print("  2. Run examples: python examples/example_01_particle_in_box.py")
print("  3. Run tests: pytest tests/ -v")
print("  4. Read QUICKSTART.md for more information")
print("="*60 + "\n")

