"""
Tests for QuantumSystem class
"""

import sys
sys.path.append('..')

import numpy as np
import pytest
from src.quantum_system import QuantumSystem


class TestQuantumSystem:
    """Test suite for QuantumSystem"""
    
    def test_1d_initialization(self):
        """Test 1D system initialization"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=128)
        
        assert system.dimensions == 1
        assert len(system.x) == 128
        assert system.x_min == 0
        assert system.x_max == 1
        assert system.psi is None
        assert system.potential is not None
    
    def test_2d_initialization(self):
        """Test 2D system initialization"""
        system = QuantumSystem(dimensions=2, nx=64, ny=64)
        
        assert system.dimensions == 2
        assert system.X.shape == (64, 64)
        assert system.Y.shape == (64, 64)
        assert system.potential.shape == (64, 64)
    
    def test_3d_initialization(self):
        """Test 3D system initialization"""
        system = QuantumSystem(dimensions=3, nx=32, ny=32, nz=32)
        
        assert system.dimensions == 3
        assert system.X.shape == (32, 32, 32)
        assert system.potential.shape == (32, 32, 32)
    
    def test_gaussian_wavepacket(self):
        """Test Gaussian wave packet initialization"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=256)
        system.initialize_gaussian_wavepacket(x0=0.5, sigma=0.1, k0=10)
        
        assert system.psi is not None
        assert len(system.psi) == 256
        
        # Check normalization
        prob = system.get_total_probability()
        assert np.abs(prob - 1.0) < 1e-6
    
    def test_normalization(self):
        """Test wavefunction normalization"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=256)
        
        # Create unnormalized wavefunction
        system.psi = np.exp(-((system.x - 0.5) ** 2) / 0.01)
        system._normalize()
        
        prob = system.get_total_probability()
        assert np.abs(prob - 1.0) < 1e-6
    
    def test_eigenstate(self):
        """Test eigenstate initialization"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        system.add_infinite_well()
        
        # Test n=1 eigenstate
        system.initialize_eigenstate(1)
        prob = system.get_total_probability()
        assert np.abs(prob - 1.0) < 1e-6
        
        # Test energy
        energy = system.energy_expectation()
        # E_1 = π²ℏ²/(2mL²) with ℏ=m=L=1 → E_1 = π²/2 ≈ 4.935
        expected_energy = np.pi ** 2 / 2
        assert np.abs(energy - expected_energy) < 0.1
    
    def test_harmonic_oscillator(self):
        """Test harmonic oscillator potential"""
        system = QuantumSystem(dimensions=1, x_min=-5, x_max=5, nx=256)
        omega = 1.0
        system.add_harmonic_oscillator(omega=omega, x0=0)
        
        # Check potential is quadratic
        expected_potential = 0.5 * system.mass * omega ** 2 * system.x ** 2
        np.testing.assert_allclose(system.potential, expected_potential, rtol=1e-10)
    
    def test_barrier(self):
        """Test potential barrier"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=10, nx=1024)
        
        barrier_height = 1.0
        system.add_barrier(x_start=4, x_end=6, height=barrier_height)
        
        # Check barrier region
        barrier_region = (system.x >= 4) & (system.x <= 6)
        assert np.all(system.potential[barrier_region] >= barrier_height * 0.99)
        
        # Check outside barrier
        outside = (system.x < 4) | (system.x > 6)
        assert np.all(system.potential[outside] < 0.01)
    
    def test_position_expectation(self):
        """Test position expectation value"""
        system = QuantumSystem(dimensions=1, x_min=0, x_max=1, nx=512)
        x0 = 0.3
        system.initialize_gaussian_wavepacket(x0=x0, sigma=0.05, k0=0)
        
        x_exp = system.position_expectation()[0]
        assert np.abs(x_exp - x0) < 0.01
    
    def test_momentum_expectation(self):
        """Test momentum expectation value"""
        system = QuantumSystem(dimensions=1, x_min=-5, x_max=5, nx=1024)
        k0 = 10.0
        system.initialize_gaussian_wavepacket(x0=0, sigma=0.5, k0=k0)
        
        p_exp = system.momentum_expectation()[0]
        expected_p = system.hbar * k0
        
        # Allow some tolerance due to discretization
        assert np.abs(p_exp - expected_p) < 0.5


class TestDoubleSlitSetup:
    """Test double-slit setup"""
    
    def test_double_slit_2d(self):
        """Test double-slit barrier creation"""
        system = QuantumSystem(dimensions=2, x_min=-5, x_max=5, nx=256,
                              y_min=-5, y_max=5, ny=256)
        
        system.add_double_slit(slit_separation=2.0, slit_width=0.5,
                              barrier_thickness=0.2, barrier_height=1000)
        
        # Check that barrier exists
        max_potential = np.max(system.potential)
        assert max_potential > 100
        
        # Check that slits exist (low potential regions in barrier)
        barrier_x = np.abs(system.X) < 0.1
        slit_regions = barrier_x & (np.abs(system.potential) < 100)
        assert np.sum(slit_regions) > 0


if __name__ == "__main__":
    pytest.main([__file__, '-v'])

