"""
Accuracy and convergence tests
"""

import sys
sys.path.append('..')

import numpy as np
import pytest
from src.quantum_system import QuantumSystem
from src.simulator import Simulator


class TestConvergence:
    """Test convergence properties"""
    
    def test_spatial_convergence(self):
        """Test convergence with increasing grid resolution"""
        energies = []
        grid_sizes = [128, 256, 512]
        
        for nx in grid_sizes:
            system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=nx)
            system.add_infinite_well()
            system.initialize_eigenstate(1)
            
            energy = system.energy_expectation()
            energies.append(energy)
        
        # Energy should converge to analytical value
        analytical = np.pi ** 2 / 2
        errors = [np.abs(E - analytical) for E in energies]
        
        # Errors should decrease
        assert errors[1] < errors[0]
        assert errors[2] < errors[1]
        
        # Final error should be small
        assert errors[-1] < 0.01
    
    def test_temporal_convergence(self):
        """Test convergence with decreasing time step"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        system.add_infinite_well()
        system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=20)
        
        initial_energy = system.energy_expectation()
        energy_errors = []
        dt_values = [1e-4, 1e-5, 1e-6]
        
        for dt in dt_values:
            system.initialize_gaussian_wavepacket(x0=0.3, sigma=0.05, k0=20)
            sim = Simulator(system, use_gpu=False)
            results = sim.evolve(t_max=0.001, dt=dt, store_every=1, show_progress=False)
            
            # Check energy conservation
            energy_error = np.std(results['energies'])
            energy_errors.append(energy_error)
        
        # Errors should decrease with smaller dt
        assert energy_errors[1] < energy_errors[0]


class TestAnalyticalComparison:
    """Compare numerical results with analytical solutions"""
    
    def test_particle_in_box_energy(self):
        """Test energy eigenvalues for particle in box"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        system.add_infinite_well()
        
        for n in [1, 2, 3]:
            system.initialize_eigenstate(n)
            numerical_energy = system.energy_expectation()
            
            # Analytical: E_n = n²π²ℏ²/(2mL²)
            L = 1.0
            analytical_energy = (n ** 2 * np.pi ** 2 * system.hbar ** 2) / (2 * system.mass * L ** 2)
            
            error = np.abs(numerical_energy - analytical_energy)
            relative_error = error / analytical_energy
            
            assert relative_error < 0.01, f"n={n}: error={relative_error:.6f}"
    
    def test_harmonic_oscillator_ground_state(self):
        """Test harmonic oscillator ground state energy"""
        system = QuantumSystem(dimensions=1, x_min=-10, x_max=10, nx=512)
        omega = 1.0
        system.add_harmonic_oscillator(omega=omega, x0=0)
        
        # Initialize with guess
        system.initialize_gaussian_wavepacket(x0=0, sigma=0.5, k0=0)
        
        # Find ground state
        sim = Simulator(system, use_gpu=False)
        sim.evolve_to_ground_state(n_iterations=500, dt=0.01, tolerance=1e-6)
        
        numerical_energy = system.energy_expectation()
        
        # Analytical: E_0 = ℏω/2
        analytical_energy = 0.5 * system.hbar * omega
        
        error = np.abs(numerical_energy - analytical_energy)
        relative_error = error / analytical_energy
        
        assert relative_error < 0.05, f"Ground state energy error: {relative_error:.6f}"
    
    def test_free_particle_spreading(self):
        """Test Gaussian wave packet spreading"""
        system = QuantumSystem(dimensions=1, x_min=-20, x_max=20, nx=2048)
        
        sigma0 = 1.0
        system.initialize_gaussian_wavepacket(x0=0, sigma=sigma0, k0=0)
        
        # Evolve for some time
        sim = Simulator(system, use_gpu=False)
        t_final = 1.0
        dt = 0.001
        sim.evolve(t_max=t_final, dt=dt, store_every=100, show_progress=False)
        
        # Calculate width
        prob = system.get_probability_density()
        x_avg = np.sum(system.x * prob) * system.dx
        x2_avg = np.sum(system.x ** 2 * prob) * system.dx
        sigma_final = np.sqrt(x2_avg - x_avg ** 2)
        
        # Analytical spreading: σ(t) = σ₀√(1 + (ℏt/(mσ₀²))²)
        sigma_analytical = sigma0 * np.sqrt(1 + (system.hbar * t_final / (system.mass * sigma0 ** 2)) ** 2)
        
        relative_error = np.abs(sigma_final - sigma_analytical) / sigma_analytical
        
        # Allow larger tolerance due to finite grid
        assert relative_error < 0.1, f"Spreading error: {relative_error:.6f}"


class TestSymmetry:
    """Test symmetry properties"""
    
    def test_parity_symmetry(self):
        """Test that symmetric potentials preserve parity"""
        system = QuantumSystem(dimensions=1, x_min=-5, x_max=5, nx=512)
        system.add_harmonic_oscillator(omega=1.0, x0=0)
        
        # Initialize symmetric state (even parity)
        system.initialize_gaussian_wavepacket(x0=0, sigma=0.5, k0=0)
        
        psi_initial = system.psi.copy()
        
        # Check initial symmetry
        psi_left = psi_initial[system.x < 0]
        psi_right = psi_initial[system.x > 0][::-1]
        
        # Should be even function
        assert np.allclose(np.real(psi_left), np.real(psi_right), atol=1e-10)
        
        # Evolve
        sim = Simulator(system, use_gpu=False)
        sim.evolve(t_max=0.1, dt=0.001, store_every=10, show_progress=False)
        
        # Check final symmetry (up to phase)
        prob_final = system.get_probability_density()
        prob_left = prob_final[system.x < 0]
        prob_right = prob_final[system.x > 0][::-1]
        
        assert np.allclose(prob_left, prob_right, rtol=0.01)


if __name__ == "__main__":
    pytest.main([__file__, '-v'])

