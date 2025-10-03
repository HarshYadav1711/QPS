"""Simple installation check"""
import sys

print("="*60)
print("Checking Installation...")
print("="*60)

# Check imports
try:
    import numpy as np
    print("OK - NumPy", np.__version__)
except ImportError as e:
    print("MISSING - NumPy:", e)

try:
    import torch
    print("OK - PyTorch", torch.__version__)
    if torch.cuda.is_available():
        print("  -> GPU available:", torch.cuda.get_device_name(0))
    else:
        print("  -> No GPU, using CPU")
except ImportError as e:
    print("MISSING - PyTorch:", e)

try:
    import matplotlib
    print("OK - Matplotlib", matplotlib.__version__)
except ImportError as e:
    print("MISSING - Matplotlib:", e)

try:
    from src.quantum_system import QuantumSystem
    from src.simulator import Simulator
    print("OK - QPS modules imported successfully")
    
    # Quick test
    system = QuantumSystem(dimensions=1, nx=128)
    system.initialize_gaussian_wavepacket(x0=0.5, sigma=0.1, k0=10)
    prob = system.get_total_probability()
    print(f"  -> Quick test passed (probability = {prob:.6f})")
    
except Exception as e:
    print("ERROR -", e)

print("="*60)
print("Installation check complete!")
print("="*60)

