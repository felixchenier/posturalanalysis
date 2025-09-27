"""Tests for analysis components."""

import pytest
import pandas as pd
import numpy as np

from src.analysis.phase_manager import PhaseLineManager
from src.analysis.feature_calculator import FeatureCalculator
from src.analysis.multi_condition import MultiConditionAnalyzer
from src.data.manager import DataManager
from src.data.models import ParticipantInfo
from src.core.config import DashboardConfig


class TestPhaseLineManager:
    """Test the PhaseLineManager class."""
    
    def test_phase_manager_initialization(self):
        """Test PhaseLineManager initialization."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        
        assert phase_manager.config == config
        assert phase_manager.data_manager == data_manager
        assert isinstance(phase_manager._positions, dict)
    
    def test_default_positions_setup(self, sample_data):
        """Test setting up default phase positions."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        phase_manager._update_default_positions()
        
        # Check that all key points have positions
        for key_point in config.key_points:
            assert key_point in phase_manager._positions
            assert isinstance(phase_manager._positions[key_point], (int, float))
        
        # Check that positions are in ascending order
        positions = [phase_manager._positions[kp] for kp in config.key_points]
        assert positions == sorted(positions)
    
    def test_phase1_end_auto_calculation(self, sample_data):
        """Test automatic calculation of Phase1_End."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        phase_manager._update_default_positions()
        
        # Set specific positions for Phase1_start and Phase2_End
        phase_manager._positions['Phase1_start'] = 3.0
        phase_manager._positions['Phase2_End'] = 7.0
        
        phase_manager._calculate_phase1_end()
        
        # Phase1_End should be midpoint
        expected_phase1_end = (3.0 + 7.0) / 2
        assert phase_manager._positions['Phase1_End'] == expected_phase1_end
    
    def test_position_updates_from_inputs(self, sample_data):
        """Test updating positions from time inputs."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        phase_manager._update_default_positions()
        
        # Test position updates
        new_values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
        success = phase_manager.update_positions_from_inputs(new_values)
        
        assert success is True
        
        # Check that positions were updated (except Phase1_End which is auto-calculated)
        for i, key_point in enumerate(config.key_points):
            if key_point != 'Phase1_End':
                assert phase_manager._positions[key_point] == new_values[i]
    
    def test_phase_boundaries_calculation(self, sample_data, sample_phase_boundaries):
        """Test calculation of phase boundaries."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        phase_manager._positions = sample_phase_boundaries
        
        boundaries = phase_manager.get_phase_boundaries()
        
        # Check that all expected phases are present
        expected_phases = [
            'Quite_standing', 'BS', 'Leaning', 'Phase1', 
            'Phase2', 'fin_BS', 'fin_leaning', 'fin_Quite_standing'
        ]
        
        for phase in expected_phases:
            assert phase in boundaries
            assert 'start_time' in boundaries[phase]
            assert 'end_time' in boundaries[phase]
            assert 'start_idx' in boundaries[phase]
            assert 'end_idx' in boundaries[phase]
    
    def test_vertical_lines_generation(self, sample_data, sample_phase_boundaries):
        """Test generation of vertical lines for plotting."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        phase_manager._positions = sample_phase_boundaries
        
        lines = phase_manager.get_vertical_lines()
        
        # Should have one line per key point
        assert len(lines) == len(config.key_points)
        
        # Each line should be a plotly trace
        for line in lines:
            assert hasattr(line, 'x')
            assert hasattr(line, 'y')
            assert hasattr(line, 'name')


class TestFeatureCalculator:
    """Test the FeatureCalculator class."""
    
    def test_feature_calculator_initialization(self):
        """Test FeatureCalculator initialization."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        calculator = FeatureCalculator(data_manager)
        
        assert calculator.data_manager == data_manager
        assert calculator.phase_features == {}
        assert calculator.normalized is False
    
    def test_normalization_settings(self):
        """Test setting normalization parameters."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        calculator = FeatureCalculator(data_manager)
        
        calculator.set_normalization(True, 25.0, 10.0)
        
        assert calculator.normalized is True
        assert calculator.foot_length == 25.0
        assert calculator.foot_width == 10.0
    
    def test_single_phase_feature_calculation(self, sample_data):
        """Test feature calculation for a single phase."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        calculator = FeatureCalculator(data_manager)
        
        # Calculate features for a subset of data
        start_idx = 100
        end_idx = 500
        phase_data = sample_data.iloc[start_idx:end_idx]
        
        features = calculator._calculate_phase_features(
            phase_data, 
            data_manager.time_column,
            data_manager.ap_column,
            data_manager.ml_column
        )
        
        # Check that basic features are calculated
        expected_features = [
            'Duration', 'Mean_AP', 'Mean_ML', 'SD_AP', 'SD_ML',
            'Amplitude_AP', 'Amplitude_ML', 'PathLength_2D', 'MeanVelocity_2D'
        ]
        
        for feature in expected_features:
            assert feature in features
            assert isinstance(features[feature], (int, float))
            assert not np.isnan(features[feature])
    
    def test_all_phases_feature_calculation(self, sample_data, sample_phase_boundaries):
        """Test feature calculation for all phases."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        calculator = FeatureCalculator(data_manager)
        
        # Mock phase boundaries
        boundaries = {}
        phase_names = ['Quite_standing', 'BS', 'Leaning', 'Phase1', 'Phase2', 'fin_BS', 'fin_leaning', 'fin_Quite_standing']
        
        for i, phase in enumerate(phase_names):
            start_time = i * 1.0
            end_time = (i + 1) * 1.0
            boundaries[phase] = {
                'start_time': start_time,
                'end_time': end_time,
                'start_idx': int(start_time * 200),  # Assuming 200Hz
                'end_idx': int(end_time * 200)
            }
        
        features = calculator.calculate_all_phase_features(boundaries)
        
        assert features is not None
        assert len(features) == len(phase_names)
        
        # Check that each phase has features
        for phase in phase_names:
            assert phase in features
            assert isinstance(features[phase], dict)
            assert len(features[phase]) > 0
    
    def test_summary_table_generation(self, sample_data, sample_phase_boundaries):
        """Test generation of summary table."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        calculator = FeatureCalculator(data_manager)
        
        # Set some mock features
        calculator.phase_features = {
            'Phase1': {'Duration': 1.5, 'Mean_AP': 0.1, 'Mean_ML': 0.2},
            'Phase2': {'Duration': 2.0, 'Mean_AP': 0.3, 'Mean_ML': 0.4}
        }
        
        summary_df = calculator.get_summary_table()
        
        assert isinstance(summary_df, pd.DataFrame)
        assert len(summary_df) == 2  # Two phases
        assert 'Duration' in summary_df.columns
        assert 'Mean_AP' in summary_df.columns
        assert 'Mean_ML' in summary_df.columns


class TestMultiConditionAnalyzer:
    """Test the MultiConditionAnalyzer class."""
    
    def test_multi_condition_analyzer_initialization(self):
        """Test MultiConditionAnalyzer initialization."""
        analyzer = MultiConditionAnalyzer()
        
        assert analyzer.accumulated_data == {}
    
    def test_condition_identifier_creation(self):
        """Test creation of condition identifiers."""
        analyzer = MultiConditionAnalyzer()
        
        participant_info = ParticipantInfo(
            participant_id="P001",
            eye_condition="Ouverts",
            surface_condition="Firm"
        )
        
        condition_id = analyzer.create_condition_identifier(participant_info)
        
        assert isinstance(condition_id, str)
        assert "P001" in condition_id
        assert "Ouverts" in condition_id
        assert "Firm" in condition_id
    
    def test_analysis_result_addition(self):
        """Test adding analysis results."""
        analyzer = MultiConditionAnalyzer()
        
        participant_info = ParticipantInfo(
            participant_id="P001",
            eye_condition="Ouverts",
            surface_condition="Firm"
        )
        
        features = {
            'Phase1': {'Duration': 1.5, 'Mean_AP': 0.1},
            'Phase2': {'Duration': 2.0, 'Mean_AP': 0.3}
        }
        
        condition_id = analyzer.create_condition_identifier(participant_info)  # Should be "P001_Ouverts_Firm_Raw"
        success = analyzer.add_analysis_result(condition_id, participant_info, features)
        
        assert success == True
        assert condition_id in analyzer.accumulated_data
        assert analyzer.accumulated_data[condition_id]['participant_info'] == participant_info
        assert analyzer.accumulated_data[condition_id]['features'] == features
    
    def test_duplicate_condition_prevention(self):
        """Test that duplicate conditions are prevented."""
        analyzer = MultiConditionAnalyzer()
        
        participant_info = ParticipantInfo(
            participant_id="P001",
            eye_condition="Ouverts",
            surface_condition="Firm",
            foot_width=10.5,
            foot_length=25.0
        )
        
        features = {
            'Phase1': {'Duration': 1.5, 'Mean_AP': 0.1},
            'Phase2': {'Duration': 2.0, 'Mean_AP': 0.3}
        }
        
        condition_id = analyzer.create_condition_identifier(participant_info)  # Should be "P001_Ouverts_Firm_Raw"
        
        # First addition should succeed
        success1 = analyzer.add_analysis_result(condition_id, participant_info, features)
        assert success1 == True
        assert analyzer.condition_exists(condition_id) == True
        assert len(analyzer.accumulated_data) == 1
        
        # Second addition with same condition_id should fail
        success2 = analyzer.add_analysis_result(condition_id, participant_info, features)
        assert success2 == False
        assert len(analyzer.accumulated_data) == 1  # Should still be 1
    
    def test_get_participant_conditions(self):
        """Test retrieving conditions for a participant."""
        analyzer = MultiConditionAnalyzer()
        
        # Add multiple conditions for same participant
        participant_info1 = ParticipantInfo(
            participant_id="P001",
            eye_condition="Ouverts",
            surface_condition="Firm"
        )
        
        participant_info2 = ParticipantInfo(
            participant_id="P001",
            eye_condition="Fermés",
            surface_condition="Foam"
        )
        
        features = {'Phase1': {'Duration': 1.5}}
        
        condition_id1 = analyzer.create_condition_identifier(participant_info1)
        condition_id2 = analyzer.create_condition_identifier(participant_info2)
        analyzer.add_analysis_result(condition_id1, participant_info1, features)
        analyzer.add_analysis_result(condition_id2, participant_info2, features)
        
        conditions = analyzer.get_participant_conditions("P001")
        
        assert len(conditions) == 2
        assert condition_id1 in conditions
        assert condition_id2 in conditions
    
    def test_condition_identifier_format(self):
        """Test that condition identifiers include participant ID."""
        analyzer = MultiConditionAnalyzer()
        
        participant_info = ParticipantInfo(
            participant_id="P001",
            eye_condition="Ouverts",
            surface_condition="Firm",
            normalize=True
        )
        
        condition_id = analyzer.create_condition_identifier(participant_info)
        
        # Should include participant ID and all condition details
        assert condition_id == "P001_Ouverts_Firm_Normalized"
        
        # Test without normalize
        participant_info.normalize = False
        condition_id_raw = analyzer.create_condition_identifier(participant_info)
        assert condition_id_raw == "P001_Ouverts_Firm_Raw"
        
        # Test different participant with same conditions
        participant_info2 = ParticipantInfo(
            participant_id="P002",
            eye_condition="Ouverts",
            surface_condition="Firm",
            normalize=True
        )
        
        condition_id2 = analyzer.create_condition_identifier(participant_info2)
        assert condition_id2 == "P002_Ouverts_Firm_Normalized"
        
        # Should be different from first participant
        assert condition_id != condition_id2
