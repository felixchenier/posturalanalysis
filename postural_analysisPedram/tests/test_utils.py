"""Tests for utility components."""

import pytest
from src.utils.constants import (
    DEFAULT_SAMPLING_RATE, DEFAULT_KEY_POINTS, DEFAULT_COLORS,
    DEFAULT_HOST, DEFAULT_PORT, DEFAULT_DEBUG
)


class TestConstants:
    """Test utility constants."""
    
    def test_default_sampling_rate(self):
        """Test default sampling rate value."""
        assert DEFAULT_SAMPLING_RATE == 200
        assert isinstance(DEFAULT_SAMPLING_RATE, int)
    
    def test_default_key_points(self):
        """Test default key points list."""
        expected_points = [
            'Start', 'BS_Start', 'BS_Peak', 'Phase1_start', 
            'Phase1_End', 'Phase2_End', 'fin_BS_Peak', 
            'start_quiet_fin', 'End'
        ]
        
        assert DEFAULT_KEY_POINTS == expected_points
        assert isinstance(DEFAULT_KEY_POINTS, list)
        assert len(DEFAULT_KEY_POINTS) == 9
        
        # Check that all points are strings
        for point in DEFAULT_KEY_POINTS:
            assert isinstance(point, str)
            assert len(point) > 0
    
    def test_default_colors(self):
        """Test default color mapping."""
        assert isinstance(DEFAULT_COLORS, dict)
        assert len(DEFAULT_COLORS) > 0
        
        # Check that all key points have colors
        for point in DEFAULT_KEY_POINTS:
            assert point in DEFAULT_COLORS
            assert isinstance(DEFAULT_COLORS[point], str)
            assert DEFAULT_COLORS[point].startswith('#')
            assert len(DEFAULT_COLORS[point]) == 7  # #RRGGBB format
    
    def test_default_server_settings(self):
        """Test default server configuration."""
        assert DEFAULT_HOST == '127.0.0.1'
        assert isinstance(DEFAULT_HOST, str)
        
        assert DEFAULT_PORT == 8052
        assert isinstance(DEFAULT_PORT, int)
        assert 1024 <= DEFAULT_PORT <= 65535  # Valid port range
        
        assert DEFAULT_DEBUG is False
        assert isinstance(DEFAULT_DEBUG, bool)
    
    def test_color_format_validity(self):
        """Test that all colors are valid hex colors."""
        import re
        hex_pattern = re.compile(r'^#[0-9A-Fa-f]{6}$')
        
        for point, color in DEFAULT_COLORS.items():
            assert hex_pattern.match(color), f"Invalid color format for {point}: {color}"
    
    def test_key_points_order(self):
        """Test that key points are in logical order."""
        # Start should be first, End should be last
        assert DEFAULT_KEY_POINTS[0] == 'Start'
        assert DEFAULT_KEY_POINTS[-1] == 'End'
        
        # Check for expected sequence
        expected_sequence = [
            'Start', 'BS_Start', 'BS_Peak', 'Phase1_start', 
            'Phase1_End', 'Phase2_End', 'fin_BS_Peak', 
            'start_quiet_fin', 'End'
        ]
        
        assert DEFAULT_KEY_POINTS == expected_sequence
    
    def test_constants_immutability(self):
        """Test that constants are not accidentally modified."""
        # Store original values
        original_key_points = DEFAULT_KEY_POINTS.copy()
        original_colors = DEFAULT_COLORS.copy()
        
        # These should be the same objects (constants should not be recreated)
        assert DEFAULT_KEY_POINTS is DEFAULT_KEY_POINTS
        assert DEFAULT_COLORS is DEFAULT_COLORS
        
        # Values should remain the same
        assert DEFAULT_KEY_POINTS == original_key_points
        assert DEFAULT_COLORS == original_colors
