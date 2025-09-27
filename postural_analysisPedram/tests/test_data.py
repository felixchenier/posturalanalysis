"""Tests for data management components."""

import pytest
import pandas as pd
import numpy as np
import base64
import io

from src.data.manager import DataManager
from src.data.models import ParticipantInfo
from src.core.config import DashboardConfig


class TestParticipantInfo:
    """Test the ParticipantInfo dataclass."""
    
    def test_participant_info_creation(self):
        """Test creating participant info with all fields."""
        info = ParticipantInfo(
            participant_id="P001",
            foot_width=9.5,
            foot_length=25.0,
            eye_condition="Ouverts",
            surface_condition="Firm",
            normalize=True
        )
        
        assert info.participant_id == "P001"
        assert info.foot_width == 9.5
        assert info.foot_length == 25.0
        assert info.eye_condition == "Ouverts"
        assert info.surface_condition == "Firm"
        assert info.normalize is True
    
    def test_participant_info_defaults(self):
        """Test participant info with default values."""
        info = ParticipantInfo(
            participant_id="P002"
        )
        
        assert info.participant_id == "P002"
        assert info.foot_width is None
        assert info.foot_length is None
        assert info.eye_condition is None
        assert info.surface_condition is None
        assert info.normalize is False


class TestDataManager:
    """Test the DataManager class."""
    
    def test_data_manager_initialization(self):
        """Test DataManager initialization."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        assert manager.config == config
        assert manager.data is None
        assert manager.ap_column is None
        assert manager.ml_column is None
        assert manager.time_column is None
    
    def test_column_detection_standard_names(self):
        """Test automatic column detection with standard names."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        # Test data with standard column names
        data = pd.DataFrame({
            'Time': [0, 1, 2, 3, 4],
            'COP AP': [0.1, 0.2, 0.3, 0.4, 0.5],
            'COP ML': [0.15, 0.25, 0.35, 0.45, 0.55]
        })
        
        manager.data = data
        manager._detect_columns()
        
        assert manager.time_column == 'Time'
        assert manager.ap_column == 'COP AP'
        assert manager.ml_column == 'COP ML'
    
    def test_column_detection_alternative_names(self):
        """Test column detection with alternative names."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        # Test data with alternative column names
        data = pd.DataFrame({
            'Temps': [0, 1, 2, 3, 4],
            'AP': [0.1, 0.2, 0.3, 0.4, 0.5],
            'ML': [0.15, 0.25, 0.35, 0.45, 0.55]
        })
        
        manager.data = data
        manager._detect_columns()
        
        assert manager.time_column == 'Temps'
        assert manager.ap_column == 'AP'
        assert manager.ml_column == 'ML'
    
    def test_time_range_calculation(self):
        """Test time range calculation."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        data = pd.DataFrame({
            'Time': [0.5, 1.5, 2.5, 3.5, 4.5],
            'COP AP': [0.1, 0.2, 0.3, 0.4, 0.5],
            'COP ML': [0.15, 0.25, 0.35, 0.45, 0.55]
        })
        
        manager.data = data
        manager._detect_columns()
        
        time_min, time_max = manager.time_range
        assert time_min == 0.5
        assert time_max == 4.5
    
    def test_y_range_calculation(self):
        """Test Y range calculation for plotting."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        data = pd.DataFrame({
            'Time': [0, 1, 2, 3, 4],
            'COP AP': [-1.0, -0.5, 0.0, 0.5, 1.0],
            'COP ML': [-0.8, -0.4, 0.0, 0.4, 0.8]
        })
        
        manager.data = data
        manager._detect_columns()
        
        y_min, y_max = manager.get_y_range()
        assert y_min <= -1.0
        assert y_max >= 1.0
    
    def test_index_for_time_conversion(self):
        """Test converting time values to data indices."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        data = pd.DataFrame({
            'Time': [0.0, 0.5, 1.0, 1.5, 2.0],
            'COP AP': [0.1, 0.2, 0.3, 0.4, 0.5],
            'COP ML': [0.15, 0.25, 0.35, 0.45, 0.55]
        })
        
        manager.data = data
        manager._detect_columns()
        
        # Test exact time match
        assert manager.get_index_for_time(1.0) == 2
        
        # Test interpolated time
        idx = manager.get_index_for_time(0.75)
        assert 1 <= idx <= 2
    
    def test_data_trace_generation(self):
        """Test generating plotly traces from data."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        data = pd.DataFrame({
            'Time': [0, 1, 2, 3, 4],
            'COP AP': [0.1, 0.2, 0.3, 0.4, 0.5],
            'COP ML': [0.15, 0.25, 0.35, 0.45, 0.55]
        })
        
        manager.data = data
        manager._detect_columns()
        
        # Test AP trace generation
        ap_trace = manager.get_data_trace(manager.ap_column)
        assert ap_trace is not None
        assert ap_trace.name == 'COP AP'
        assert len(ap_trace.x) == 5
        assert len(ap_trace.y) == 5
        
        # Test ML trace generation
        ml_trace = manager.get_data_trace(manager.ml_column)
        assert ml_trace is not None
        assert ml_trace.name == 'COP ML'
    
    def test_load_excel_from_contents_success(self, sample_data):
        """Test successful Excel loading from base64 contents."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        # Create Excel file in memory
        buffer = io.BytesIO()
        sample_data.to_excel(buffer, index=False)
        buffer.seek(0)
        
        # Encode as base64 (simulating file upload)
        contents = base64.b64encode(buffer.getvalue()).decode()
        contents = f"data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{contents}"
        
        # Test loading
        success = manager.load_excel_from_contents(contents)
        assert success is True
        assert manager.data is not None
        assert len(manager.data) == len(sample_data)
        assert manager.ap_column is not None
        assert manager.ml_column is not None
        assert manager.time_column is not None
    
    def test_load_excel_from_contents_failure(self):
        """Test Excel loading failure with invalid contents."""
        config = DashboardConfig()
        manager = DataManager(config)
        
        # Test with invalid base64 content
        invalid_contents = "data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,invalid_data"
        
        success = manager.load_excel_from_contents(invalid_contents)
        assert success is False
        assert manager.data is None
