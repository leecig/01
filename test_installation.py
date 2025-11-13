#!/usr/bin/env python3
"""
Test script to verify installation and imports.
Run this to check if everything is set up correctly.
"""

import sys
import platform


def test_python_version():
    """Check Python version."""
    print("Testing Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} (Need 3.7+)")
        return False


def test_imports():
    """Test if required modules can be imported."""
    print("\nTesting imports...")
    
    modules = {
        'google.auth': 'google-auth',
        'google_auth_oauthlib': 'google-auth-oauthlib',
        'googleapiclient': 'google-api-python-client',
        'requests': 'requests'
    }
    
    all_ok = True
    for module, package in modules.items():
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} (run: pip install {package})")
            all_ok = False
    
    return all_ok


def test_scripts():
    """Test if scripts can be imported."""
    print("\nTesting scripts...")
    
    scripts = [
        'google_history_retriever',
        'chrome_history_local',
        'example_usage'
    ]
    
    all_ok = True
    for script in scripts:
        try:
            __import__(script)
            print(f"✓ {script}.py")
        except ImportError as e:
            print(f"✗ {script}.py: {e}")
            all_ok = False
        except Exception as e:
            # Script might fail on import due to missing credentials, but syntax is OK
            if "credentials.json" in str(e) or "History" in str(e):
                print(f"✓ {script}.py (syntax OK)")
            else:
                print(f"⚠ {script}.py: {e}")
    
    return all_ok


def test_chrome_path():
    """Check if Chrome history database exists."""
    print("\nTesting Chrome installation...")
    
    from pathlib import Path
    
    paths = {
        'Linux': Path.home() / '.config/google-chrome/Default/History',
        'Darwin': Path.home() / 'Library/Application Support/Google/Chrome/Default/History',
        'Windows': Path(os.getenv('LOCALAPPDATA', '')) / 'Google/Chrome/User Data/Default/History'
    }
    
    system = platform.system()
    chrome_path = paths.get(system)
    
    if chrome_path and chrome_path.exists():
        print(f"✓ Chrome history found at: {chrome_path}")
        return True
    else:
        print(f"⚠ Chrome history not found (expected at: {chrome_path})")
        print("  This is OK if Chrome is running or not installed")
        return True


def test_credentials():
    """Check if OAuth credentials exist."""
    print("\nTesting OAuth credentials...")
    
    from pathlib import Path
    
    creds_file = Path('credentials.json')
    token_file = Path('token.pickle')
    
    if creds_file.exists():
        print(f"✓ credentials.json found")
    else:
        print(f"⚠ credentials.json not found")
        print("  You'll need this for google_history_retriever.py")
        print("  See SETUP_GUIDE.md for instructions")
    
    if token_file.exists():
        print(f"✓ token.pickle found (already authenticated)")
    else:
        print(f"ℹ token.pickle not found (will be created on first run)")
    
    return True


def main():
    """Run all tests."""
    print("="*80)
    print("Google History Retriever - Installation Test")
    print("="*80)
    print()
    
    results = []
    
    results.append(("Python Version", test_python_version()))
    results.append(("Required Modules", test_imports()))
    results.append(("Script Files", test_scripts()))
    results.append(("Chrome Installation", test_chrome_path()))
    results.append(("OAuth Credentials", test_credentials()))
    
    print("\n" + "="*80)
    print("Test Summary")
    print("="*80)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "="*80)
    if all_passed:
        print("✓ All tests passed! You're ready to use the scripts.")
        print("\nNext steps:")
        print("1. For OAuth method: Get credentials.json (see SETUP_GUIDE.md)")
        print("2. For local method: Close Chrome and run chrome_history_local.py")
        print("3. See QUICK_START.md for usage examples")
    else:
        print("⚠ Some tests failed. Please install missing dependencies:")
        print("\n  pip install -r requirements.txt")
        print("\nThen run this test again.")
    print("="*80)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    import os
    sys.exit(main())
