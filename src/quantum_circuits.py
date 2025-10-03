"""
Quantum circuit simulation and Bloch sphere visualization
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
from typing import List, Tuple, Optional


class Qubit:
    """
    Qubit state representation and manipulation
    """
    
    def __init__(self, alpha: complex = 1.0, beta: complex = 0.0):
        """
        Initialize qubit state |ψ⟩ = α|0⟩ + β|1⟩
        
        Args:
            alpha: Amplitude of |0⟩ state
            beta: Amplitude of |1⟩ state
        """
        self.state = np.array([alpha, beta], dtype=complex)
        self.normalize()
    
    def normalize(self):
        """Normalize qubit state"""
        norm = np.sqrt(np.abs(self.state[0])**2 + np.abs(self.state[1])**2)
        if norm > 0:
            self.state /= norm
    
    @classmethod
    def from_angles(cls, theta: float, phi: float):
        """
        Create qubit from Bloch sphere angles
        |ψ⟩ = cos(θ/2)|0⟩ + e^(iφ)sin(θ/2)|1⟩
        
        Args:
            theta: Polar angle (0 to π)
            phi: Azimuthal angle (0 to 2π)
        """
        alpha = np.cos(theta / 2)
        beta = np.exp(1j * phi) * np.sin(theta / 2)
        return cls(alpha, beta)
    
    def to_bloch_vector(self) -> Tuple[float, float, float]:
        """
        Convert to Bloch sphere coordinates (x, y, z)
        
        Returns:
            Tuple of (x, y, z) coordinates on unit sphere
        """
        alpha, beta = self.state
        
        x = 2 * np.real(np.conj(alpha) * beta)
        y = 2 * np.imag(np.conj(alpha) * beta)
        z = np.abs(alpha)**2 - np.abs(beta)**2
        
        return (x, y, z)
    
    def measure(self) -> int:
        """
        Measure qubit in computational basis
        
        Returns:
            0 or 1 with probabilities |α|² and |β|²
        """
        prob_0 = np.abs(self.state[0])**2
        return 0 if np.random.random() < prob_0 else 1
    
    def __repr__(self):
        alpha, beta = self.state
        return f"Qubit({alpha:.4f}|0⟩ + {beta:.4f}|1⟩)"


class QuantumCircuit:
    """
    Quantum circuit simulation with basic gates
    """
    
    def __init__(self, n_qubits: int = 1):
        """
        Initialize quantum circuit
        
        Args:
            n_qubits: Number of qubits
        """
        self.n_qubits = n_qubits
        self.state = np.zeros(2**n_qubits, dtype=complex)
        self.state[0] = 1.0  # Initialize to |00...0⟩
        self.history = [self.state.copy()]
        
        # Define single-qubit gates
        self.gates = {
            'I': np.array([[1, 0], [0, 1]], dtype=complex),  # Identity
            'X': np.array([[0, 1], [1, 0]], dtype=complex),  # Pauli-X (NOT)
            'Y': np.array([[0, -1j], [1j, 0]], dtype=complex),  # Pauli-Y
            'Z': np.array([[1, 0], [0, -1]], dtype=complex),  # Pauli-Z
            'H': np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2),  # Hadamard
            'S': np.array([[1, 0], [0, 1j]], dtype=complex),  # Phase gate
            'T': np.array([[1, 0], [0, np.exp(1j*np.pi/4)]], dtype=complex),  # π/8 gate
        }
    
    def reset(self):
        """Reset circuit to initial state |00...0⟩"""
        self.state = np.zeros(2**self.n_qubits, dtype=complex)
        self.state[0] = 1.0
        self.history = [self.state.copy()]
    
    def apply_single_qubit_gate(self, gate: str, qubit: int):
        """
        Apply single-qubit gate
        
        Args:
            gate: Gate name ('X', 'Y', 'Z', 'H', 'S', 'T')
            qubit: Target qubit index (0 to n_qubits-1)
        """
        if gate not in self.gates:
            raise ValueError(f"Unknown gate: {gate}")
        
        G = self.gates[gate]
        
        # Build full gate matrix using tensor products
        full_gate = 1
        for i in range(self.n_qubits):
            if i == qubit:
                full_gate = np.kron(full_gate, G)
            else:
                full_gate = np.kron(full_gate, self.gates['I'])
        
        # Apply gate
        self.state = full_gate @ self.state
        self.history.append(self.state.copy())
    
    def hadamard(self, qubit: int):
        """Apply Hadamard gate to qubit"""
        self.apply_single_qubit_gate('H', qubit)
    
    def pauli_x(self, qubit: int):
        """Apply Pauli-X (NOT) gate to qubit"""
        self.apply_single_qubit_gate('X', qubit)
    
    def pauli_y(self, qubit: int):
        """Apply Pauli-Y gate to qubit"""
        self.apply_single_qubit_gate('Y', qubit)
    
    def pauli_z(self, qubit: int):
        """Apply Pauli-Z gate to qubit"""
        self.apply_single_qubit_gate('Z', qubit)
    
    def phase(self, qubit: int):
        """Apply S (phase) gate to qubit"""
        self.apply_single_qubit_gate('S', qubit)
    
    def t_gate(self, qubit: int):
        """Apply T gate to qubit"""
        self.apply_single_qubit_gate('T', qubit)
    
    def rx(self, qubit: int, theta: float):
        """
        Apply rotation around X axis
        
        Args:
            qubit: Target qubit
            theta: Rotation angle
        """
        gate = np.array([
            [np.cos(theta/2), -1j*np.sin(theta/2)],
            [-1j*np.sin(theta/2), np.cos(theta/2)]
        ], dtype=complex)
        
        self.gates['RX_temp'] = gate
        self.apply_single_qubit_gate('RX_temp', qubit)
        del self.gates['RX_temp']
    
    def ry(self, qubit: int, theta: float):
        """
        Apply rotation around Y axis
        
        Args:
            qubit: Target qubit
            theta: Rotation angle
        """
        gate = np.array([
            [np.cos(theta/2), -np.sin(theta/2)],
            [np.sin(theta/2), np.cos(theta/2)]
        ], dtype=complex)
        
        self.gates['RY_temp'] = gate
        self.apply_single_qubit_gate('RY_temp', qubit)
        del self.gates['RY_temp']
    
    def rz(self, qubit: int, theta: float):
        """
        Apply rotation around Z axis
        
        Args:
            qubit: Target qubit
            theta: Rotation angle
        """
        gate = np.array([
            [np.exp(-1j*theta/2), 0],
            [0, np.exp(1j*theta/2)]
        ], dtype=complex)
        
        self.gates['RZ_temp'] = gate
        self.apply_single_qubit_gate('RZ_temp', qubit)
        del self.gates['RZ_temp']
    
    def cnot(self, control: int, target: int):
        """
        Apply CNOT gate
        
        Args:
            control: Control qubit index
            target: Target qubit index
        """
        if self.n_qubits < 2:
            raise ValueError("CNOT requires at least 2 qubits")
        
        # Build CNOT matrix
        dim = 2**self.n_qubits
        cnot_matrix = np.eye(dim, dtype=complex)
        
        for i in range(dim):
            # Check if control qubit is 1
            if (i >> (self.n_qubits - 1 - control)) & 1:
                # Flip target qubit
                j = i ^ (1 << (self.n_qubits - 1 - target))
                cnot_matrix[i, i] = 0
                cnot_matrix[j, i] = 1
        
        self.state = cnot_matrix @ self.state
        self.history.append(self.state.copy())
    
    def create_bell_state(self, bell_type: str = "phi_plus"):
        """
        Create Bell state (requires 2 qubits)
        
        Args:
            bell_type: "phi_plus", "phi_minus", "psi_plus", or "psi_minus"
        """
        if self.n_qubits < 2:
            raise ValueError("Bell states require at least 2 qubits")
        
        self.reset()
        
        if bell_type == "phi_plus":
            # |Φ⁺⟩ = (|00⟩ + |11⟩)/√2
            self.hadamard(0)
            self.cnot(0, 1)
        elif bell_type == "phi_minus":
            # |Φ⁻⟩ = (|00⟩ - |11⟩)/√2
            self.pauli_z(0)
            self.hadamard(0)
            self.cnot(0, 1)
        elif bell_type == "psi_plus":
            # |Ψ⁺⟩ = (|01⟩ + |10⟩)/√2
            self.pauli_x(1)
            self.hadamard(0)
            self.cnot(0, 1)
        elif bell_type == "psi_minus":
            # |Ψ⁻⟩ = (|01⟩ - |10⟩)/√2
            self.pauli_x(1)
            self.pauli_z(0)
            self.hadamard(0)
            self.cnot(0, 1)
    
    def measure_all(self) -> List[int]:
        """
        Measure all qubits
        
        Returns:
            List of measurement outcomes (0 or 1 for each qubit)
        """
        # Calculate probabilities
        probs = np.abs(self.state)**2
        
        # Sample outcome
        outcome_idx = np.random.choice(len(probs), p=probs)
        
        # Convert to binary
        outcome = []
        for i in range(self.n_qubits):
            bit = (outcome_idx >> (self.n_qubits - 1 - i)) & 1
            outcome.append(bit)
        
        return outcome
    
    def get_probabilities(self) -> np.ndarray:
        """Get measurement probabilities for all basis states"""
        return np.abs(self.state)**2
    
    def get_state_vector(self) -> np.ndarray:
        """Get current state vector"""
        return self.state.copy()
    
    def __repr__(self):
        return f"QuantumCircuit({self.n_qubits} qubits)"


def plot_bloch_sphere(qubits: List[Qubit], 
                     labels: Optional[List[str]] = None,
                     use_plotly: bool = True,
                     figsize: tuple = (10, 10)):
    """
    Plot qubits on Bloch sphere
    
    Args:
        qubits: List of Qubit objects
        labels: Labels for each qubit
        use_plotly: Use Plotly for interactive plot
        figsize: Figure size (for matplotlib)
    """
    if labels is None:
        labels = [f"q{i}" for i in range(len(qubits))]
    
    # Get Bloch vectors
    vectors = [q.to_bloch_vector() for q in qubits]
    
    if use_plotly:
        # Create sphere mesh
        u = np.linspace(0, 2 * np.pi, 50)
        v = np.linspace(0, np.pi, 50)
        x_sphere = np.outer(np.cos(u), np.sin(v))
        y_sphere = np.outer(np.sin(u), np.sin(v))
        z_sphere = np.outer(np.ones(np.size(u)), np.cos(v))
        
        fig = go.Figure()
        
        # Add sphere
        fig.add_trace(go.Surface(
            x=x_sphere, y=y_sphere, z=z_sphere,
            opacity=0.2,
            colorscale=[[0, 'lightblue'], [1, 'lightblue']],
            showscale=False,
            hoverinfo='skip'
        ))
        
        # Add axes
        axis_length = 1.2
        axes = [
            ([0, axis_length], [0, 0], [0, 0], 'X', 'red'),
            ([0, 0], [0, axis_length], [0, 0], 'Y', 'green'),
            ([0, 0], [0, 0], [0, axis_length], 'Z', 'blue')
        ]
        
        for x, y, z, name, color in axes:
            fig.add_trace(go.Scatter3d(
                x=x, y=y, z=z,
                mode='lines+text',
                line=dict(color=color, width=4),
                text=['', name],
                textposition='top center',
                showlegend=False,
                hoverinfo='skip'
            ))
        
        # Add state vectors
        colors = ['purple', 'orange', 'cyan', 'magenta', 'yellow']
        for i, (vec, label) in enumerate(zip(vectors, labels)):
            x, y, z = vec
            color = colors[i % len(colors)]
            
            # Arrow
            fig.add_trace(go.Scatter3d(
                x=[0, x], y=[0, y], z=[0, z],
                mode='lines+markers+text',
                line=dict(color=color, width=6),
                marker=dict(size=[0, 8], color=color),
                text=['', label],
                textposition='top center',
                name=label,
                hoverinfo='text',
                hovertext=f'{label}: ({x:.3f}, {y:.3f}, {z:.3f})'
            ))
        
        fig.update_layout(
            title='Bloch Sphere',
            scene=dict(
                xaxis=dict(range=[-1.3, 1.3], title='X'),
                yaxis=dict(range=[-1.3, 1.3], title='Y'),
                zaxis=dict(range=[-1.3, 1.3], title='Z'),
                aspectmode='cube'
            ),
            width=800,
            height=800
        )
        
        return fig
    
    else:
        # Matplotlib version
        fig = plt.figure(figsize=figsize)
        ax = fig.add_subplot(111, projection='3d')
        
        # Draw sphere
        u = np.linspace(0, 2 * np.pi, 50)
        v = np.linspace(0, np.pi, 50)
        x_sphere = np.outer(np.cos(u), np.sin(v))
        y_sphere = np.outer(np.sin(u), np.sin(v))
        z_sphere = np.outer(np.ones(np.size(u)), np.cos(v))
        ax.plot_surface(x_sphere, y_sphere, z_sphere, alpha=0.2, color='lightblue')
        
        # Draw axes
        axis_length = 1.2
        ax.plot([0, axis_length], [0, 0], [0, 0], 'r-', linewidth=2, label='X')
        ax.plot([0, 0], [0, axis_length], [0, 0], 'g-', linewidth=2, label='Y')
        ax.plot([0, 0], [0, 0], [0, axis_length], 'b-', linewidth=2, label='Z')
        
        ax.text(axis_length, 0, 0, 'X', fontsize=12)
        ax.text(0, axis_length, 0, 'Y', fontsize=12)
        ax.text(0, 0, axis_length, 'Z', fontsize=12)
        
        # Draw state vectors
        colors = ['purple', 'orange', 'cyan', 'magenta', 'yellow']
        for i, (vec, label) in enumerate(zip(vectors, labels)):
            x, y, z = vec
            color = colors[i % len(colors)]
            ax.quiver(0, 0, 0, x, y, z, color=color, arrow_length_ratio=0.1, 
                     linewidth=3, label=label)
        
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title('Bloch Sphere')
        ax.set_xlim([-1.2, 1.2])
        ax.set_ylim([-1.2, 1.2])
        ax.set_zlim([-1.2, 1.2])
        ax.legend()
        
        return fig


def visualize_circuit_evolution(circuit: QuantumCircuit, 
                                figsize: tuple = (12, 6)):
    """
    Visualize state evolution through circuit
    
    Args:
        circuit: QuantumCircuit with execution history
        figsize: Figure size
    """
    n_steps = len(circuit.history)
    n_states = 2**circuit.n_qubits
    
    fig, axes = plt.subplots(1, 2, figsize=figsize)
    
    # State amplitudes
    for i, state in enumerate(circuit.history):
        axes[0].plot(np.abs(state)**2, 'o-', label=f'Step {i}', alpha=0.7)
    
    axes[0].set_xlabel('Basis State')
    axes[0].set_ylabel('Probability')
    axes[0].set_title('State Evolution')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Heatmap of state evolution
    history_matrix = np.array([np.abs(state)**2 for state in circuit.history])
    im = axes[1].imshow(history_matrix.T, aspect='auto', cmap='viridis', 
                       origin='lower', interpolation='nearest')
    axes[1].set_xlabel('Step')
    axes[1].set_ylabel('Basis State')
    axes[1].set_title('Probability Evolution')
    plt.colorbar(im, ax=axes[1], label='Probability')
    
    # Set basis state labels
    if n_states <= 16:
        labels = [format(i, f'0{circuit.n_qubits}b') for i in range(n_states)]
        axes[0].set_xticks(range(n_states))
        axes[0].set_xticklabels(labels, rotation=45)
        axes[1].set_yticks(range(n_states))
        axes[1].set_yticklabels(labels)
    
    plt.tight_layout()
    return fig

