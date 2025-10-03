"""
Simulator class for time evolution of quantum systems
Supports GPU acceleration via PyTorch
"""

import numpy as np
import torch
from typing import List, Dict, Optional
from .quantum_system import QuantumSystem
from .utils import to_tensor, to_numpy, fft_normalize, ifft_normalize
from tqdm import tqdm


class Simulator:
    """
    Quantum simulator with GPU/CPU support for time evolution
    
    Implements:
    - Split-step Fourier method (fast, GPU-accelerated)
    - Crank-Nicolson method (accurate, implicit)
    """
    
    def __init__(self, 
                 system: QuantumSystem, 
                 use_gpu: bool = True,
                 method: str = "split-step"):
        """
        Initialize simulator
        
        Args:
            system: QuantumSystem to simulate
            use_gpu: Use GPU acceleration if available
            method: Time evolution method ("split-step" or "crank-nicolson")
        """
        self.system = system
        self.method = method
        
        # Setup device
        if use_gpu and torch.cuda.is_available():
            self.device = torch.device("cuda")
            self.use_gpu = True
        else:
            self.device = torch.device("cpu")
            self.use_gpu = False
        
        # Convert system data to tensors
        self._setup_gpu_arrays()
        
        # Evolution history
        self.history = []
    
    def _setup_gpu_arrays(self):
        """Convert numpy arrays to GPU tensors"""
        # Potential
        self.V_gpu = to_tensor(self.system.potential, self.device, dtype=torch.float32)
        
        # Kinetic energy operator
        self.T_gpu = to_tensor(self.system.kinetic_operator, self.device, dtype=torch.float32)
        
        # Wavefunction (will be set during evolution)
        self.psi_gpu = None
    
    @staticmethod
    def check_gpu():
        """Print GPU availability information"""
        if torch.cuda.is_available():
            print(f"✓ GPU available: {torch.cuda.get_device_name(0)}")
            print(f"  CUDA version: {torch.version.cuda}")
            print(f"  Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        else:
            print("✗ GPU not available, will use CPU")
    
    def evolve(self, 
               t_max: float, 
               dt: float, 
               store_every: int = 1,
               show_progress: bool = True) -> Dict:
        """
        Evolve system in time
        
        Args:
            t_max: Maximum time
            dt: Time step
            store_every: Store wavefunction every N steps
            show_progress: Show progress bar
            
        Returns:
            Dictionary with evolution results
        """
        if self.system.psi is None:
            raise ValueError("System wavefunction not initialized")
        
        # Choose method
        if self.method == "split-step":
            return self._evolve_split_step(t_max, dt, store_every, show_progress)
        elif self.method == "crank-nicolson":
            return self._evolve_crank_nicolson(t_max, dt, store_every, show_progress)
        else:
            raise ValueError(f"Unknown method: {self.method}")
    
    def _evolve_split_step(self, 
                           t_max: float, 
                           dt: float, 
                           store_every: int,
                           show_progress: bool) -> Dict:
        """
        Split-step Fourier method for time evolution
        
        Uses operator splitting: exp(-iH*dt) ≈ exp(-iV*dt/2) * exp(-iT*dt) * exp(-iV*dt/2)
        """
        n_steps = int(t_max / dt)
        times = []
        wavefunctions = []
        energies = []
        probabilities = []
        
        # Transfer wavefunction to GPU
        psi = to_tensor(self.system.psi, self.device)
        
        # Precompute evolution operators
        hbar = self.system.hbar
        
        # Potential evolution operator (half step)
        V_half_step = torch.exp(-1j * self.V_gpu * dt / (2 * hbar))
        
        # Kinetic evolution operator (full step)
        T_full_step = torch.exp(-1j * self.T_gpu * dt / hbar)
        
        # Time evolution loop
        iterator = range(n_steps)
        if show_progress:
            iterator = tqdm(iterator, desc="Time evolution")
        
        for step in iterator:
            # Store data
            if step % store_every == 0:
                psi_cpu = to_numpy(psi)
                times.append(self.system.time)
                wavefunctions.append(psi_cpu.copy())
                
                # Calculate observables
                self.system.psi = psi_cpu
                energy = self.system.energy_expectation()
                prob = self.system.get_total_probability()
                energies.append(energy)
                probabilities.append(prob)
            
            # Split-step evolution
            # Step 1: Half-step potential evolution in position space
            psi = V_half_step * psi
            
            # Step 2: Full-step kinetic evolution in momentum space
            psi = fft_normalize(psi, norm="ortho")
            psi = T_full_step * psi
            psi = ifft_normalize(psi, norm="ortho")
            
            # Step 3: Half-step potential evolution in position space
            psi = V_half_step * psi
            
            # Update time
            self.system.time += dt
        
        # Store final state
        self.system.psi = to_numpy(psi)
        
        return {
            'times': np.array(times),
            'wavefunctions': np.array(wavefunctions),
            'energies': np.array(energies),
            'probabilities': np.array(probabilities),
            'method': 'split-step',
            'dt': dt
        }
    
    def _evolve_crank_nicolson(self, 
                               t_max: float, 
                               dt: float, 
                               store_every: int,
                               show_progress: bool) -> Dict:
        """
        Crank-Nicolson method for time evolution (CPU only)
        
        Implicit method: (1 + iH*dt/2ℏ)ψ(t+dt) = (1 - iH*dt/2ℏ)ψ(t)
        """
        # This method is more complex and requires matrix inversion
        # For now, fallback to split-step with warning
        print("Warning: Crank-Nicolson not yet implemented, using split-step instead")
        return self._evolve_split_step(t_max, dt, store_every, show_progress)
    
    def step(self, dt: float):
        """
        Perform single time step
        
        Args:
            dt: Time step
        """
        if self.system.psi is None:
            raise ValueError("System wavefunction not initialized")
        
        # Transfer to GPU
        psi = to_tensor(self.system.psi, self.device)
        
        # Precompute operators
        hbar = self.system.hbar
        V_half_step = torch.exp(-1j * self.V_gpu * dt / (2 * hbar))
        T_full_step = torch.exp(-1j * self.T_gpu * dt / hbar)
        
        # Split-step evolution
        psi = V_half_step * psi
        psi = fft_normalize(psi, norm="ortho")
        psi = T_full_step * psi
        psi = ifft_normalize(psi, norm="ortho")
        psi = V_half_step * psi
        
        # Update system
        self.system.psi = to_numpy(psi)
        self.system.time += dt
    
    def evolve_to_ground_state(self, 
                               n_iterations: int = 1000, 
                               dt: float = 0.001,
                               tolerance: float = 1e-6) -> np.ndarray:
        """
        Find ground state using imaginary time evolution
        
        Replace i*t with τ to get diffusion equation that converges to ground state
        
        Args:
            n_iterations: Maximum number of iterations
            dt: Imaginary time step
            tolerance: Convergence tolerance
            
        Returns:
            Ground state wavefunction
        """
        if self.system.psi is None:
            raise ValueError("System wavefunction not initialized")
        
        psi = to_tensor(self.system.psi, self.device)
        hbar = self.system.hbar
        
        # Imaginary time evolution operators (note: using real exponentials)
        V_half_step = torch.exp(-self.V_gpu * dt / (2 * hbar))
        T_full_step = torch.exp(-self.T_gpu * dt / hbar)
        
        prev_energy = float('inf')
        
        for iteration in range(n_iterations):
            # Imaginary time step
            psi = V_half_step * psi
            psi = fft_normalize(psi, norm="ortho")
            psi = T_full_step * psi
            psi = ifft_normalize(psi, norm="ortho")
            psi = V_half_step * psi
            
            # Normalize
            if self.system.dimensions == 1:
                norm = torch.sqrt(torch.sum(torch.abs(psi) ** 2) * self.system.dx)
            elif self.system.dimensions == 2:
                norm = torch.sqrt(torch.sum(torch.abs(psi) ** 2) * self.system.dx * self.system.dy)
            else:
                norm = torch.sqrt(torch.sum(torch.abs(psi) ** 2) * self.system.dx * self.system.dy * self.system.dz)
            psi = psi / norm
            
            # Check convergence
            if iteration % 10 == 0:
                self.system.psi = to_numpy(psi)
                energy = self.system.energy_expectation()
                
                if abs(energy - prev_energy) < tolerance:
                    print(f"Converged at iteration {iteration}, E = {energy:.6f}")
                    break
                
                prev_energy = energy
        
        self.system.psi = to_numpy(psi)
        return self.system.psi
    
    def compute_energy_spectrum(self, 
                               n_states: int = 5,
                               n_iterations: int = 500) -> List[float]:
        """
        Compute energy eigenvalues using imaginary time evolution
        
        Args:
            n_states: Number of energy levels to compute
            n_iterations: Iterations per state
            
        Returns:
            List of energy eigenvalues
        """
        energies = []
        
        for n in range(1, n_states + 1):
            # Initialize with eigenstate guess
            self.system.initialize_eigenstate(n)
            
            # Evolve to ground state
            self.evolve_to_ground_state(n_iterations=n_iterations, dt=0.001)
            
            # Calculate energy
            energy = self.system.energy_expectation()
            energies.append(energy)
            
            print(f"State {n}: E = {energy:.6f}")
        
        return energies


class TwoParticleSimulator:
    """
    Simulator for two-particle entangled systems
    """
    
    def __init__(self, 
                 system1: QuantumSystem, 
                 system2: QuantumSystem,
                 use_gpu: bool = True):
        """
        Initialize two-particle simulator
        
        Args:
            system1: First particle system
            system2: Second particle system
            use_gpu: Use GPU acceleration if available
        """
        if system1.dimensions != 1 or system2.dimensions != 1:
            raise ValueError("Currently only supports 1D systems for each particle")
        
        self.system1 = system1
        self.system2 = system2
        
        # Setup device
        if use_gpu and torch.cuda.is_available():
            self.device = torch.device("cuda")
            self.use_gpu = True
        else:
            self.device = torch.device("cpu")
            self.use_gpu = False
        
        # Joint wavefunction ψ(x1, x2)
        self.joint_psi = None
    
    def initialize_bell_state(self, bell_type: str = "phi_plus"):
        """
        Initialize Bell state for two particles
        
        Args:
            bell_type: Type of Bell state ("phi_plus", "phi_minus", "psi_plus", "psi_minus")
        """
        # For simplicity, use eigenstates
        self.system1.initialize_eigenstate(1)
        self.system2.initialize_eigenstate(1)
        psi1_ground = self.system1.psi
        
        self.system1.initialize_eigenstate(2)
        self.system2.initialize_eigenstate(2)
        psi1_excited = self.system1.psi
        
        self.system2.initialize_eigenstate(1)
        psi2_ground = self.system2.psi
        
        self.system2.initialize_eigenstate(2)
        psi2_excited = self.system2.psi
        
        # Create Bell states
        if bell_type == "phi_plus":
            # |Φ⁺⟩ = (|00⟩ + |11⟩)/√2
            state1 = np.outer(psi1_ground, psi2_ground)
            state2 = np.outer(psi1_excited, psi2_excited)
            self.joint_psi = (state1 + state2) / np.sqrt(2)
        elif bell_type == "phi_minus":
            # |Φ⁻⟩ = (|00⟩ - |11⟩)/√2
            state1 = np.outer(psi1_ground, psi2_ground)
            state2 = np.outer(psi1_excited, psi2_excited)
            self.joint_psi = (state1 - state2) / np.sqrt(2)
        elif bell_type == "psi_plus":
            # |Ψ⁺⟩ = (|01⟩ + |10⟩)/√2
            state1 = np.outer(psi1_ground, psi2_excited)
            state2 = np.outer(psi1_excited, psi2_ground)
            self.joint_psi = (state1 + state2) / np.sqrt(2)
        elif bell_type == "psi_minus":
            # |Ψ⁻⟩ = (|01⟩ - |10⟩)/√2
            state1 = np.outer(psi1_ground, psi2_excited)
            state2 = np.outer(psi1_excited, psi2_ground)
            self.joint_psi = (state1 - state2) / np.sqrt(2)
        else:
            raise ValueError(f"Unknown Bell state: {bell_type}")
        
        # Normalize
        norm = np.sqrt(np.sum(np.abs(self.joint_psi) ** 2) * 
                      self.system1.dx * self.system2.dx)
        self.joint_psi /= norm
    
    def initialize_product_state(self):
        """Initialize separable product state ψ(x1,x2) = ψ₁(x1)⊗ψ₂(x2)"""
        if self.system1.psi is None or self.system2.psi is None:
            raise ValueError("Both systems must have initialized wavefunctions")
        
        self.joint_psi = np.outer(self.system1.psi, self.system2.psi)
    
    def get_reduced_density_matrix(self, particle: int = 1) -> np.ndarray:
        """
        Compute reduced density matrix by tracing out other particle
        
        Args:
            particle: Which particle to keep (1 or 2)
            
        Returns:
            Reduced density matrix
        """
        if self.joint_psi is None:
            raise ValueError("Joint wavefunction not initialized")
        
        if particle == 1:
            # Trace out particle 2
            rho = np.zeros((self.system1.nx, self.system1.nx), dtype=complex)
            for i in range(self.system1.nx):
                for j in range(self.system1.nx):
                    rho[i, j] = np.sum(self.joint_psi[i, :] * np.conj(self.joint_psi[j, :])) * self.system2.dx
        else:
            # Trace out particle 1
            rho = np.zeros((self.system2.nx, self.system2.nx), dtype=complex)
            for i in range(self.system2.nx):
                for j in range(self.system2.nx):
                    rho[i, j] = np.sum(self.joint_psi[:, i] * np.conj(self.joint_psi[:, j])) * self.system1.dx
        
        return rho
    
    def compute_entanglement_entropy(self) -> float:
        """
        Compute von Neumann entanglement entropy
        S = -Tr(ρ log ρ)
        
        Returns:
            Entanglement entropy (0 for separable, > 0 for entangled)
        """
        rho = self.get_reduced_density_matrix(particle=1)
        
        # Compute eigenvalues
        eigenvalues = np.linalg.eigvalsh(rho)
        eigenvalues = eigenvalues[eigenvalues > 1e-12]  # Remove numerical zeros
        
        # Compute entropy
        entropy = -np.sum(eigenvalues * np.log(eigenvalues))
        
        return entropy

