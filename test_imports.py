#!/usr/bin/env python3
"""
Comprehensive import and API test script
Tests all required imports and APIs to prevent runtime failures
Run this BEFORE testing the main script to save tokens
"""

import sys

def test_section(title):
    """Print a test section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_import(module_path, from_import=None, alias=None):
    """
    Test if a module/function can be imported

    Args:
        module_path: String like "torch" or "demucs.apply"
        from_import: String like "apply_model" for "from X import Y"
        alias: Optional alias for the import

    Returns:
        Tuple of (success: bool, imported_object, error_message)
    """
    try:
        if from_import:
            # from X import Y
            parts = module_path.split('.')
            mod = __import__(module_path, fromlist=[from_import])
            obj = getattr(mod, from_import)
            display = f"from {module_path} import {from_import}"
            if alias:
                display += f" as {alias}"
            print(f"  ✓ {display}")
            return True, obj, None
        else:
            # import X
            obj = __import__(module_path)
            for part in module_path.split('.')[1:]:
                obj = getattr(obj, part)
            display = f"import {module_path}"
            if alias:
                display += f" as {alias}"
            print(f"  ✓ {display}")
            return True, obj, None
    except Exception as e:
        display = f"from {module_path} import {from_import}" if from_import else f"import {module_path}"
        print(f"  ✗ {display}")
        print(f"    Error: {type(e).__name__}: {e}")
        return False, None, str(e)

def test_api(obj, attr_path, description):
    """
    Test if an object has a specific attribute/method

    Args:
        obj: The object to test
        attr_path: String like "backends.mps.is_available" for nested attributes
        description: Human-readable description

    Returns:
        Tuple of (success: bool, result, error_message)
    """
    try:
        current = obj
        for attr in attr_path.split('.'):
            current = getattr(current, attr)
        print(f"  ✓ {description}: {attr_path}")
        return True, current, None
    except Exception as e:
        print(f"  ✗ {description}: {attr_path}")
        print(f"    Error: {type(e).__name__}: {e}")
        return False, None, str(e)

def main():
    print("🧪 Comprehensive Import & API Test Suite")
    print("This will verify all dependencies before running the main script\n")

    all_passed = True
    results = {}

    # Test 1: Core Python libraries
    test_section("Core Python Libraries")
    success, os_mod, _ = test_import("os")
    all_passed &= success
    success, sys_mod, _ = test_import("sys")
    all_passed &= success
    success, pathlib_mod, _ = test_import("pathlib")
    all_passed &= success

    # Test 2: PyTorch
    test_section("PyTorch & TorchAudio")
    success, torch, err = test_import("torch")
    all_passed &= success
    results['torch'] = (success, torch, err)

    if torch:
        # Test MPS availability
        test_api(torch, "backends.mps.is_available", "MPS (Apple GPU) support")
        try:
            if torch.backends.mps.is_available():
                print(f"    ✓ MPS is available on this system")
            else:
                print(f"    ⚠ MPS not available (will use CPU)")
        except:
            pass

    success, torchaudio, err = test_import("torchaudio")
    all_passed &= success
    results['torchaudio'] = (success, torchaudio, err)

    # Test 3: Audio backends
    test_section("Audio I/O Backends")

    # Try different torchaudio load methods
    if torchaudio:
        print("\n  Testing torchaudio loading methods:")

        # Method 1: Direct load (newer API)
        success, load_fn, _ = test_api(torchaudio, "load", "torchaudio.load")

        # Method 2: Backend system
        print("\n  Checking available backends:")
        try:
            import torchaudio.backend
            print(f"    Available: {dir(torchaudio.backend)}")

            # Try soundfile backend
            try:
                import torchaudio.backend.soundfile_backend
                print(f"    ✓ soundfile_backend available")
                success, load_fn, _ = test_api(torchaudio.backend.soundfile_backend, "load", "soundfile load")
                success, save_fn, _ = test_api(torchaudio.backend.soundfile_backend, "save", "soundfile save")
            except ImportError as e:
                print(f"    ✗ soundfile_backend: {e}")
        except Exception as e:
            print(f"    ✗ Backend system: {e}")

    # Test soundfile directly
    success, sf, _ = test_import("soundfile")
    all_passed &= success
    if sf:
        test_api(sf, "read", "soundfile.read")
        test_api(sf, "write", "soundfile.write")

    # Test 4: NumPy
    test_section("NumPy")
    success, np, _ = test_import("numpy")
    all_passed &= success
    results['numpy'] = (success, np, _)

    # Test 5: Demucs
    test_section("Demucs Library")
    success, demucs, err = test_import("demucs")
    all_passed &= success
    results['demucs'] = (success, demucs, err)

    if demucs:
        print(f"    Version: {demucs.__version__}")

    # Test Demucs components
    success, pretrained, _ = test_import("demucs.pretrained")
    all_passed &= success

    if pretrained:
        success, get_model, _ = test_import("demucs.pretrained", "get_model")
        all_passed &= success

    success, apply_mod, _ = test_import("demucs.apply")
    all_passed &= success

    if apply_mod:
        success, apply_model, _ = test_import("demucs.apply", "apply_model")
        all_passed &= success

    # Test Demucs audio module (might require lameenc)
    print("\n  Testing demucs.audio (may require lameenc):")
    success, audio_mod, err = test_import("demucs.audio")
    if not success:
        print(f"    ⚠ demucs.audio not available: {err}")
        print(f"    → Will use alternative audio I/O (soundfile/torchaudio)")
    else:
        test_import("demucs.audio", "AudioFile")
        test_import("demucs.audio", "save_audio")

    # Test 6: Optional dependencies
    test_section("Optional Dependencies")
    test_import("scipy")
    test_import("tqdm")

    # Summary
    test_section("Summary")
    print(f"\nCore Dependencies Status:")
    print(f"  PyTorch: {'✓' if results.get('torch', (False,))[0] else '✗'}")
    print(f"  TorchAudio: {'✓' if results.get('torchaudio', (False,))[0] else '✗'}")
    print(f"  NumPy: {'✓' if results.get('numpy', (False,))[0] else '✗'}")
    print(f"  Demucs: {'✓' if results.get('demucs', (False,))[0] else '✗'}")
    print(f"  SoundFile: {'✓' if sf else '✗'}")

    print(f"\nRecommended Audio I/O Method:")
    if torchaudio and sf:
        print(f"  ✓ Use torchaudio.backend.soundfile_backend OR soundfile directly")
    elif sf:
        print(f"  ✓ Use soundfile directly")
    elif torchaudio:
        print(f"  ⚠ Use torchaudio (may have codec issues)")
    else:
        print(f"  ✗ No audio I/O available!")

    print("\n" + "="*60)
    if all_passed:
        print("✅ All critical tests passed!")
        print("\nYou can now run:")
        print("  python separate_stems.py test_audio.wav")
        return 0
    else:
        print("❌ Some tests failed!")
        print("\nRecommended fixes:")
        if not results.get('torch', (False,))[0]:
            print("  pip install torch torchaudio")
        if not results.get('demucs', (False,))[0]:
            print("  pip install demucs")
        if not sf:
            print("  pip install soundfile")
        return 1

if __name__ == '__main__':
    sys.exit(main())
