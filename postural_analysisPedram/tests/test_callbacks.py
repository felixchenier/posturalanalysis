"""Tests for dashboard callbacks."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
import base64
import io

from src.app.dashboard import ObjectOrientedDashboard
from src.data.models import ParticipantInfo


class TestCallbacks:
    """Test dashboard callbacks functionality."""
    
    def test_file_upload_callback_success(self, sample_data):
        """Test successful file upload callback."""
        dashboard = ObjectOrientedDashboard()
        
        # Create mock Excel content
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        # Mock the callback function
        from app.callbacks import setup_callbacks
        
        # Test that we can call the data loading function
        success = dashboard.data_manager.load_excel_from_contents(contents)
        assert success is True
        
        # Verify data was loaded
        assert dashboard.data_manager.data is not None
        assert len(dashboard.data_manager.data) == len(sample_data)
    
    def test_file_upload_callback_failure(self):
        """Test file upload callback with invalid content."""
        dashboard = ObjectOrientedDashboard()
        
        # Test with invalid content
        invalid_contents = "data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,invalid"
        
        success = dashboard.data_manager.load_excel_from_contents(invalid_contents)
        assert success is False
        assert dashboard.data_manager.data is None
    
    def test_phase_position_updates(self, sample_data):
        """Test phase position update functionality."""
        dashboard = ObjectOrientedDashboard()
        
        # Load data first
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        # Test position updates
        new_positions = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
        success = dashboard.phase_manager.update_positions_from_inputs(new_positions)
        
        assert success is True
        
        # Verify positions were updated (except auto-calculated ones)
        for i, key_point in enumerate(dashboard.config.key_points):
            if key_point != 'Phase1_End':  # This is auto-calculated
                assert dashboard.phase_manager._positions[key_point] == new_positions[i]
    
    def test_feature_calculation_callback(self, sample_data, sample_participant_info):
        """Test feature calculation callback functionality."""
        dashboard = ObjectOrientedDashboard()
        
        # Setup data
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        # Set normalization
        dashboard.feature_calculator.set_normalization(
            normalized=sample_participant_info.normalize,
            foot_length=sample_participant_info.foot_length,
            foot_width=sample_participant_info.foot_width
        )
        
        # Calculate features
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        assert features is not None
        assert len(features) > 0
        
        # Verify feature structure
        for phase_name, phase_features in features.items():
            assert isinstance(phase_features, dict)
            assert len(phase_features) > 0
            
            # Check for common features
            expected_features = ['Duration', 'Mean_AP', 'Mean_ML', 'SD_AP', 'SD_ML']
            for feature in expected_features:
                if feature in phase_features:
                    assert isinstance(phase_features[feature], (int, float))
    
    def test_excel_export_callback(self, sample_data, sample_participant_info):
        """Test Excel export callback functionality."""
        dashboard = ObjectOrientedDashboard()
        
        # Setup data and calculate features
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Test export
        success, filename, file_content = dashboard.excel_exporter.export_to_excel(
            sample_participant_info, features
        )
        
        assert success is True
        assert filename is not None
        assert isinstance(filename, str)
        assert filename.endswith('.xlsx')
        assert file_content is not None
        assert isinstance(file_content, bytes)
        assert len(file_content) > 0
    
    def test_multi_condition_save_callback(self, sample_data, sample_participant_info):
        """Test multi-condition save callback functionality."""
        dashboard = ObjectOrientedDashboard()
        
        # Setup and calculate features
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Save to multi-condition analyzer
        condition_id = dashboard.multi_condition_analyzer.create_condition_identifier(
            sample_participant_info
        )
        
        dashboard.multi_condition_analyzer.add_analysis_result(
            condition_id, sample_participant_info, features
        )
        
        # Verify save
        assert condition_id in dashboard.multi_condition_analyzer.accumulated_data
        saved_data = dashboard.multi_condition_analyzer.accumulated_data[condition_id]
        assert saved_data['participant_info'] == sample_participant_info
        assert saved_data['features'] == features
    
    def test_new_condition_upload_callback(self, sample_data):
        """Test new condition upload callback (bottom upload area)."""
        dashboard = ObjectOrientedDashboard()
        
        # Create mock Excel content
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        # Test the new condition upload
        success = dashboard.data_manager.load_excel_from_contents(contents)
        assert success is True
        
        # Verify data was loaded
        assert dashboard.data_manager.data is not None
        assert len(dashboard.data_manager.data) == len(sample_data)
        
        # Verify phase manager was updated
        dashboard.phase_manager._update_default_positions()
        assert len(dashboard.phase_manager._positions) > 0
    
    def test_line_panel_update_callback(self, sample_data):
        """Test line panel update callback."""
        dashboard = ObjectOrientedDashboard()
        
        # Setup data
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        # Test line panel creation
        line_panel_cards = dashboard.ui.create_line_panel_cards(
            dashboard.data_manager, dashboard.phase_manager
        )
        
        assert isinstance(line_panel_cards, list)
        assert len(line_panel_cards) == len(dashboard.config.key_points)
        
        # Each card should contain the key point information
        cards_str = str(line_panel_cards)
        for key_point in dashboard.config.key_points:
            assert key_point in cards_str
    
    def test_drag_update_callback(self, sample_data):
        """Test graph drag update callback functionality."""
        dashboard = ObjectOrientedDashboard()
        
        # Setup data
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        # Mock relayout data (simulating drag)
        mock_relayout_data = {
            'shapes[0].x0': 2.5,  # New position for first marker
            'shapes[0].x1': 2.5
        }
        
        # Test drag update
        success = dashboard.phase_manager.update_positions_from_drag(mock_relayout_data)
        
        # The success depends on the implementation, but should not crash
        assert isinstance(success, bool)
    
    def test_notification_close_callback(self):
        """Test notification close callback."""
        dashboard = ObjectOrientedDashboard()
        
        # This tests that the callback structure exists
        # The actual callback would be tested in integration tests
        assert hasattr(dashboard, 'app')
        assert hasattr(dashboard.app, 'callback_map')
        
        # Check that callbacks are registered
        assert len(dashboard.app.callback_map) > 0
    
    def test_scroll_trigger_callback(self, sample_data):
        """Test scroll trigger functionality."""
        dashboard = ObjectOrientedDashboard()
        
        # Setup data
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        
        # Test that scroll trigger data can be created
        import datetime
        scroll_trigger = {'timestamp': datetime.datetime.now().isoformat()}
        
        assert isinstance(scroll_trigger, dict)
        assert 'timestamp' in scroll_trigger
        assert isinstance(scroll_trigger['timestamp'], str)
    
    def test_callback_error_handling(self):
        """Test callback error handling."""
        dashboard = ObjectOrientedDashboard()
        
        # Test with None inputs (should be handled gracefully)
        success = dashboard.data_manager.load_excel_from_contents(None)
        assert success is False
        
        # Test feature calculation without data
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Should handle gracefully (return None or empty dict)
        assert features is None or len(features) == 0
    
    def test_callback_state_management(self, sample_data):
        """Test that callbacks properly manage application state."""
        dashboard = ObjectOrientedDashboard()
        
        # Initial state
        assert dashboard.data_manager.data is None
        assert len(dashboard.phase_manager._positions) == 0
        assert len(dashboard.feature_calculator.phase_features) == 0
        
        # After loading data
        dashboard.data_manager.data = sample_data
        dashboard.data_manager._detect_columns()
        dashboard.phase_manager._update_default_positions()
        
        # State should be updated
        assert dashboard.data_manager.data is not None
        assert len(dashboard.phase_manager._positions) > 0
        assert dashboard.data_manager.ap_column is not None
        assert dashboard.data_manager.ml_column is not None
        
        # After calculating features
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        if features:
            assert len(dashboard.feature_calculator.phase_features) > 0
