# Test Suite - Postural Analysis Dashboard

This directory contains a comprehensive test suite for the Postural Analysis Dashboard project, organized following best practices for maintainable and scalable testing.

## 📁 Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── conftest.py                 # Pytest fixtures and configuration
├── pytest.ini                 # Pytest configuration file
├── requirements.txt            # Test-specific dependencies
├── run_tests.py               # Custom test runner script
├── README.md                  # This documentation
│
├── test_core.py               # Core configuration tests
├── test_data.py               # Data management tests
├── test_analysis.py           # Analysis components tests
├── test_export.py             # Export functionality tests
├── test_ui.py                 # User interface tests
├── test_app.py                # Main application tests
├── test_callbacks.py          # Dashboard callbacks tests
├── test_utils.py              # Utility components tests
├── test_integration.py        # Integration and workflow tests
│
└── legacy/                    # Legacy test files (organized)
    ├── README.md              # Legacy tests documentation
    └── test_*.py              # Moved legacy test files
```

## 🧪 Test Categories

### Unit Tests
- **test_core.py**: Configuration management and core utilities
- **test_data.py**: Data loading, validation, and management
- **test_analysis.py**: Phase management and feature calculation
- **test_export.py**: Excel export functionality
- **test_ui.py**: User interface components
- **test_utils.py**: Utility functions and constants
- **test_callbacks.py**: Dashboard callback functions

### Integration Tests
- **test_integration.py**: Complete workflow testing from data upload to export
- **test_app.py**: Main application initialization and coordination

### Legacy Tests
- **legacy/**: Previously scattered test files, organized for reference

## 🚀 Running Tests

### Using the Custom Test Runner

```bash
# Run all tests with verbose output
python tests/run_tests.py

# Run with coverage reporting
python tests/run_tests.py --coverage

# Run specific module tests
python tests/run_tests.py --module core
python tests/run_tests.py --module data
python tests/run_tests.py --module analysis

# Run only unit tests
python tests/run_tests.py --unit

# Run only integration tests
python tests/run_tests.py --integration

# Simple test runner (fallback)
python tests/run_tests.py --simple
```

### Using Pytest Directly

```bash
# Install test dependencies
pip install -r tests/requirements.txt

# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html --cov-report=term-missing

# Run specific test file
pytest tests/test_core.py

# Run tests with specific marker
pytest -m "unit"
pytest -m "integration"
pytest -m "slow"

# Run tests in parallel
pytest tests/ -n auto

# Generate HTML report
pytest tests/ --html=test_report.html
```

## 🔧 Test Configuration

### Fixtures (conftest.py)
- **sample_data**: Realistic postural data for testing
- **sample_excel_file**: Temporary Excel file with test data
- **sample_participant_info**: Mock participant information
- **dashboard_config**: Test configuration object
- **sample_phase_boundaries**: Predefined phase boundaries

### Markers
- `@pytest.mark.unit`: Unit tests for individual components
- `@pytest.mark.integration`: Integration tests for complete workflows
- `@pytest.mark.slow`: Tests that take longer to run
- `@pytest.mark.requires_data`: Tests requiring sample data files
- `@pytest.mark.ui`: User interface component tests
- `@pytest.mark.core`: Core functionality tests
- `@pytest.mark.analysis`: Analysis component tests
- `@pytest.mark.export`: Export functionality tests
- `@pytest.mark.callbacks`: Dashboard callback tests

## 📊 Test Coverage

The test suite aims for comprehensive coverage of:

### Core Components (90%+ coverage target)
- ✅ Configuration management
- ✅ Data loading and validation
- ✅ Phase boundary management
- ✅ Feature calculation algorithms
- ✅ Excel export functionality

### Integration Workflows (85%+ coverage target)
- ✅ Complete analysis workflow
- ✅ Multi-condition comparison
- ✅ Error handling and recovery
- ✅ State management consistency

### User Interface (75%+ coverage target)
- ✅ Layout generation
- ✅ Component creation
- ✅ Interactive elements
- ✅ Data visualization

## 🔍 Test Data

### Sample Data Generation
Tests use realistic synthetic postural data:
- **Duration**: 10 seconds at 200Hz (2000 data points)
- **AP Data**: Sinusoidal movement with noise
- **ML Data**: Cosine movement with noise
- **Format**: Pandas DataFrame with Time, COP AP, COP ML columns

### Participant Information
Mock participant data includes:
- Participant ID: TEST001
- Foot dimensions: 25.0cm length, 9.5cm width
- Test conditions: Eyes open/closed, Firm/Foam surface
- Normalization options: Enabled/disabled

## 🐛 Debugging Tests

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure src is in Python path
   export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
   # Or use the custom test runner which handles this
   python tests/run_tests.py
   ```

2. **Missing Dependencies**
   ```bash
   # Install test requirements
   pip install -r tests/requirements.txt
   ```

3. **Data-Related Failures**
   ```bash
   # Run tests that don't require external data
   pytest -m "not requires_data"
   ```

4. **Slow Tests**
   ```bash
   # Skip slow tests during development
   pytest -m "not slow"
   ```

### Verbose Debugging
```bash
# Maximum verbosity
pytest tests/ -vvv --tb=long

# Show local variables in tracebacks
pytest tests/ --tb=long --showlocals

# Drop into debugger on failures
pytest tests/ --pdb
```

## 📈 Performance Testing

### Benchmark Tests
```bash
# Run performance benchmarks
pytest tests/ -m "benchmark" --benchmark-only

# Compare performance over time
pytest tests/ --benchmark-compare
```

### Memory Usage
```bash
# Monitor memory usage during tests
pytest tests/ --memory-profiler
```

## 🔄 Continuous Integration

### GitHub Actions / CI Configuration
```yaml
# Example CI configuration
- name: Run Tests
  run: |
    pip install -r requirements.txt
    pip install -r tests/requirements.txt
    python tests/run_tests.py --coverage
```

### Pre-commit Hooks
```bash
# Run tests before commits
pytest tests/ --maxfail=1 -q
```

## 🎯 Testing Best Practices

### Writing New Tests
1. **Use descriptive names**: `test_feature_calculation_with_normalization`
2. **One assertion per concept**: Focus on single functionality
3. **Use fixtures**: Leverage conftest.py for common setup
4. **Mock external dependencies**: Isolate units under test
5. **Test edge cases**: Empty data, invalid inputs, boundary conditions

### Test Organization
1. **Group related tests**: Use classes to organize related functionality
2. **Use markers**: Tag tests appropriately for selective running
3. **Document complex tests**: Add docstrings explaining test purpose
4. **Keep tests independent**: Each test should be runnable in isolation

### Maintenance
1. **Update tests with code changes**: Keep tests synchronized
2. **Review test coverage**: Aim for high coverage of critical paths
3. **Refactor test code**: Apply same quality standards as production code
4. **Remove obsolete tests**: Clean up tests for removed functionality

## 📝 Contributing to Tests

### Adding New Tests
1. Choose appropriate test file based on component
2. Use existing fixtures when possible
3. Follow naming conventions
4. Add appropriate markers
5. Update this documentation if needed

### Modifying Existing Tests
1. Ensure changes don't break other tests
2. Update related tests if functionality changes
3. Maintain backward compatibility when possible
4. Document significant changes

## 🎉 Test Results

### Success Criteria
- ✅ All unit tests pass
- ✅ All integration tests pass
- ✅ Code coverage > 85%
- ✅ No critical performance regressions
- ✅ Documentation is up to date

### Reporting
Test results are available in multiple formats:
- **Console output**: Real-time test execution
- **HTML reports**: Detailed coverage and test results
- **XML reports**: For CI/CD integration
- **JSON reports**: For programmatic analysis

---

**Happy Testing! 🧪✨**

*For questions or issues with the test suite, refer to the main project documentation or create an issue in the project repository.*
