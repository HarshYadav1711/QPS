"""
Example 6: Quantum Circuits and Bloch Sphere

Demonstrates:
- Qubit gates (Hadamard, Pauli, rotations)
- Quantum circuits
- Bloch sphere visualization
- Bell state creation
"""

import sys
sys.path.append('..')

import numpy as np
import matplotlib.pyplot as plt
from src.quantum_circuits import Qubit, QuantumCircuit, plot_bloch_sphere, visualize_circuit_evolution


def example_single_qubit():
    """Single qubit gates and Bloch sphere"""
    print("=" * 60)
    print("Single Qubit Operations")
    print("=" * 60)
    
    # Create different qubit states
    qubits = [
        Qubit(1, 0),  # |0⟩
        Qubit(0, 1),  # |1⟩
        Qubit(1/np.sqrt(2), 1/np.sqrt(2)),  # |+⟩
        Qubit(1/np.sqrt(2), -1/np.sqrt(2)),  # |-⟩
        Qubit.from_angles(np.pi/3, np.pi/4),  # Custom
    ]
    
    labels = ['|0⟩', '|1⟩', '|+⟩', '|-⟩', 'Custom']
    
    # Print Bloch coordinates
    print("\nBloch sphere coordinates:")
    for q, label in zip(qubits, labels):
        x, y, z = q.to_bloch_vector()
        print(f"  {label}: ({x:.4f}, {y:.4f}, {z:.4f})")
    
    # Plot on Bloch sphere
    fig = plot_bloch_sphere(qubits, labels, use_plotly=False)
    plt.savefig('bloch_sphere.png', dpi=150)
    print("\nSaved: bloch_sphere.png")
    plt.show()


def example_rotations():
    """Visualize qubit rotations"""
    print("\n" + "=" * 60)
    print("Qubit Rotations")
    print("=" * 60)
    
    # Start with |0⟩
    q0 = Qubit(1, 0)
    
    # Create rotation trajectory
    n_steps = 20
    qubits_x = []
    qubits_y = []
    qubits_z = []
    
    for i in range(n_steps + 1):
        theta = i * np.pi / n_steps
        
        # X rotation
        circuit = QuantumCircuit(1)
        circuit.rx(0, theta)
        q = Qubit(circuit.state[0], circuit.state[1])
        qubits_x.append(q)
        
        # Y rotation
        circuit = QuantumCircuit(1)
        circuit.ry(0, theta)
        q = Qubit(circuit.state[0], circuit.state[1])
        qubits_y.append(q)
        
        # Z rotation
        circuit = QuantumCircuit(1)
        circuit.rz(0, theta)
        q = Qubit(circuit.state[0], circuit.state[1])
        qubits_z.append(q)
    
    # Plot trajectories
    fig = plt.figure(figsize=(16, 5))
    
    for idx, (qubits, title, color) in enumerate([
        (qubits_x, 'X-axis Rotation', 'red'),
        (qubits_y, 'Y-axis Rotation', 'green'),
        (qubits_z, 'Z-axis Rotation', 'blue')
    ]):
        ax = fig.add_subplot(1, 3, idx + 1, projection='3d')
        
        # Draw sphere
        u = np.linspace(0, 2 * np.pi, 30)
        v = np.linspace(0, np.pi, 30)
        x_sphere = np.outer(np.cos(u), np.sin(v))
        y_sphere = np.outer(np.sin(u), np.sin(v))
        z_sphere = np.outer(np.ones(np.size(u)), np.cos(v))
        ax.plot_surface(x_sphere, y_sphere, z_sphere, alpha=0.1, color='lightblue')
        
        # Draw trajectory
        coords = np.array([q.to_bloch_vector() for q in qubits])
        ax.plot(coords[:, 0], coords[:, 1], coords[:, 2], 
               color=color, linewidth=3, marker='o', markersize=3)
        
        # Mark start and end
        ax.scatter(*qubits[0].to_bloch_vector(), color='green', s=100, label='Start')
        ax.scatter(*qubits[-1].to_bloch_vector(), color='red', s=100, label='End')
        
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title(title)
        ax.legend()
        ax.set_xlim([-1.2, 1.2])
        ax.set_ylim([-1.2, 1.2])
        ax.set_zlim([-1.2, 1.2])
    
    plt.tight_layout()
    plt.savefig('qubit_rotations.png', dpi=150)
    print("Saved: qubit_rotations.png")
    plt.show()


def example_quantum_gates():
    """Test various quantum gates"""
    print("\n" + "=" * 60)
    print("Quantum Gates")
    print("=" * 60)
    
    circuit = QuantumCircuit(1)
    
    gates = [
        ('H', 'Hadamard'),
        ('X', 'Pauli-X (NOT)'),
        ('Y', 'Pauli-Y'),
        ('Z', 'Pauli-Z'),
        ('S', 'Phase'),
        ('T', 'T gate'),
    ]
    
    print("\nApplying gates to |0⟩:")
    
    qubits = [Qubit(1, 0)]  # Start with |0⟩
    labels = ['|0⟩']
    
    for gate, name in gates:
        circuit.reset()
        circuit.apply_single_qubit_gate(gate, 0)
        
        q = Qubit(circuit.state[0], circuit.state[1])
        qubits.append(q)
        labels.append(name)
        
        print(f"  {name}: {circuit.state}")
    
    # Visualize
    fig = plot_bloch_sphere(qubits, labels, use_plotly=False)
    plt.savefig('quantum_gates.png', dpi=150)
    print("\nSaved: quantum_gates.png")
    plt.show()


def example_bell_state_circuit():
    """Create Bell state using quantum circuit"""
    print("\n" + "=" * 60)
    print("Bell State Creation")
    print("=" * 60)
    
    circuit = QuantumCircuit(2)
    
    print("Initial state: |00⟩")
    print(f"State vector: {circuit.state}")
    
    # Create Bell state: H on qubit 0, then CNOT(0, 1)
    print("\nApplying Hadamard to qubit 0...")
    circuit.hadamard(0)
    print(f"State vector: {circuit.state}")
    
    print("\nApplying CNOT(0, 1)...")
    circuit.cnot(0, 1)
    print(f"State vector: {circuit.state}")
    
    print("\nFinal state: (|00⟩ + |11⟩)/√2 (Bell state Φ+)")
    
    # Visualize circuit evolution
    fig = visualize_circuit_evolution(circuit)
    plt.savefig('bell_state_circuit.png', dpi=150)
    print("\nSaved: bell_state_circuit.png")
    plt.show()
    
    # Measure multiple times
    print("\nMeasurement statistics (100 shots):")
    outcomes = {'00': 0, '01': 0, '10': 0, '11': 0}
    
    for _ in range(100):
        result = circuit.measure_all()
        key = ''.join(map(str, result))
        outcomes[key] += 1
    
    for key, count in outcomes.items():
        print(f"  |{key}⟩: {count}/100")


def example_quantum_algorithm():
    """Simple quantum algorithm demo"""
    print("\n" + "=" * 60)
    print("Quantum Superposition and Interference")
    print("=" * 60)
    
    circuit = QuantumCircuit(1)
    
    print("Demonstrating: |0⟩ → H → X → H → |1⟩")
    print("\nStep 1: Start with |0⟩")
    print(f"  State: {circuit.state}")
    
    print("\nStep 2: Apply Hadamard (creates superposition)")
    circuit.hadamard(0)
    print(f"  State: {circuit.state}")
    print(f"  Probabilities: |0⟩={abs(circuit.state[0])**2:.4f}, |1⟩={abs(circuit.state[1])**2:.4f}")
    
    print("\nStep 3: Apply X (Pauli-X)")
    circuit.pauli_x(0)
    print(f"  State: {circuit.state}")
    
    print("\nStep 4: Apply Hadamard again (interference)")
    circuit.hadamard(0)
    print(f"  State: {circuit.state}")
    print(f"  Probabilities: |0⟩={abs(circuit.state[0])**2:.4f}, |1⟩={abs(circuit.state[1])**2:.4f}")
    
    print("\nResult: Deterministically in |1⟩ due to quantum interference!")
    
    # Visualize
    fig = visualize_circuit_evolution(circuit)
    plt.savefig('quantum_interference.png', dpi=150)
    print("\nSaved: quantum_interference.png")
    plt.show()


if __name__ == "__main__":
    example_single_qubit()
    example_rotations()
    example_quantum_gates()
    example_bell_state_circuit()
    example_quantum_algorithm()

