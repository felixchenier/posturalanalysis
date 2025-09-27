"""Tests for main application components."""

import pytest
import tempfile
from unittest.mock import patch, MagicMock

from src.app.dashboard import ObjectOrientedDashboard
from src.core.config import DashboardConfig


class TestObjectOrientedDashboard:
    """Test the main ObjectOrientedDashboard class."""
    
    def test_dashboard_initialization(self):
        """Test dashboard initialization."""
        dashboard = ObjectOrientedDashboard()
        
        # Check that all components are initialized
        assert dashboard.config is not None
        assert dashboard.data_manager is not None
        assert dashboard.phase_manager is not None
        assert dashboard.feature_calculator is not None
        assert dashboard.excel_exporter is not None
        assert dashboard.multi_condition_analyzer is not None
        assert dashboard.ui is not None
        assert dashboard.app is not None
        
        # Check component types
        assert isinstance(dashboard.config, DashboardConfig)
        
        # Check that components are properly connected
        assert dashboard.phase_manager.data_manager == dashboard.data_manager
        assert dashboard.feature_calculator.data_manager == dashboard.data_manager
    
    def test_config_loading_success(self):
        """Test successful configuration loading."""
        # Create a temporary config file
        config_content = """
sampling_rate: 100
dashboard:
  key_points:
    - Start
    - End
  slider_colors:
    Start: '#000000'
    End: '#FFFFFF'
  server:
    host: '0.0.0.0'
    port: 8080
    debug: true
"""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(config_content)
            config_path = f.name
        
        # Mock the config path
        with patch('app.dashboard.os.path.join', return_value=config_path):
            dashboard = ObjectOrientedDashboard()
            
            assert dashboard.config.sampling_rate == 100
            assert dashboard.config.host == '0.0.0.0'
            assert dashboard.config.port == 8080
            assert dashboard.config.debug is True
            assert len(dashboard.config.key_points) == 2
    
    def test_config_loading_file_not_found(self):
        """Test configuration loading when file doesn't exist."""
        with patch('app.dashboard.os.path.join', return_value='/nonexistent/path.yaml'):
            dashboard = ObjectOrientedDashboard()
            
            # Should use defaults when config file doesn't exist
            assert dashboard.config.sampling_rate == 200
            assert dashboard.config.host == '127.0.0.1'
            assert dashboard.config.port == 8052
            assert dashboard.config.debug is False
    
    def test_config_loading_invalid_yaml(self):
        """Test configuration loading with invalid YAML."""
        # Create a temporary file with invalid YAML
        invalid_yaml = "invalid: yaml: content: ["
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write(invalid_yaml)
            config_path = f.name
        
        with patch('app.dashboard.os.path.join', return_value=config_path):
            dashboard = ObjectOrientedDashboard()
            
            # Should use defaults when YAML is invalid
            assert dashboard.config.sampling_rate == 200
            assert dashboard.config.host == '127.0.0.1'
            assert dashboard.config.port == 8052
    
    def test_app_creation(self):
        """Test Dash app creation."""
        dashboard = ObjectOrientedDashboard()
        
        # Check that app is created
        assert dashboard.app is not None
        
        # Check app configuration
        assert dashboard.app.config.suppress_callback_exceptions is True
        
        # Check that layout is set
        assert dashboard.app.layout is not None
    
    def test_callbacks_setup(self):
        """Test that callbacks are properly set up."""
        dashboard = ObjectOrientedDashboard()
        
        # Check that app has callbacks registered
        assert hasattr(dashboard.app, 'callback_map')
        assert len(dashboard.app.callback_map) > 0
        
        # Check for some expected callback IDs
        callback_outputs = [str(callback) for callback in dashboard.app.callback_map.keys()]
        callback_str = ' '.join(callback_outputs)
        
        # Should have main upload callback
        assert 'upload-data' in callback_str
        assert 'main-graph' in callback_str
        assert 'upload-status' in callback_str
    
    @patch('app.dashboard.ObjectOrientedDashboard.run')
    def test_run_method_called(self, mock_run):
        """Test that run method can be called."""
        dashboard = ObjectOrientedDashboard()
        dashboard.run()
        
        mock_run.assert_called_once()
    
    def test_run_method_parameters(self):
        """Test run method with different parameters."""
        dashboard = ObjectOrientedDashboard()
        
        # Mock the app.run method to avoid actually starting server
        with patch.object(dashboard.app, 'run') as mock_app_run:
            # Test with default parameters
            dashboard.run()
            mock_app_run.assert_called_with(
                debug=False,
                host='127.0.0.1',
                port=8052,
                dev_tools_ui=False,
                dev_tools_props_check=False
            )
            
            # Test with custom parameters
            dashboard.run(debug=True, host='0.0.0.0', port=8080)
            mock_app_run.assert_called_with(
                debug=True,
                host='0.0.0.0',
                port=8080,
                dev_tools_ui=True,
                dev_tools_props_check=True
            )
    
    def test_component_integration(self, sample_data):
        """Test integration between components."""
        dashboard = ObjectOrientedDashboard()
        
        # Load data into data manager
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        
        # Update phase manager
        dashboard.phase_manager._update_default_positions()
        
        # Check that phase manager has access to data
        assert dashboard.phase_manager.data_manager.data is not None
        assert len(dashboard.phase_manager._positions) > 0
        
        # Check that feature calculator has access to data
        assert dashboard.feature_calculator.data_manager.data is not None
        
        # Check that excel exporter has access to all components
        assert dashboard.excel_exporter.data_manager.data is not None
        assert dashboard.excel_exporter.phase_manager is not None
        assert dashboard.excel_exporter.feature_calculator is not None
    
    def test_error_handling_in_initialization(self):
        """Test error handling during initialization."""
        # Test with missing dependencies (should be handled gracefully)
        with patch('app.dashboard.DataManager', side_effect=ImportError("Missing dependency")):
            with pytest.raises(ImportError):
                ObjectOrientedDashboard()
    
    def test_custom_index_string(self):
        """Test that custom HTML index string is set."""
        dashboard = ObjectOrientedDashboard()
        
        # Check that custom index string is set
        assert hasattr(dashboard.app, 'index_string')
        assert 'scroll-behavior: smooth' in dashboard.app.index_string
        assert 'notification' in dashboard.app.index_string
        assert '@keyframes slideIn' in dashboard.app.index_string
    
    def test_server_startup_info(self):
        """Test server startup information display."""
        dashboard = ObjectOrientedDashboard()
        
        with patch('builtins.print') as mock_print:
            with patch.object(dashboard.app, 'run', side_effect=KeyboardInterrupt):
                try:
                    dashboard.run()
                except KeyboardInterrupt:
                    pass
                
                # Check that startup info was printed
                print_calls = [call[0][0] for call in mock_print.call_args_list]
                print_output = ' '.join(print_calls)
                
                assert 'Starting dashboard server' in print_output
                assert '127.0.0.1' in print_output
                assert '8052' in print_output
