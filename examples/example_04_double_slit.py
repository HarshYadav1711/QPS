"""
Example 4: Double-Slit Experiment

Demonstrates:
- 2D quantum system
- Double-slit interference pattern
- Wave-particle duality
"""

import sys
sys.path.append('..')

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_system import QuantumSystem
from src.simulator import Simulator
from src.visualizer import Visualizer


def example_double_slit():
    """Simulate the famous double-slit experiment"""
    print("=" * 60)
    print("Double-Slit Experiment")
    print("=" * 60)
    
    # Create 2D system
    print("Creating 2D quantum system...")
    system = QuantumSystem(
        dimensions=2,
        x_min=-10, x_max=10, nx=512,
        y_min=-10, y_max=10, ny=512
    )
    
    # Add double-slit barrier
    print("Adding double-slit barrier...")
    system.add_double_slit(
        slit_separation=2.0,
        slit_width=0.5,
        barrier_thickness=0.3,
        barrier_height=1000.0,
        x_position=0
    )
    
    # Initialize wave packet approaching from left
    print("Initializing wave packet...")
    system.initialize_gaussian_wavepacket(
        x0=-6.0,
        y0=0.0,
        sigma=1.0,
        k0=15.0,
        ky=0.0
    )
    
    # Visualize initial state
    viz = Visualizer(system)
    fig = viz.plot_2d_probability(use_plotly=False, show_potential=True)
    plt.savefig('double_slit_initial.png', dpi=150)
    print("Saved: double_slit_initial.png")
    plt.show()
    
    # Simulate
    print("\nSimulating double-slit diffraction...")
    sim = Simulator(system, use_gpu=True)
    results = sim.evolve(t_max=1.5, dt=0.001, store_every=20, show_progress=True)
    
    print(f"\nFinal probability: {system.get_total_probability():.6f}")
    
    # Visualize final state
    fig = viz.plot_2d_probability(use_plotly=False)
    plt.savefig('double_slit_final.png', dpi=150)
    print("Saved: double_slit_final.png")
    plt.show()
    
    # Animate
    print("\nCreating animation...")
    viz.animate_2d_probability(results, filename='double_slit.mp4', fps=30)
    print("Saved: double_slit.mp4")
    
    # Plot interference pattern (cross-section at x=8)
    print("\nAnalyzing interference pattern...")
    final_prob = np.abs(results['wavefunctions'][-1])**2
    x_idx = np.argmin(np.abs(system.x - 8.0))
    
    plt.figure(figsize=(12, 6))
    plt.plot(system.y, final_prob[x_idx, :], linewidth=2)
    plt.xlabel('y position')
    plt.ylabel('Probability Density')
    plt.title('Interference Pattern at Detection Screen (x = 8)')
    plt.grid(True, alpha=0.3)
    plt.savefig('interference_pattern.png', dpi=150)
    print("Saved: interference_pattern.png")
    plt.show()


def example_single_slit():
    """Compare with single-slit diffraction"""
    print("\n" + "=" * 60)
    print("Single-Slit Comparison")
    print("=" * 60)
    
    # Create system with single slit
    system = QuantumSystem(
        dimensions=2,
        x_min=-10, x_max=10, nx=512,
        y_min=-10, y_max=10, ny=512
    )
    
    # Add barrier with single slit
    system.add_barrier(
        x_start=-0.15, x_end=0.15,
        y_start=-10, y_end=-0.25,
        height=1000.0
    )
    system.add_barrier(
        x_start=-0.15, x_end=0.15,
        y_start=0.25, y_end=10,
        height=1000.0
    )
    
    # Initialize wave packet
    system.initialize_gaussian_wavepacket(
        x0=-6.0, y0=0.0, sigma=1.0, k0=15.0, ky=0.0
    )
    
    # Simulate
    print("Simulating single-slit diffraction...")
    sim = Simulator(system, use_gpu=True)
    results = sim.evolve(t_max=1.5, dt=0.001, store_every=30, show_progress=True)
    
    # Visualize
    viz = Visualizer(system)
    fig = viz.plot_2d_probability(use_plotly=False)
    plt.savefig('single_slit_final.png', dpi=150)
    print("Saved: single_slit_final.png")
    plt.show()


if __name__ == "__main__":
    example_double_slit()
    example_single_slit()

