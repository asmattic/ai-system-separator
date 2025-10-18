#!/usr/bin/env python3
"""
Installation test script for AI Stem Separation
Verifies that all dependencies are correctly installed
"""

import sys
import importlib

def test_import(module_name, package_name=None):
    """Test if a module can be imported."""
    display_name = package_name or module_name
    try:
        importlib.import_module(module_name)
        print(f"  ✓ {display_name}")
        return True
    except ImportError as e:
        print(f"  ✗ {display_name} - {e}")
        return False

def main():
    print("🧪 Testing AI Stem Separation Installation")
    print("=" * 50)

    all_passed = True

    # Test Python version
    print("\n📋 Python Version:")
    py_version = sys.version_info
    if py_version.major == 3 and py_version.minor >= 9:
        print(f"  ✓ Python {py_version.major}.{py_version.minor}.{py_version.micro}")
    else:
        print(f"  ✗ Python {py_version.major}.{py_version.minor}.{py_version.micro} (requires 3.9+)")
        all_passed = False

    # Test core dependencies
    print("\n📦 Core Dependencies:")
    all_passed &= test_import("torch", "PyTorch")
    all_passed &= test_import("torchaudio", "TorchAudio")
    all_passed &= test_import("demucs", "Demucs")

    # Test PyTorch features
    if test_import("torch"):
        import torch
        print("\n🔧 PyTorch Configuration:")
        print(f"  • Version: {torch.__version__}")

        # Check for Apple Silicon GPU support
        if hasattr(torch.backends, 'mps'):
            if torch.backends.mps.is_available():
                print(f"  ✓ MPS (Apple Silicon GPU) available")
            else:
                print(f"  ⚠ MPS not available (will use CPU)")

        if torch.cuda.is_available():
            print(f"  ✓ CUDA available (GPU: {torch.cuda.get_device_name(0)})")

    # Test optional dependencies
    print("\n📦 Optional Dependencies:")
    test_import("soundfile", "SoundFile")
    test_import("numpy", "NumPy")

    # Test Demucs functionality
    print("\n🎵 Testing Demucs:")
    try:
        from demucs.pretrained import get_model_from_args
        from demucs.apply import BagOfModels
        print("  ✓ Demucs API accessible")

        # Try to list available models
        try:
            import demucs.api
            print("  ✓ Demucs Separator API ready")
        except Exception as e:
            print(f"  ⚠ Demucs Separator API: {e}")
    except Exception as e:
        print(f"  ✗ Demucs test failed: {e}")
        all_passed = False

    # Summary
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All tests passed! Installation is ready.")
        print("\nNext steps:")
        print("  1. Run: python separate_stems.py --help")
        print("  2. Try: python separate_stems.py your_song.mp3")
        return 0
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nTo fix:")
        print("  1. Ensure virtual environment is activated:")
        print("     source venv/bin/activate")
        print("  2. Reinstall dependencies:")
        print("     pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(main())
