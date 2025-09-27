"""Tests for UI components."""

import pytest
from dash import html, dcc

from src.ui.dashboard_ui import DashboardUI
from src.data.manager import DataManager
from src.analysis.phase_manager import PhaseLineManager
from src.analysis.feature_calculator import FeatureCalculator
from src.core.config import DashboardConfig


class TestDashboardUI:
    """Test the DashboardUI class."""
    
    def test_dashboard_ui_initialization(self):
        """Test DashboardUI initialization."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        assert ui.config == config
    
    def test_main_layout_creation(self):
        """Test creation of main dashboard layout."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        layout = ui.create_layout()
        
        assert isinstance(layout, html.Div)
        assert layout.children is not None
        assert len(layout.children) > 0
        
        # Check for key components
        layout_str = str(layout)
        assert "Tableau de Bord" in layout_str
        assert "upload-data" in layout_str
        assert "main-graph" in layout_str
        assert "participant-id" in layout_str
    
    def test_line_panel_cards_creation(self, sample_data):
        """Test creation of line panel cards."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        # Setup data manager and phase manager
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        phase_manager._update_default_positions()
        
        # Create line panel cards
        cards = ui.create_line_panel_cards(data_manager, phase_manager)
        
        assert isinstance(cards, list)
        assert len(cards) == len(config.key_points)
        
        # Each card should be an html.Div
        for card in cards:
            assert isinstance(card, html.Div)
            
        # Check that cards contain expected elements
        cards_str = str(cards)
        for key_point in config.key_points:
            assert key_point in cards_str
    
    def test_features_results_creation_empty(self):
        """Test features results creation with no features."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        data_manager = DataManager(config)
        feature_calculator = FeatureCalculator(data_manager)
        
        # Test with no features
        result = ui.create_features_results(feature_calculator)
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "Aucune caractéristique" in result_str
    
    def test_features_results_creation_with_data(self, sample_data):
        """Test features results creation with actual features."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        feature_calculator = FeatureCalculator(data_manager)
        
        # Mock some features
        feature_calculator.phase_features = {
            'Phase1': {'Duration': 1.5, 'Mean_AP': 0.1, 'Mean_ML': 0.2},
            'Phase2': {'Duration': 2.0, 'Mean_AP': 0.3, 'Mean_ML': 0.4}
        }
        
        result = ui.create_features_results(feature_calculator)
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "Phase1" in result_str
        assert "Phase2" in result_str
        assert "Duration" in result_str
    
    def test_participant_table_creation_empty(self):
        """Test participant table creation with no data."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        result = ui.create_participant_table({})
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "Aucune information" in result_str
    
    def test_participant_table_creation_with_data(self):
        """Test participant table creation with data."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        participant_data = {
            'participant_id': 'P001',
            'foot_width': 9.5,
            'foot_length': 25.0,
            'eye_condition': 'Ouverts',
            'surface_condition': 'Firm'
        }
        
        result = ui.create_participant_table(participant_data)
        
        assert isinstance(result, html.Table)
        result_str = str(result)
        assert "P001" in result_str
        assert "9.5" in result_str
        assert "25.0" in result_str
        assert "Ouverts" in result_str
        assert "Firm" in result_str
    
    def test_saved_conditions_list_empty(self):
        """Test saved conditions list with no conditions."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        result = ui.create_saved_conditions_list([])
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "Aucune condition" in result_str
    
    def test_saved_conditions_list_with_data(self):
        """Test saved conditions list with actual conditions."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        saved_analyses = [
            {
                'participant_data': {
                    'participant_id': 'P001',
                    'eye_condition': 'Ouverts',
                    'surface_condition': 'Firm',
                    'normalize': True,
                    'foot_width': 9.5,
                    'foot_length': 25.0
                },
                'timestamp': '2024-01-01 12:00:00',
                'condition_id': 'P001_Ouverts_Firm'
            }
        ]
        
        result = ui.create_saved_conditions_list(saved_analyses)
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "P001" in result_str
        assert "Ouverts" in result_str
        assert "Firm" in result_str
        assert "Condition 1" in result_str
    
    def test_multi_condition_management_creation(self):
        """Test multi-condition management section creation."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        saved_analyses = [
            {
                'participant_data': {
                    'participant_id': 'P001',
                    'eye_condition': 'Ouverts',
                    'surface_condition': 'Firm'
                },
                'timestamp': '2024-01-01 12:00:00'
            }
        ]
        
        result = ui.create_multi_condition_management(saved_analyses)
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "Conditions Sauvegardées" in result_str
        assert "Nouveau Fichier" in result_str
        assert "Exporter Excel" in result_str
    
    def test_multi_condition_section_creation(self):
        """Test complete multi-condition section creation."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        participant_data = {
            'participant_id': 'P001',
            'foot_width': 9.5,
            'foot_length': 25.0
        }
        
        saved_analyses = [
            {
                'participant_data': participant_data,
                'timestamp': '2024-01-01 12:00:00'
            }
        ]
        
        result = ui.create_multi_condition_section(participant_data, saved_analyses)
        
        assert isinstance(result, html.Div)
        result_str = str(result)
        assert "Analyse Multi-Conditions" in result_str
        assert "Informations du Participant" in result_str
        assert "Conditions Sauvegardées" in result_str
        assert "upload-new-condition" in result_str
    
    def test_multi_condition_section_empty(self):
        """Test multi-condition section with no data."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        result = ui.create_multi_condition_section()
        
        assert isinstance(result, html.Div)
        # Should return empty div when no data
        assert len(result.children) == 0
    
    def test_layout_contains_required_ids(self):
        """Test that layout contains all required component IDs."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        layout = ui.create_layout()
        layout_str = str(layout)
        
        # Check for required component IDs
        required_ids = [
            'upload-data',
            'upload-status',
            'main-graph',
            'line-panel',
            'participant-id',
            'foot-width',
            'foot-length',
            'eye-condition',
            'surface-condition',
            'normalization-option',
            'calculate-features-btn',
            'features-results',
            'data-loaded',
            'scroll-trigger',
            'dummy-output',
            'download-excel'
        ]
        
        for component_id in required_ids:
            assert component_id in layout_str
    
    def test_layout_contains_stores(self):
        """Test that layout contains all required dcc.Store components."""
        config = DashboardConfig()
        ui = DashboardUI(config)
        
        layout = ui.create_layout()
        
        # Count Store components
        def count_stores(component):
            if isinstance(component, dcc.Store):
                return 1
            elif hasattr(component, 'children'):
                if isinstance(component.children, list):
                    return sum(count_stores(child) for child in component.children)
                elif component.children is not None:
                    return count_stores(component.children)
            return 0
        
        store_count = count_stores(layout)
        assert store_count >= 5  # At least 5 Store components expected
