"""
Tests for Simulator class
"""

import sys
sys.path.append('..')

import numpy as np
import pytest
import torch
from src.quantum_system import QuantumSystem
from src.simulator import Simulator, TwoParticleSimulator


class TestSimulator:
    """Test suite for Simulator"""
    
    def test_initialization(self):
        """Test simulator initialization"""
        system = QuantumSystem(dimensions=1, nx=128)
        sim = Simulator(system, use_gpu=False)
        
        assert sim.system == system
        assert sim.device == torch.device('cpu')
    
    def test_gpu_availability(self):
        """Test GPU detection"""
        system = QuantumSystem(dimensions=1, nx=128)
        sim = Simulator(system, use_gpu=True)
        
        if torch.cuda.is_available():
            assert sim.use_gpu == True
            assert sim.device.type == 'cuda'
        else:
            assert sim.use_gpu == False
            assert sim.device.type == 'cpu'
    
    def test_time_evolution_1d(self):
        """Test 1D time evolution"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=256)
        system.add_infinite_well()
        system.initialize_gaussian_wavepacket(x0=0.5, sigma=0.05, k0=0)
        
        sim = Simulator(system, use_gpu=False)
        results = sim.evolve(t_max=0.01, dt=1e-4, store_every=10, show_progress=False)
        
        assert 'times' in results
        assert 'wavefunctions' in results
        assert 'energies' in results
        assert 'probabilities' in results
        assert len(results['times']) > 0
    
    def test_probability_conservation(self):
        """Test that probability is conserved during evolution"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        system.add_infinite_well()
        system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=20)
        
        sim = Simulator(system, use_gpu=False)
        results = sim.evolve(t_max=0.01, dt=1e-5, store_every=20, show_progress=False)
        
        # Check all probabilities are close to 1
        probs = results['probabilities']
        assert np.all(np.abs(probs - 1.0) < 0.01)
    
    def test_energy_conservation(self):
        """Test that energy is conserved during evolution"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        system.add_infinite_well()
        system.initialize_eigenstate(1)
        
        initial_energy = system.energy_expectation()
        
        sim = Simulator(system, use_gpu=False)
        results = sim.evolve(t_max=0.01, dt=1e-5, store_every=20, show_progress=False)
        
        # Energy should be conserved for eigenstate
        energies = results['energies']
        energy_std = np.std(energies)
        assert energy_std < 0.01
    
    def test_ground_state_convergence(self):
        """Test imaginary time evolution convergence"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=256)
        system.add_infinite_well()
        system.initialize_gaussian_wavepacket(x0=0.5, sigma=0.1, k0=0)
        
        sim = Simulator(system, use_gpu=False)
        ground_state = sim.evolve_to_ground_state(n_iterations=200, dt=0.001, tolerance=1e-6)
        
        # Check normalized
        system.psi = ground_state
        prob = system.get_total_probability()
        assert np.abs(prob - 1.0) < 1e-4
        
        # Check energy is close to ground state energy
        energy = system.energy_expectation()
        expected_energy = np.pi ** 2 / 2  # E_1 for particle in box
        assert np.abs(energy - expected_energy) < 0.5


class TestTwoParticleSimulator:
    """Test suite for two-particle systems"""
    
    def test_initialization(self):
        """Test two-particle simulator initialization"""
        system1 = QuantumSystem(dimensions=1, nx=64)
        system2 = QuantumSystem(dimensions=1, nx=64)
        
        sim = TwoParticleSimulator(system1, system2, use_gpu=False)
        
        assert sim.system1 == system1
        assert sim.system2 == system2
    
    def test_bell_state_creation(self):
        """Test Bell state creation"""
        system1 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=64)
        system2 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=64)
        
        system1.add_infinite_well()
        system2.add_infinite_well()
        
        sim = TwoParticleSimulator(system1, system2, use_gpu=False)
        sim.initialize_bell_state('phi_plus')
        
        assert sim.joint_psi is not None
        assert sim.joint_psi.shape == (64, 64)
        
        # Check normalization
        prob = np.sum(np.abs(sim.joint_psi) ** 2) * system1.dx * system2.dx
        assert np.abs(prob - 1.0) < 1e-4
    
    def test_entanglement_entropy(self):
        """Test entanglement entropy calculation"""
        system1 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=64)
        system2 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=64)
        
        system1.add_infinite_well()
        system2.add_infinite_well()
        
        sim = TwoParticleSimulator(system1, system2, use_gpu=False)
        
        # Separable state should have zero entropy
        system1.initialize_eigenstate(1)
        system2.initialize_eigenstate(1)
        sim.initialize_product_state()
        
        entropy_sep = sim.compute_entanglement_entropy()
        assert entropy_sep < 0.01  # Should be close to 0
        
        # Bell state should have positive entropy
        sim.initialize_bell_state('phi_plus')
        entropy_bell = sim.compute_entanglement_entropy()
        assert entropy_bell > 0.1  # Should be significantly positive
    
    def test_reduced_density_matrix(self):
        """Test reduced density matrix"""
        system1 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=32)
        system2 = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=32)
        
        system1.add_infinite_well()
        system2.add_infinite_well()
        
        sim = TwoParticleSimulator(system1, system2, use_gpu=False)
        sim.initialize_bell_state('phi_plus')
        
        rho1 = sim.get_reduced_density_matrix(particle=1)
        rho2 = sim.get_reduced_density_matrix(particle=2)
        
        # Check dimensions
        assert rho1.shape == (32, 32)
        assert rho2.shape == (32, 32)
        
        # Check trace is 1
        assert np.abs(np.trace(rho1) - 1.0) < 0.01
        assert np.abs(np.trace(rho2) - 1.0) < 0.01
        
        # Check Hermitian
        assert np.allclose(rho1, np.conj(rho1.T), atol=1e-10)
        assert np.allclose(rho2, np.conj(rho2.T), atol=1e-10)


class TestNumericalAccuracy:
    """Test numerical accuracy of simulations"""
    
    def test_eigenstate_stability(self):
        """Test that eigenstates remain stable"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        system.add_infinite_well()
        system.initialize_eigenstate(1)
        
        initial_prob = system.get_probability_density().copy()
        
        sim = Simulator(system, use_gpu=False)
        results = sim.evolve(t_max=0.1, dt=1e-5, store_every=100, show_progress=False)
        
        # Probability density should remain constant (up to phase)
        final_prob = np.abs(results['wavefunctions'][-1]) ** 2
        
        # Use correlation as measure of similarity
        correlation = np.corrcoef(initial_prob, final_prob)[0, 1]
        assert correlation > 0.99
    
    def test_free_particle_propagation(self):
        """Test free particle propagates correctly"""
        system = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=1024)
        
        k0 = 5.0
        x0 = -5.0
        system.initialize_gaussian_wavepacket(x0=x0, sigma=0.5, k0=k0)
        
        initial_x = system.position_expectation()[0]
        
        # Evolve
        sim = Simulator(system, use_gpu=False)
        dt = 0.01
        t_max = 2.0
        results = sim.evolve(t_max=t_max, dt=dt, store_every=50, show_progress=False)
        
        # Calculate final position
        system.psi = results['wavefunctions'][-1]
        final_x = system.position_expectation()[0]
        
        # Expected displacement: v * t where v = ℏk/m
        expected_displacement = (system.hbar * k0 / system.mass) * t_max
        actual_displacement = final_x - initial_x
        
        # Allow some tolerance
        assert np.abs(actual_displacement - expected_displacement) < 0.5


if __name__ == "__main__":
    pytest.main([__file__, '-v'])

