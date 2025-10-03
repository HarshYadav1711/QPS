"""
Installation Verification Script
Run this to check that all dependencies are installed correctly
"""

import sys

def check_imports():
    """Check if all required packages can be imported"""
    print("="*60)
    print("Verifying Package Installation")
    print("="*60)
    
    packages = {
        'numpy': 'NumPy',
        'scipy': 'SciPy',
        'torch': 'PyTorch',
        'matplotlib': 'Matplotlib',
        'plotly': 'Plotly',
        'pytest': 'Pytest',
        'h5py': 'HDF5',
        'imageio': 'ImageIO',
    }
    
    missing = []
    installed = []
    
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"✓ {name:20s} - OK")
            installed.append(name)
        except ImportError:
            print(f"✗ {name:20s} - MISSING")
            missing.append(name)
    
    print("\n" + "="*60)
    print(f"Installed: {len(installed)}/{len(packages)}")
    
    if missing:
        print(f"\nMissing packages: {', '.join(missing)}")
        print("\nInstall with:")
        print("  pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All required packages are installed!")
        return True


def check_gpu():
    """Check GPU availability"""
    print("\n" + "="*60)
    print("Checking GPU Support")
    print("="*60)
    
    try:
        import torch
        
        if torch.cuda.is_available():
            print(f"✓ CUDA available")
            print(f"  Device: {torch.cuda.get_device_name(0)}")
            print(f"  CUDA version: {torch.version.cuda}")
            print(f"  Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
            return True
        else:
            print("⚠ GPU not available (will use CPU)")
            print("\nFor GPU support, install CUDA-enabled PyTorch:")
            print("  pip install torch --index-url https://download.pytorch.org/whl/cu118")
            return False
    except Exception as e:
        print(f"✗ Error checking GPU: {e}")
        return False


def check_source_files():
    """Check if all source files exist"""
    print("\n" + "="*60)
    print("Checking Source Files")
    print("="*60)
    
    import os
    
    required_files = [
        'src/__init__.py',
        'src/quantum_system.py',
        'src/simulator.py',
        'src/visualizer.py',
        'src/quantum_circuits.py',
        'src/utils.py',
    ]
    
    missing = []
    
    for filepath in required_files:
        if os.path.exists(filepath):
            print(f"✓ {filepath}")
        else:
            print(f"✗ {filepath} - MISSING")
            missing.append(filepath)
    
    if missing:
        print(f"\n✗ Missing files: {', '.join(missing)}")
        return False
    else:
        print("\n✓ All source files present")
        return True


def test_basic_functionality():
    """Test basic functionality"""
    print("\n" + "="*60)
    print("Testing Basic Functionality")
    print("="*60)
    
    try:
        # Test imports
        print("Testing imports...")
        from src.quantum_system import QuantumSystem
        from src.simulator import Simulator
        from src.visualizer import Visualizer
        from src.quantum_circuits import Qubit, QuantumCircuit
        print("✓ Imports successful")
        
        # Test 1D system
        print("\nTesting 1D system...")
        system = QuantumSystem(dimensions=1, nx=128)
        system.initialize_gaussian_wavepacket(x0=0.5, sigma=0.1, k0=10)
        prob = system.get_total_probability()
        assert abs(prob - 1.0) < 1e-6, f"Normalization failed: {prob}"
        print(f"✓ 1D system OK (probability = {prob:.6f})")
        
        # Test simulator
        print("\nTesting simulator...")
        sim = Simulator(system, use_gpu=False)
        results = sim.evolve(t_max=0.001, dt=1e-5, store_every=10, show_progress=False)
        assert len(results['times']) > 0, "No results stored"
        print(f"✓ Simulator OK ({len(results['times'])} timesteps)")
        
        # Test qubit
        print("\nTesting quantum circuits...")
        q = Qubit(1, 0)
        x, y, z = q.to_bloch_vector()
        assert abs(z - 1.0) < 1e-10, "Bloch vector failed"
        print(f"✓ Quantum circuits OK")
        
        print("\n✓ All basic functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_examples():
    """Check if example files exist"""
    print("\n" + "="*60)
    print("Checking Examples")
    print("="*60)
    
    import os
    
    example_files = [
        'examples/example_01_particle_in_box.py',
        'examples/example_02_harmonic_oscillator.py',
        'examples/example_03_quantum_tunneling.py',
        'examples/example_04_double_slit.py',
        'examples/example_05_entanglement.py',
        'examples/example_06_quantum_circuits.py',
    ]
    
    found = 0
    for filepath in example_files:
        if os.path.exists(filepath):
            print(f"✓ {filepath}")
            found += 1
        else:
            print(f"✗ {filepath} - MISSING")
    
    print(f"\n✓ Found {found}/{len(example_files)} example files")
    return found == len(example_files)


def main():
    """Run all verification checks"""
    print("\n" + "="*70)
    print(" " * 15 + "QUANTUM PARTICLE SIMULATOR")
    print(" " * 15 + "Installation Verification")
    print("="*70)
    
    results = []
    
    # Check packages
    results.append(("Package Installation", check_imports()))
    
    # Check GPU
    gpu_ok = check_gpu()
    results.append(("GPU Support", gpu_ok))
    
    # Check source files
    results.append(("Source Files", check_source_files()))
    
    # Check examples
    results.append(("Example Files", check_examples()))
    
    # Test functionality
    results.append(("Basic Functionality", test_basic_functionality()))
    
    # Summary
    print("\n" + "="*70)
    print("VERIFICATION SUMMARY")
    print("="*70)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name:25s}: {status}")
        if not passed:
            all_passed = False
    
    print("="*70)
    
    if all_passed:
        print("\n🎉 Installation verified successfully!")
        print("\nNext steps:")
        print("  1. Run demo: python demo.py")
        print("  2. Run examples: python examples/example_01_particle_in_box.py")
        print("  3. Run tests: pytest tests/ -v")
        print("  4. Read QUICKSTART.md for more information")
        return 0
    else:
        print("\n⚠ Some checks failed. Please review the errors above.")
        print("\nCommon fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - For GPU: pip install torch --index-url https://download.pytorch.org/whl/cu118")
        return 1


if __name__ == "__main__":
    sys.exit(main())

