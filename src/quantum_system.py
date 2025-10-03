"""
QuantumSystem class for managing quantum state, grid, and operators
"""

import numpy as np
from typing import Optional, Tuple, Callable
import warnings


class QuantumSystem:
    """
    Quantum system with spatial grid, wavefunction, and operators
    
    Supports 1D, 2D, and 3D quantum systems with various potentials
    """
    
    def __init__(self, 
                 dimensions: int = 1,
                 x_min: float = 0.0, 
                 x_max: float = 1.0, 
                 nx: int = 256,
                 y_min: float = 0.0,
                 y_max: float = 1.0,
                 ny: int = 256,
                 z_min: float = 0.0,
                 z_max: float = 1.0,
                 nz: int = 256,
                 hbar: float = 1.0,
                 mass: float = 1.0):
        """
        Initialize quantum system
        
        Args:
            dimensions: Number of spatial dimensions (1, 2, or 3)
            x_min, x_max: Spatial extent in x
            nx: Number of grid points in x
            y_min, y_max: Spatial extent in y (for 2D/3D)
            ny: Number of grid points in y (for 2D/3D)
            z_min, z_max: Spatial extent in z (for 3D)
            nz: Number of grid points in z (for 3D)
            hbar: Reduced Planck constant (default 1.0 in natural units)
            mass: Particle mass (default 1.0)
        """
        if dimensions not in [1, 2, 3]:
            raise ValueError("Dimensions must be 1, 2, or 3")
        
        self.dimensions = dimensions
        self.hbar = hbar
        self.mass = mass
        
        # Setup spatial grid
        self.x_min, self.x_max, self.nx = x_min, x_max, nx
        self.x = np.linspace(x_min, x_max, nx)
        self.dx = (x_max - x_min) / (nx - 1)
        
        if dimensions >= 2:
            self.y_min, self.y_max, self.ny = y_min, y_max, ny
            self.y = np.linspace(y_min, y_max, ny)
            self.dy = (y_max - y_min) / (ny - 1)
        else:
            self.y_min = self.y_max = self.ny = None
            self.y = None
            self.dy = None
        
        if dimensions == 3:
            self.z_min, self.z_max, self.nz = z_min, z_max, nz
            self.z = np.linspace(z_min, z_max, nz)
            self.dz = (z_max - z_min) / (nz - 1)
        else:
            self.z_min = self.z_max = self.nz = None
            self.z = None
            self.dz = None
        
        # Create coordinate meshgrids
        self._create_meshgrids()
        
        # Setup momentum space grid
        self._setup_momentum_grid()
        
        # Initialize wavefunction and potential
        self.psi = None
        self.potential = self._create_zero_potential()
        
        # Store time
        self.time = 0.0
    
    def _create_meshgrids(self):
        """Create coordinate meshgrids for different dimensions"""
        if self.dimensions == 1:
            self.X = self.x
        elif self.dimensions == 2:
            self.X, self.Y = np.meshgrid(self.x, self.y, indexing='ij')
        elif self.dimensions == 3:
            self.X, self.Y, self.Z = np.meshgrid(self.x, self.y, self.z, indexing='ij')
    
    def _setup_momentum_grid(self):
        """Setup momentum space grids for FFT operations"""
        # Frequency grids
        self.kx = 2 * np.pi * np.fft.fftfreq(self.nx, self.dx)
        
        if self.dimensions >= 2:
            self.ky = 2 * np.pi * np.fft.fftfreq(self.ny, self.dy)
        else:
            self.ky = None
        
        if self.dimensions == 3:
            self.kz = 2 * np.pi * np.fft.fftfreq(self.nz, self.dz)
        else:
            self.kz = None
        
        # Create momentum meshgrids
        if self.dimensions == 1:
            self.KX = self.kx
        elif self.dimensions == 2:
            self.KX, self.KY = np.meshgrid(self.kx, self.ky, indexing='ij')
        elif self.dimensions == 3:
            self.KX, self.KY, self.KZ = np.meshgrid(self.kx, self.ky, self.kz, indexing='ij')
        
        # Kinetic energy in momentum space
        self._compute_kinetic_energy_operator()
    
    def _compute_kinetic_energy_operator(self):
        """Compute kinetic energy operator in momentum space"""
        if self.dimensions == 1:
            self.kinetic_operator = (self.hbar ** 2 * self.KX ** 2) / (2 * self.mass)
        elif self.dimensions == 2:
            self.kinetic_operator = (self.hbar ** 2 * (self.KX ** 2 + self.KY ** 2)) / (2 * self.mass)
        elif self.dimensions == 3:
            self.kinetic_operator = (self.hbar ** 2 * (self.KX ** 2 + self.KY ** 2 + self.KZ ** 2)) / (2 * self.mass)
    
    def _create_zero_potential(self) -> np.ndarray:
        """Create zero potential array"""
        if self.dimensions == 1:
            return np.zeros(self.nx)
        elif self.dimensions == 2:
            return np.zeros((self.nx, self.ny))
        else:
            return np.zeros((self.nx, self.ny, self.nz))
    
    # ==================== Wavefunction Initialization ====================
    
    def initialize_gaussian_wavepacket(self, 
                                       x0: float, 
                                       sigma: float, 
                                       k0: float = 0.0,
                                       y0: float = None,
                                       ky: float = 0.0,
                                       z0: float = None,
                                       kz: float = 0.0):
        """
        Initialize Gaussian wave packet
        
        Args:
            x0: Center position in x
            sigma: Width parameter
            k0: Initial wave number in x
            y0: Center position in y (for 2D/3D)
            ky: Initial wave number in y
            z0: Center position in z (for 3D)
            kz: Initial wave number in z
        """
        if self.dimensions == 1:
            self.psi = np.exp(-((self.x - x0) ** 2) / (4 * sigma ** 2)) * np.exp(1j * k0 * self.x)
        elif self.dimensions == 2:
            if y0 is None:
                y0 = (self.y_min + self.y_max) / 2
            self.psi = (np.exp(-((self.X - x0) ** 2) / (4 * sigma ** 2)) * 
                       np.exp(-((self.Y - y0) ** 2) / (4 * sigma ** 2)) *
                       np.exp(1j * k0 * self.X) * np.exp(1j * ky * self.Y))
        elif self.dimensions == 3:
            if y0 is None:
                y0 = (self.y_min + self.y_max) / 2
            if z0 is None:
                z0 = (self.z_min + self.z_max) / 2
            self.psi = (np.exp(-((self.X - x0) ** 2) / (4 * sigma ** 2)) * 
                       np.exp(-((self.Y - y0) ** 2) / (4 * sigma ** 2)) *
                       np.exp(-((self.Z - z0) ** 2) / (4 * sigma ** 2)) *
                       np.exp(1j * k0 * self.X) * np.exp(1j * ky * self.Y) * np.exp(1j * kz * self.Z))
        
        self._normalize()
    
    def initialize_plane_wave(self, kx: float, ky: float = 0.0, kz: float = 0.0):
        """
        Initialize plane wave
        
        Args:
            kx: Wave number in x
            ky: Wave number in y (for 2D/3D)
            kz: Wave number in z (for 3D)
        """
        if self.dimensions == 1:
            self.psi = np.exp(1j * kx * self.x)
        elif self.dimensions == 2:
            self.psi = np.exp(1j * kx * self.X) * np.exp(1j * ky * self.Y)
        elif self.dimensions == 3:
            self.psi = np.exp(1j * kx * self.X) * np.exp(1j * ky * self.Y) * np.exp(1j * kz * self.Z)
        
        self._normalize()
    
    def initialize_eigenstate(self, n: int, m: int = 0, l: int = 0):
        """
        Initialize energy eigenstate for current potential
        Implements particle in a box eigenstates
        
        Args:
            n: Quantum number in x (n=1,2,3,...)
            m: Quantum number in y (for 2D/3D)
            l: Quantum number in z (for 3D)
        """
        if self.dimensions == 1:
            Lx = self.x_max - self.x_min
            self.psi = np.sqrt(2 / Lx) * np.sin(n * np.pi * (self.x - self.x_min) / Lx)
        elif self.dimensions == 2:
            Lx = self.x_max - self.x_min
            Ly = self.y_max - self.y_min
            if m == 0:
                m = 1
            self.psi = (np.sqrt(4 / (Lx * Ly)) * 
                       np.sin(n * np.pi * (self.X - self.x_min) / Lx) *
                       np.sin(m * np.pi * (self.Y - self.y_min) / Ly))
        elif self.dimensions == 3:
            Lx = self.x_max - self.x_min
            Ly = self.y_max - self.y_min
            Lz = self.z_max - self.z_min
            if m == 0:
                m = 1
            if l == 0:
                l = 1
            self.psi = (np.sqrt(8 / (Lx * Ly * Lz)) * 
                       np.sin(n * np.pi * (self.X - self.x_min) / Lx) *
                       np.sin(m * np.pi * (self.Y - self.y_min) / Ly) *
                       np.sin(l * np.pi * (self.Z - self.z_min) / Lz))
        
        self._normalize()
    
    def initialize_custom(self, psi: np.ndarray):
        """
        Initialize with custom wavefunction
        
        Args:
            psi: Custom wavefunction array
        """
        self.psi = psi.astype(np.complex128)
        self._normalize()
    
    # ==================== Potential Functions ====================
    
    def add_infinite_well(self):
        """Add infinite potential well (particle in a box)"""
        self.potential = self._create_zero_potential()
    
    def add_harmonic_oscillator(self, omega: float = 1.0, 
                                x0: float = None, 
                                y0: float = None, 
                                z0: float = None):
        """
        Add harmonic oscillator potential V = 0.5 * m * ω² * r²
        
        Args:
            omega: Angular frequency
            x0: Center position in x (default: middle)
            y0: Center position in y (default: middle)
            z0: Center position in z (default: middle)
        """
        if x0 is None:
            x0 = (self.x_min + self.x_max) / 2
        
        if self.dimensions == 1:
            self.potential = 0.5 * self.mass * omega ** 2 * (self.x - x0) ** 2
        elif self.dimensions == 2:
            if y0 is None:
                y0 = (self.y_min + self.y_max) / 2
            self.potential = 0.5 * self.mass * omega ** 2 * ((self.X - x0) ** 2 + (self.Y - y0) ** 2)
        elif self.dimensions == 3:
            if y0 is None:
                y0 = (self.y_min + self.y_max) / 2
            if z0 is None:
                z0 = (self.z_min + self.z_max) / 2
            self.potential = 0.5 * self.mass * omega ** 2 * ((self.X - x0) ** 2 + (self.Y - y0) ** 2 + (self.Z - z0) ** 2)
    
    def add_barrier(self, x_start: float, x_end: float, height: float,
                    y_start: float = None, y_end: float = None,
                    z_start: float = None, z_end: float = None):
        """
        Add rectangular potential barrier
        
        Args:
            x_start, x_end: Barrier extent in x
            height: Barrier height
            y_start, y_end: Barrier extent in y (for 2D/3D)
            z_start, z_end: Barrier extent in z (for 3D)
        """
        if self.dimensions == 1:
            mask = (self.x >= x_start) & (self.x <= x_end)
            self.potential[mask] += height
        elif self.dimensions == 2:
            if y_start is None:
                y_start = self.y_min
            if y_end is None:
                y_end = self.y_max
            mask = ((self.X >= x_start) & (self.X <= x_end) & 
                   (self.Y >= y_start) & (self.Y <= y_end))
            self.potential[mask] += height
        elif self.dimensions == 3:
            if y_start is None:
                y_start = self.y_min
            if y_end is None:
                y_end = self.y_max
            if z_start is None:
                z_start = self.z_min
            if z_end is None:
                z_end = self.z_max
            mask = ((self.X >= x_start) & (self.X <= x_end) & 
                   (self.Y >= y_start) & (self.Y <= y_end) &
                   (self.Z >= z_start) & (self.Z <= z_end))
            self.potential[mask] += height
    
    def add_double_slit(self, slit_separation: float = 1.0, 
                        slit_width: float = 0.2,
                        barrier_thickness: float = 0.1,
                        barrier_height: float = 1000.0,
                        x_position: float = None):
        """
        Add double-slit barrier (2D/3D only)
        
        Args:
            slit_separation: Distance between slit centers
            slit_width: Width of each slit
            barrier_thickness: Thickness of barrier
            barrier_height: Height of barrier potential
            x_position: X position of barrier (default: middle)
        """
        if self.dimensions == 1:
            raise ValueError("Double slit requires 2D or 3D system")
        
        if x_position is None:
            x_position = (self.x_min + self.x_max) / 2
        
        # Add barrier
        x_start = x_position - barrier_thickness / 2
        x_end = x_position + barrier_thickness / 2
        
        if self.dimensions == 2:
            # Full barrier
            mask = (self.X >= x_start) & (self.X <= x_end)
            self.potential[mask] = barrier_height
            
            # Cut out slits
            y_center = (self.y_min + self.y_max) / 2
            slit1_y = y_center - slit_separation / 2
            slit2_y = y_center + slit_separation / 2
            
            slit1_mask = (mask & (np.abs(self.Y - slit1_y) <= slit_width / 2))
            slit2_mask = (mask & (np.abs(self.Y - slit2_y) <= slit_width / 2))
            
            self.potential[slit1_mask] = 0
            self.potential[slit2_mask] = 0
        
        elif self.dimensions == 3:
            # Full barrier
            mask = (self.X >= x_start) & (self.X <= x_end)
            self.potential[mask] = barrier_height
            
            # Cut out slits
            y_center = (self.y_min + self.y_max) / 2
            slit1_y = y_center - slit_separation / 2
            slit2_y = y_center + slit_separation / 2
            
            slit1_mask = (mask & (np.abs(self.Y - slit1_y) <= slit_width / 2))
            slit2_mask = (mask & (np.abs(self.Y - slit2_y) <= slit_width / 2))
            
            self.potential[slit1_mask] = 0
            self.potential[slit2_mask] = 0
    
    def add_custom_potential(self, potential_func: Callable):
        """
        Add custom potential from user-defined function
        
        Args:
            potential_func: Function that takes coordinates and returns potential
                           For 1D: V(x)
                           For 2D: V(x, y)
                           For 3D: V(x, y, z)
        """
        if self.dimensions == 1:
            self.potential = potential_func(self.x)
        elif self.dimensions == 2:
            self.potential = potential_func(self.X, self.Y)
        elif self.dimensions == 3:
            self.potential = potential_func(self.X, self.Y, self.Z)
    
    def set_potential(self, potential: np.ndarray):
        """
        Directly set potential array
        
        Args:
            potential: Potential energy array
        """
        self.potential = potential
    
    # ==================== Quantum Operators ====================
    
    def position_expectation(self) -> Tuple[float, ...]:
        """
        Calculate expectation value of position <x>, <y>, <z>
        
        Returns:
            Tuple of expectation values
        """
        if self.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        prob_density = np.abs(self.psi) ** 2
        
        if self.dimensions == 1:
            x_exp = np.sum(self.x * prob_density) * self.dx
            return (x_exp,)
        elif self.dimensions == 2:
            x_exp = np.sum(self.X * prob_density) * self.dx * self.dy
            y_exp = np.sum(self.Y * prob_density) * self.dx * self.dy
            return (x_exp, y_exp)
        else:
            x_exp = np.sum(self.X * prob_density) * self.dx * self.dy * self.dz
            y_exp = np.sum(self.Y * prob_density) * self.dx * self.dy * self.dz
            z_exp = np.sum(self.Z * prob_density) * self.dx * self.dy * self.dz
            return (x_exp, y_exp, z_exp)
    
    def momentum_expectation(self) -> Tuple[float, ...]:
        """
        Calculate expectation value of momentum using FFT
        
        Returns:
            Tuple of expectation values
        """
        if self.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        # Transform to momentum space
        if self.dimensions == 1:
            psi_k = np.fft.fft(self.psi)
            prob_density_k = np.abs(psi_k) ** 2
            dk = 2 * np.pi / (self.nx * self.dx)
            px_exp = self.hbar * np.sum(self.kx * prob_density_k) * dk
            return (px_exp,)
        elif self.dimensions == 2:
            psi_k = np.fft.fft2(self.psi)
            prob_density_k = np.abs(psi_k) ** 2
            dkx = 2 * np.pi / (self.nx * self.dx)
            dky = 2 * np.pi / (self.ny * self.dy)
            px_exp = self.hbar * np.sum(self.KX * prob_density_k) * dkx * dky
            py_exp = self.hbar * np.sum(self.KY * prob_density_k) * dkx * dky
            return (px_exp, py_exp)
        else:
            psi_k = np.fft.fftn(self.psi)
            prob_density_k = np.abs(psi_k) ** 2
            dkx = 2 * np.pi / (self.nx * self.dx)
            dky = 2 * np.pi / (self.ny * self.dy)
            dkz = 2 * np.pi / (self.nz * self.dz)
            px_exp = self.hbar * np.sum(self.KX * prob_density_k) * dkx * dky * dkz
            py_exp = self.hbar * np.sum(self.KY * prob_density_k) * dkx * dky * dkz
            pz_exp = self.hbar * np.sum(self.KZ * prob_density_k) * dkx * dky * dkz
            return (px_exp, py_exp, pz_exp)
    
    def energy_expectation(self) -> float:
        """
        Calculate expectation value of total energy <H>
        
        Returns:
            Energy expectation value
        """
        if self.psi is None:
            raise ValueError("Wavefunction not initialized")
        
        # Kinetic energy (in momentum space)
        if self.dimensions == 1:
            psi_k = np.fft.fft(self.psi)
            kinetic = np.sum(self.kinetic_operator * np.abs(psi_k) ** 2) * (2 * np.pi / (self.nx * self.dx))
        elif self.dimensions == 2:
            psi_k = np.fft.fft2(self.psi)
            dkx = 2 * np.pi / (self.nx * self.dx)
            dky = 2 * np.pi / (self.ny * self.dy)
            kinetic = np.sum(self.kinetic_operator * np.abs(psi_k) ** 2) * dkx * dky
        else:
            psi_k = np.fft.fftn(self.psi)
            dkx = 2 * np.pi / (self.nx * self.dx)
            dky = 2 * np.pi / (self.ny * self.dy)
            dkz = 2 * np.pi / (self.nz * self.dz)
            kinetic = np.sum(self.kinetic_operator * np.abs(psi_k) ** 2) * dkx * dky * dkz
        
        # Potential energy (in position space)
        prob_density = np.abs(self.psi) ** 2
        if self.dimensions == 1:
            potential = np.sum(self.potential * prob_density) * self.dx
        elif self.dimensions == 2:
            potential = np.sum(self.potential * prob_density) * self.dx * self.dy
        else:
            potential = np.sum(self.potential * prob_density) * self.dx * self.dy * self.dz
        
        return np.real(kinetic + potential)
    
    # ==================== Utility Functions ====================
    
    def _normalize(self):
        """Normalize wavefunction to unit probability"""
        if self.psi is None:
            return
        
        prob_density = np.abs(self.psi) ** 2
        
        if self.dimensions == 1:
            norm = np.sqrt(np.sum(prob_density) * self.dx)
        elif self.dimensions == 2:
            norm = np.sqrt(np.sum(prob_density) * self.dx * self.dy)
        else:
            norm = np.sqrt(np.sum(prob_density) * self.dx * self.dy * self.dz)
        
        if norm > 0:
            self.psi /= norm
    
    def get_probability_density(self) -> np.ndarray:
        """Get probability density |ψ|²"""
        if self.psi is None:
            raise ValueError("Wavefunction not initialized")
        return np.abs(self.psi) ** 2
    
    def get_total_probability(self) -> float:
        """Calculate total probability (should be 1 for normalized state)"""
        prob_density = self.get_probability_density()
        
        if self.dimensions == 1:
            return np.sum(prob_density) * self.dx
        elif self.dimensions == 2:
            return np.sum(prob_density) * self.dx * self.dy
        else:
            return np.sum(prob_density) * self.dx * self.dy * self.dz
    
    def copy(self):
        """Create a deep copy of the system"""
        import copy
        return copy.deepcopy(self)
    
    def __repr__(self):
        """String representation"""
        return (f"QuantumSystem({self.dimensions}D, "
                f"nx={self.nx}" + 
                (f", ny={self.ny}" if self.dimensions >= 2 else "") +
                (f", nz={self.nz}" if self.dimensions == 3 else "") +
                f", ℏ={self.hbar}, m={self.mass})")

