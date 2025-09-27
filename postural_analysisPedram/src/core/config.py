"""Configuration classes for the dashboard."""

from dataclasses import dataclass
from typing import List, Dict, Optional
from ..utils.constants import (
    DEFAULT_SAMPLING_RATE, DEFAULT_KEY_POINTS, DEFAULT_COLORS,
    DEFAULT_HOST, DEFAULT_PORT, DEFAULT_DEBUG
)


@dataclass
class DashboardConfig:
    """
    Configuration class for dashboard settings.
    
    This dataclass contains all the configuration parameters needed to run
    the postural analysis dashboard. It includes data processing settings,
    UI customization options, and server configuration.
    
    Attributes:
        sampling_rate (int): Data sampling rate in Hz for time series generation.
                           Default is 200 Hz, commonly used in postural analysis.
        key_points (List[str]): List of phase marker names that define analysis phases.
                              If None, will use default phase markers.
        slider_colors (Dict[str, str]): Color mapping for each phase marker in hex format.
                                      If None, will use default color scheme.
        host (str): Server host address for the dashboard. Default is localhost.
        port (int): Server port number for the dashboard. Default is 8052.
        debug (bool): Enable debug mode for development. Shows detailed error messages.
    
    Example:
        >>> config = DashboardConfig(
        ...     sampling_rate=100,
        ...     debug=True,
        ...     port=8080
        ... )
        >>> print(f"Sampling rate: {config.sampling_rate} Hz")
        Sampling rate: 100 Hz
    """
    sampling_rate: int = DEFAULT_SAMPLING_RATE
    key_points: Optional[List[str]] = None
    slider_colors: Optional[Dict[str, str]] = None
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    # debug: bool = DEFAULT_DEBUG
    debug: bool = False

    
    def __post_init__(self):
        """Initialize default values for None fields."""
        # Only set defaults if values are still None (not loaded from config)
        if self.key_points is None:
            print("⚠️  Using default key_points (not loaded from config)")
            self.key_points = DEFAULT_KEY_POINTS.copy()
        
        if self.slider_colors is None:
            print("⚠️  Using default slider_colors (not loaded from config)")
            self.slider_colors = DEFAULT_COLORS.copy()

