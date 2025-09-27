#!/usr/bin/env python3
"""
Test Suite Validation Script

This script validates the test suite structure and ensures all components
have appropriate test coverage.

Usage:
    python tests/validate_test_suite.py
"""

import sys
import os
from pathlib import Path
import importlib.util
import ast

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))


def find_source_modules():
    """Find all Python modules in the src directory."""
    src_dir = project_root / "src"
    modules = []
    
    for py_file in src_dir.rglob("*.py"):
        if py_file.name != "__init__.py":
            relative_path = py_file.relative_to(src_dir)
            module_name = str(relative_path).replace(os.sep, ".").replace(".py", "")
            modules.append({
                'name': module_name,
                'path': py_file,
                'relative_path': relative_path
            })
    
    return modules


def find_test_files():
    """Find all test files in the tests directory."""
    tests_dir = Path(__file__).parent
    test_files = []
    
    for py_file in tests_dir.glob("test_*.py"):
        test_files.append({
            'name': py_file.stem,
            'path': py_file
        })
    
    return test_files


def analyze_test_coverage():
    """Analyze test coverage for source modules."""
    source_modules = find_source_modules()
    test_files = find_test_files()
    
    print("🔍 Test Coverage Analysis")
    print("=" * 50)
    
    # Map test files to source modules
    test_mapping = {
        'test_core': ['core.config'],
        'test_data': ['data.manager', 'data.models'],
        'test_analysis': ['analysis.phase_manager', 'analysis.feature_calculator', 'analysis.multi_condition'],
        'test_export': ['export.excel_exporter'],
        'test_ui': ['ui.dashboard_ui'],
        'test_app': ['app.dashboard'],
        'test_callbacks': ['app.callbacks'],
        'test_utils': ['utils.constants'],
        'test_integration': ['app.dashboard']  # Integration tests
    }
    
    covered_modules = set()
    for test_name, modules in test_mapping.items():
        covered_modules.update(modules)
    
    print(f"📊 Found {len(source_modules)} source modules")
    print(f"🧪 Found {len(test_files)} test files")
    print()
    
    # Check coverage
    uncovered_modules = []
    for module in source_modules:
        if module['name'] not in covered_modules:
            uncovered_modules.append(module['name'])
    
    if uncovered_modules:
        print("⚠️  Modules without dedicated tests:")
        for module in uncovered_modules:
            print(f"   - {module}")
        print()
    
    # Check for test files without source modules
    test_names = [tf['name'] for tf in test_files]
    expected_tests = set(test_mapping.keys())
    
    missing_tests = expected_tests - set(test_names)
    if missing_tests:
        print("❌ Missing expected test files:")
        for test in missing_tests:
            print(f"   - {test}.py")
        print()
    
    extra_tests = set(test_names) - expected_tests
    if extra_tests:
        print("➕ Additional test files:")
        for test in extra_tests:
            print(f"   - {test}.py")
        print()
    
    coverage_percentage = (len(covered_modules) / len(source_modules)) * 100
    print(f"📈 Test Coverage: {coverage_percentage:.1f}% ({len(covered_modules)}/{len(source_modules)} modules)")
    
    return coverage_percentage > 80


def validate_test_structure():
    """Validate test file structure and imports."""
    print("\n🏗️  Test Structure Validation")
    print("=" * 50)
    
    tests_dir = Path(__file__).parent
    required_files = [
        '__init__.py',
        'conftest.py',
        'pytest.ini',
        'requirements.txt',
        'README.md',
        'run_tests.py'
    ]
    
    missing_files = []
    for file_name in required_files:
        if not (tests_dir / file_name).exists():
            missing_files.append(file_name)
    
    if missing_files:
        print("❌ Missing required files:")
        for file_name in missing_files:
            print(f"   - {file_name}")
        return False
    else:
        print("✅ All required test infrastructure files present")
    
    # Check legacy directory
    legacy_dir = tests_dir / "legacy"
    if legacy_dir.exists():
        legacy_files = list(legacy_dir.glob("test_*.py"))
        print(f"📦 Legacy tests: {len(legacy_files)} files organized")
    
    return True


def validate_test_imports():
    """Validate that test files can be imported."""
    print("\n📥 Test Import Validation")
    print("=" * 50)
    
    tests_dir = Path(__file__).parent
    test_files = list(tests_dir.glob("test_*.py"))
    
    failed_imports = []
    for test_file in test_files:
        try:
            spec = importlib.util.spec_from_file_location(test_file.stem, test_file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                print(f"✅ {test_file.name}: Import successful")
            else:
                print(f"❌ {test_file.name}: Could not create module spec")
                failed_imports.append(test_file.name)
        except Exception as e:
            print(f"❌ {test_file.name}: Import failed - {e}")
            failed_imports.append(test_file.name)
    
    if failed_imports:
        print(f"\n❌ {len(failed_imports)} test files failed to import")
        return False
    else:
        print(f"\n✅ All {len(test_files)} test files imported successfully")
        return True


def count_test_functions():
    """Count test functions in each test file."""
    print("\n🧮 Test Function Count")
    print("=" * 50)
    
    tests_dir = Path(__file__).parent
    test_files = list(tests_dir.glob("test_*.py"))
    
    total_tests = 0
    for test_file in test_files:
        try:
            with open(test_file, 'r', encoding='utf-8') as f:
                tree = ast.parse(f.read())
            
            test_count = 0
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef) and node.name.startswith('test_'):
                    test_count += 1
            
            print(f"📝 {test_file.name}: {test_count} test functions")
            total_tests += test_count
            
        except Exception as e:
            print(f"❌ {test_file.name}: Could not analyze - {e}")
    
    print(f"\n📊 Total: {total_tests} test functions across {len(test_files)} files")
    return total_tests


def main():
    """Main validation function."""
    print("🧪 Postural Analysis Dashboard - Test Suite Validation")
    print("=" * 60)
    
    # Run all validations
    validations = [
        ("Test Coverage Analysis", analyze_test_coverage),
        ("Test Structure Validation", validate_test_structure),
        ("Test Import Validation", validate_test_imports),
    ]
    
    results = []
    for name, validator in validations:
        try:
            result = validator()
            results.append(result)
        except Exception as e:
            print(f"❌ {name} failed: {e}")
            results.append(False)
    
    # Count test functions
    test_count = count_test_functions()
    
    # Summary
    print("\n🎯 Validation Summary")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    if all(results):
        print("✅ All validations passed!")
        print(f"🧪 Test suite is ready with {test_count} test functions")
        print("\n🚀 To run tests:")
        print("   python tests/run_tests.py")
        print("   pytest tests/")
        return 0
    else:
        print(f"❌ {total - passed}/{total} validations failed")
        print("🔧 Please fix the issues above before running tests")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
