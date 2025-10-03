"""
Utility functions for quantum simulations
"""

import numpy as np
import torch
from typing import Union, Tuple


def check_gpu_available() -> Tuple[bool, str]:
    """
    Check if GPU is available for computation
    
    Returns:
        Tuple of (is_available, device_name)
    """
    if torch.cuda.is_available():
        device_name = torch.cuda.get_device_name(0)
        return True, device_name
    return False, "CPU"


def to_tensor(array: np.ndarray, device: torch.device, dtype=torch.complex64) -> torch.Tensor:
    """
    Convert numpy array to torch tensor on specified device
    
    Args:
        array: Input numpy array
        device: Target device (CPU or GPU)
        dtype: Data type for tensor
        
    Returns:
        PyTorch tensor
    """
    if isinstance(array, torch.Tensor):
        return array.to(device=device, dtype=dtype)
    return torch.from_numpy(array).to(device=device, dtype=dtype)


def to_numpy(tensor: Union[torch.Tensor, np.ndarray]) -> np.ndarray:
    """
    Convert torch tensor to numpy array
    
    Args:
        tensor: Input tensor or array
        
    Returns:
        Numpy array
    """
    if isinstance(tensor, torch.Tensor):
        return tensor.cpu().numpy()
    return tensor


def normalize_wavefunction(psi: Union[torch.Tensor, np.ndarray], 
                          dx: float, 
                          dy: float = None, 
                          dz: float = None) -> Union[torch.Tensor, np.ndarray]:
    """
    Normalize wavefunction to unit probability
    
    Args:
        psi: Wavefunction
        dx: Grid spacing in x
        dy: Grid spacing in y (for 2D/3D)
        dz: Grid spacing in z (for 3D)
        
    Returns:
        Normalized wavefunction
    """
    is_torch = isinstance(psi, torch.Tensor)
    
    if is_torch:
        prob_density = torch.abs(psi) ** 2
    else:
        prob_density = np.abs(psi) ** 2
    
    # Calculate volume element
    if dz is not None:
        dV = dx * dy * dz
    elif dy is not None:
        dV = dx * dy
    else:
        dV = dx
    
    # Compute norm
    if is_torch:
        norm = torch.sqrt(torch.sum(prob_density) * dV)
    else:
        norm = np.sqrt(np.sum(prob_density) * dV)
    
    return psi / norm


def compute_expectation(psi: np.ndarray, 
                       operator: np.ndarray, 
                       dx: float,
                       dy: float = None,
                       dz: float = None) -> complex:
    """
    Compute expectation value <ψ|Ô|ψ>
    
    Args:
        psi: Wavefunction
        operator: Operator matrix
        dx: Grid spacing in x
        dy: Grid spacing in y (for 2D/3D)
        dz: Grid spacing in z (for 3D)
        
    Returns:
        Expectation value
    """
    # Calculate volume element
    if dz is not None:
        dV = dx * dy * dz
    elif dy is not None:
        dV = dx * dy
    else:
        dV = dx
    
    if operator.ndim == psi.ndim:
        # Multiplicative operator (e.g., position, potential)
        result = np.sum(np.conj(psi) * operator * psi) * dV
    else:
        # Matrix operator (e.g., Hamiltonian)
        O_psi = operator @ psi.flatten()
        result = np.sum(np.conj(psi.flatten()) * O_psi) * dV
    
    return result


def fft_normalize(arr: torch.Tensor, norm: str = "ortho") -> torch.Tensor:
    """
    Wrapper for FFT with proper normalization
    
    Args:
        arr: Input array
        norm: Normalization mode
        
    Returns:
        FFT of input
    """
    ndim = arr.ndim
    if ndim == 1:
        return torch.fft.fft(arr, norm=norm)
    elif ndim == 2:
        return torch.fft.fft2(arr, norm=norm)
    elif ndim == 3:
        return torch.fft.fftn(arr, norm=norm)
    else:
        raise ValueError(f"Unsupported number of dimensions: {ndim}")


def ifft_normalize(arr: torch.Tensor, norm: str = "ortho") -> torch.Tensor:
    """
    Wrapper for inverse FFT with proper normalization
    
    Args:
        arr: Input array
        norm: Normalization mode
        
    Returns:
        Inverse FFT of input
    """
    ndim = arr.ndim
    if ndim == 1:
        return torch.fft.ifft(arr, norm=norm)
    elif ndim == 2:
        return torch.fft.ifft2(arr, norm=norm)
    elif ndim == 3:
        return torch.fft.ifftn(arr, norm=norm)
    else:
        raise ValueError(f"Unsupported number of dimensions: {ndim}")


def create_gaussian_wave_packet(x: np.ndarray, 
                                x0: float, 
                                sigma: float, 
                                k0: float = 0.0) -> np.ndarray:
    """
    Create Gaussian wave packet
    
    Args:
        x: Position grid
        x0: Center position
        sigma: Width parameter
        k0: Initial momentum (wave number)
        
    Returns:
        Gaussian wave packet
    """
    psi = np.exp(-((x - x0) ** 2) / (4 * sigma ** 2)) * np.exp(1j * k0 * x)
    return psi


def create_plane_wave(x: np.ndarray, k: float) -> np.ndarray:
    """
    Create plane wave
    
    Args:
        x: Position grid
        k: Wave number
        
    Returns:
        Plane wave
    """
    return np.exp(1j * k * x)


def save_data_hdf5(filename: str, data_dict: dict):
    """
    Save simulation data to HDF5 file
    
    Args:
        filename: Output filename
        data_dict: Dictionary of data to save
    """
    import h5py
    
    with h5py.File(filename, 'w') as f:
        for key, value in data_dict.items():
            if isinstance(value, (np.ndarray, list)):
                f.create_dataset(key, data=value)
            elif isinstance(value, dict):
                grp = f.create_group(key)
                for subkey, subvalue in value.items():
                    grp.create_dataset(subkey, data=subvalue)
            else:
                f.attrs[key] = value


def load_data_hdf5(filename: str) -> dict:
    """
    Load simulation data from HDF5 file
    
    Args:
        filename: Input filename
        
    Returns:
        Dictionary of loaded data
    """
    import h5py
    
    data_dict = {}
    with h5py.File(filename, 'r') as f:
        # Load attributes
        for key, value in f.attrs.items():
            data_dict[key] = value
        
        # Load datasets
        for key in f.keys():
            if isinstance(f[key], h5py.Dataset):
                data_dict[key] = f[key][:]
            elif isinstance(f[key], h5py.Group):
                data_dict[key] = {}
                for subkey in f[key].keys():
                    data_dict[key][subkey] = f[key][subkey][:]
    
    return data_dict


def print_system_info():
    """Print system information for debugging"""
    print("=" * 60)
    print("Quantum Particle Simulator - System Information")
    print("=" * 60)
    
    # PyTorch info
    print(f"\nPyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA version: {torch.version.cuda}")
        print(f"GPU device: {torch.cuda.get_device_name(0)}")
        print(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    
    # NumPy info
    print(f"\nNumPy version: {np.__version__}")
    
    print("=" * 60)

