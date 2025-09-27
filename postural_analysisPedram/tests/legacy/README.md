# Legacy Tests

This directory contains legacy test files that were scattered throughout the project. These tests have been moved here for organization purposes.

## Contents

### Dashboard Tests
- `test_dashboard_*.py` - Various dashboard functionality tests
- `test_*_layout.py` - Layout and UI tests
- `test_*_sliders.py` - Slider and interaction tests

### Performance Tests
- `test_performance.py` - Performance testing
- `test_slider_performance.py` - Slider performance tests

### Feature Tests
- `test_indices_*.py` - Index and calculation tests
- `test_*_fix.py` - Bug fix verification tests

### Integration Tests
- `test_run.py` - Basic integration test
- `test_simple_graph.py` - Graph functionality test

## Migration Notes

These tests may need to be updated to work with the new organized test structure. Consider:

1. **Updating imports** to use the new module structure
2. **Converting to pytest format** if using other test frameworks
3. **Adding proper fixtures** from `conftest.py`
4. **Integrating useful tests** into the main test suite

## Recommendation

Review these tests and migrate useful functionality to the organized test suite in the parent directory.
