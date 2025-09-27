#!/usr/bin/env python3
"""
Comprehensive test runner for the Postural Analysis Dashboard.

This script runs all tests in the organized test suite and provides
detailed reporting of test results.

Usage:
    python tests/run_tests.py [options]
    
Options:
    --verbose, -v    : Verbose output
    --coverage, -c   : Run with coverage reporting
    --module, -m     : Run tests for specific module only
    --integration    : Run only integration tests
    --unit           : Run only unit tests
    --help, -h       : Show this help message
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))


def run_pytest(args):
    """Run pytest with specified arguments."""
    pytest_cmd = [sys.executable, "-m", "pytest"]
    
    # Add test directory
    test_dir = Path(__file__).parent
    pytest_cmd.append(str(test_dir))
    
    # Add arguments
    pytest_cmd.extend(args)
    
    print(f"🧪 Running command: {' '.join(pytest_cmd)}")
    print("=" * 60)
    
    try:
        result = subprocess.run(pytest_cmd, check=False)
        return result.returncode
    except FileNotFoundError:
        print("❌ pytest not found. Please install pytest:")
        print("   pip install pytest pytest-cov")
        return 1


def run_simple_tests():
    """Run tests without pytest (fallback)."""
    print("🧪 Running simple test discovery...")
    print("=" * 60)
    
    test_dir = Path(__file__).parent
    test_files = list(test_dir.glob("test_*.py"))
    
    if not test_files:
        print("❌ No test files found!")
        return 1
    
    print(f"📁 Found {len(test_files)} test files:")
    for test_file in test_files:
        print(f"   - {test_file.name}")
    
    print("\n🔍 Running import tests...")
    
    failed_imports = []
    for test_file in test_files:
        try:
            # Try to import the test module
            module_name = test_file.stem
            spec = __import__(module_name)
            print(f"✅ {module_name}: Import successful")
        except Exception as e:
            print(f"❌ {module_name}: Import failed - {e}")
            failed_imports.append(module_name)
    
    if failed_imports:
        print(f"\n❌ {len(failed_imports)} test modules failed to import")
        return 1
    else:
        print(f"\n✅ All {len(test_files)} test modules imported successfully")
        return 0


def main():
    """Main test runner function."""
    parser = argparse.ArgumentParser(
        description="Run tests for Postural Analysis Dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    
    parser.add_argument(
        "-c", "--coverage",
        action="store_true",
        help="Run with coverage reporting"
    )
    
    parser.add_argument(
        "-m", "--module",
        type=str,
        help="Run tests for specific module only (e.g., 'core', 'data', 'analysis')"
    )
    
    parser.add_argument(
        "--integration",
        action="store_true",
        help="Run only integration tests"
    )
    
    parser.add_argument(
        "--unit",
        action="store_true",
        help="Run only unit tests (exclude integration tests)"
    )
    
    parser.add_argument(
        "--simple",
        action="store_true",
        help="Run simple tests without pytest"
    )
    
    args = parser.parse_args()
    
    print("🚀 Postural Analysis Dashboard - Test Runner")
    print("=" * 60)
    
    if args.simple:
        return run_simple_tests()
    
    # Build pytest arguments
    pytest_args = []
    
    if args.verbose:
        pytest_args.append("-v")
    
    if args.coverage:
        pytest_args.extend([
            "--cov=src",
            "--cov-report=html",
            "--cov-report=term-missing"
        ])
    
    if args.module:
        pytest_args.append(f"test_{args.module}.py")
    
    if args.integration:
        pytest_args.append("test_integration.py")
    
    if args.unit:
        pytest_args.append("--ignore=test_integration.py")
    
    # Add default arguments for better output
    if not any(arg in pytest_args for arg in ["-v", "--verbose"]):
        pytest_args.append("-v")
    
    pytest_args.extend([
        "--tb=short",
        "--strict-markers"
    ])
    
    return run_pytest(pytest_args)


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
