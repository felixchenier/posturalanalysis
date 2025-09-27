"""Integration tests for the complete postural analysis workflow."""

import pytest
import pandas as pd
import numpy as np
import base64
import io

from src.app.dashboard import ObjectOrientedDashboard
from src.data.models import ParticipantInfo


class TestCompleteWorkflow:
    """Test the complete analysis workflow from data upload to export."""
    
    def test_complete_analysis_workflow(self, sample_data, sample_participant_info):
        """Test the complete workflow from upload to export."""
        # Initialize dashboard
        dashboard = ObjectOrientedDashboard()
        
        # Step 1: Load data (simulate file upload)
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        # Load data
        success = dashboard.data_manager.load_excel_from_contents(contents)
        assert success is True
        
        # Step 2: Update phase positions
        dashboard.phase_manager._update_default_positions()
        assert len(dashboard.phase_manager._positions) > 0
        
        # Step 3: Set normalization
        dashboard.feature_calculator.set_normalization(
            normalized=sample_participant_info.normalize,
            foot_length=sample_participant_info.foot_length,
            foot_width=sample_participant_info.foot_width
        )
        
        # Step 4: Calculate features
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        assert features is not None
        assert len(features) > 0
        
        # Step 5: Export to Excel
        success, filename, file_content = dashboard.excel_exporter.export_to_excel(
            sample_participant_info, features
        )
        
        assert success is True
        assert filename is not None
        assert file_content is not None
        assert len(file_content) > 0
    
    def test_multi_condition_workflow(self, sample_data):
        """Test multi-condition analysis workflow."""
        dashboard = ObjectOrientedDashboard()
        
        # Create two different conditions
        condition1 = ParticipantInfo(
            participant_id="P001",
            eye_condition="Ouverts",
            surface_condition="Firm",
            foot_width=9.5,
            foot_length=25.0,
            normalize=True
        )
        
        condition2 = ParticipantInfo(
            participant_id="P001",
            eye_condition="Fermés",
            surface_condition="Foam",
            foot_width=9.5,
            foot_length=25.0,
            normalize=True
        )
        
        # Load data and calculate features for both conditions
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        # Condition 1
        dashboard.data_manager.load_excel_from_contents(contents)
        dashboard.phase_manager._update_default_positions()
        dashboard.feature_calculator.set_normalization(True, 25.0, 9.5)
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features1 = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Add to multi-condition analyzer
        condition_id1 = dashboard.multi_condition_analyzer.create_condition_identifier(condition1)
        dashboard.multi_condition_analyzer.add_analysis_result(condition_id1, condition1, features1)
        
        # Condition 2 (simulate different data by modifying existing data)
        modified_data = sample_data.copy()
        modified_data['COP AP'] = modified_data['COP AP'] * 1.2  # Simulate different condition
        modified_data['COP ML'] = modified_data['COP ML'] * 1.1
        
        buffer2 = io.BytesIO()
        modified_data.to_excel(buffer2, index=False)
        buffer2.seek(0)
        
        contents2 = base64.b64encode(buffer2.getvalue()).decode()
        contents2 = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents2}"
        
        dashboard.data_manager.load_excel_from_contents(contents2)
        dashboard.phase_manager._update_default_positions()
        boundaries2 = dashboard.phase_manager.get_phase_boundaries()
        features2 = dashboard.feature_calculator.calculate_all_phase_features(boundaries2)
        
        condition_id2 = dashboard.multi_condition_analyzer.create_condition_identifier(condition2)
        dashboard.multi_condition_analyzer.add_analysis_result(condition_id2, condition2, features2)
        
        # Check multi-condition results
        participant_conditions = dashboard.multi_condition_analyzer.get_participant_conditions("P001")
        assert len(participant_conditions) == 2
        assert condition_id1 in participant_conditions
        assert condition_id2 in participant_conditions
    
    def test_error_handling_workflow(self):
        """Test error handling throughout the workflow."""
        dashboard = ObjectOrientedDashboard()
        
        # Test with invalid Excel content
        invalid_contents = "data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,invalid"
        success = dashboard.data_manager.load_excel_from_contents(invalid_contents)
        assert success is False
        
        # Test feature calculation without data
        boundaries = {}
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        assert features is None or len(features) == 0
        
        # Test export without features
        participant_info = ParticipantInfo(participant_id="TEST")
        success, filename, content = dashboard.excel_exporter.export_to_excel(participant_info, {})
        assert success is False
    
    def test_phase_boundary_consistency(self, sample_data):
        """Test that phase boundaries are consistent throughout the workflow."""
        dashboard = ObjectOrientedDashboard()
        
        # Load data
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        dashboard.data_manager.load_excel_from_contents(contents)
        dashboard.phase_manager._update_default_positions()
        
        # Get boundaries
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        
        # Check that boundaries are consistent
        for phase_name, boundary in boundaries.items():
            assert boundary['start_time'] < boundary['end_time']
            assert boundary['start_idx'] < boundary['end_idx']
            assert boundary['start_idx'] >= 0
            assert boundary['end_idx'] < len(sample_data)
        
        # Check that phases don't overlap (except for adjacent phases)
        phase_names = list(boundaries.keys())
        for i in range(len(phase_names) - 1):
            current_phase = boundaries[phase_names[i]]
            next_phase = boundaries[phase_names[i + 1]]
            
            # Next phase should start where current phase ends (or after)
            assert next_phase['start_time'] >= current_phase['end_time']
    
    def test_feature_calculation_consistency(self, sample_data):
        """Test that feature calculations are consistent and reasonable."""
        dashboard = ObjectOrientedDashboard()
        
        # Load data
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        dashboard.data_manager.load_excel_from_contents(contents)
        dashboard.phase_manager._update_default_positions()
        
        # Calculate features
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Check feature consistency
        for phase_name, phase_features in features.items():
            # Duration should be positive
            if 'Duration' in phase_features:
                assert phase_features['Duration'] > 0
            
            # Standard deviations should be non-negative
            if 'SD_AP' in phase_features:
                assert phase_features['SD_AP'] >= 0
            if 'SD_ML' in phase_features:
                assert phase_features['SD_ML'] >= 0
            
            # Path length should be positive
            if 'PathLength_2D' in phase_features:
                assert phase_features['PathLength_2D'] >= 0
            
            # Mean velocity should be non-negative
            if 'MeanVelocity_2D' in phase_features:
                assert phase_features['MeanVelocity_2D'] >= 0
    
    def test_normalization_effects(self, sample_data):
        """Test that normalization affects features appropriately."""
        dashboard = ObjectOrientedDashboard()
        
        # Load data
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        dashboard.data_manager.load_excel_from_contents(contents)
        dashboard.phase_manager._update_default_positions()
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        
        # Calculate features without normalization
        dashboard.feature_calculator.set_normalization(False)
        features_raw = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Calculate features with normalization
        dashboard.feature_calculator.set_normalization(True, 25.0, 10.0)
        features_normalized = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        # Compare features
        for phase_name in features_raw.keys():
            if phase_name in features_normalized:
                raw_features = features_raw[phase_name]
                norm_features = features_normalized[phase_name]
                
                # AP features should be different when normalized
                if 'Mean_AP' in raw_features and 'Mean_AP' in norm_features:
                    # Normalized values should be smaller (divided by foot length)
                    if raw_features['Mean_AP'] != 0:
                        ratio = abs(norm_features['Mean_AP'] / raw_features['Mean_AP'])
                        assert ratio < 1.0  # Should be smaller after normalization
                
                # ML features should be different when normalized
                if 'Mean_ML' in raw_features and 'Mean_ML' in norm_features:
                    if raw_features['Mean_ML'] != 0:
                        ratio = abs(norm_features['Mean_ML'] / raw_features['Mean_ML'])
                        assert ratio < 1.0  # Should be smaller after normalization
                
                # Temporal features should be the same
                if 'Duration' in raw_features and 'Duration' in norm_features:
                    assert raw_features['Duration'] == norm_features['Duration']
