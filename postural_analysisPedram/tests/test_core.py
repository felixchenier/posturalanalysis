"""Tests for core configuration components."""

import pytest
import yaml
import tempfile
from pathlib import Path

from src.core.config import DashboardConfig


class TestDashboardConfig:
    """Test the DashboardConfig class."""
    
    def test_default_config_creation(self):
        """Test creating config with default values."""
        config = DashboardConfig()
        
        assert config.sampling_rate == 200
        assert config.host == '127.0.0.1'
        assert config.port == 8052
        assert config.debug is False
        assert config.key_points is not None
        assert config.slider_colors is not None
    
    def test_custom_config_creation(self):
        """Test creating config with custom values."""
        config = DashboardConfig(
            sampling_rate=100,
            host='0.0.0.0',
            port=8080,
            debug=True
        )
        
        assert config.sampling_rate == 100
        assert config.host == '0.0.0.0'
        assert config.port == 8080
        assert config.debug is True
    
    def test_key_points_initialization(self):
        """Test that key points are properly initialized."""
        config = DashboardConfig()
        
        expected_points = [
            'Start', 'BS_Start', 'BS_Peak', 'Phase1_start', 
            'Phase1_End', 'Phase2_End', 'fin_BS_Peak', 
            'start_quiet_fin', 'End'
        ]
        
        assert config.key_points == expected_points
    
    def test_slider_colors_initialization(self):
        """Test that slider colors are properly initialized."""
        config = DashboardConfig()
        
        assert isinstance(config.slider_colors, dict)
        assert len(config.slider_colors) > 0
        
        # Check that all key points have colors
        for point in config.key_points:
            assert point in config.slider_colors
            assert config.slider_colors[point].startswith('#')
    
    def test_config_with_none_values(self):
        """Test config creation with None values that should use defaults."""
        config = DashboardConfig(
            key_points=None,
            slider_colors=None
        )
        
        assert config.key_points is not None
        assert config.slider_colors is not None
        assert len(config.key_points) > 0
        assert len(config.slider_colors) > 0
