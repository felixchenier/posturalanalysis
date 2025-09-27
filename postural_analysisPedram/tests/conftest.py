"""Pytest configuration and fixtures for postural analysis tests."""

import pytest
import pandas as pd
import numpy as np
import tempfile
import os
from pathlib import Path
import sys

# Add src to path for imports
project_root = Path(__file__).parent.parent
src_path = project_root / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

@pytest.fixture
def sample_data():
    """Create sample postural data for testing."""
    time_points = np.linspace(0, 10, 2000)  # 10 seconds at 200Hz
    
    # Generate realistic postural data with some movement
    ap_data = np.sin(time_points * 0.5) * 2 + np.random.normal(0, 0.5, len(time_points))
    ml_data = np.cos(time_points * 0.3) * 1.5 + np.random.normal(0, 0.3, len(time_points))
    
    return pd.DataFrame({
        'Time': time_points,
        'COP AP': ap_data,
        'COP ML': ml_data
    })

@pytest.fixture
def sample_excel_file(sample_data, tmp_path):
    """Create a temporary Excel file with sample data."""
    excel_path = tmp_path / "sample_postural_data.xlsx"
    sample_data.to_excel(excel_path, index=False)
    return str(excel_path)

@pytest.fixture
def sample_participant_info():
    """Create sample participant information."""
    from src.data.models import ParticipantInfo
    return ParticipantInfo(
        participant_id="TEST001",
        foot_width=9.5,
        foot_length=25.0,
        eye_condition="Ouverts",
        surface_condition="Firm",
        normalize=True
    )

@pytest.fixture
def dashboard_config():
    """Create a test dashboard configuration."""
    from src.core.config import DashboardConfig
    return DashboardConfig(
        sampling_rate=200,
        debug=True,
        port=8053  # Different port for testing
    )

@pytest.fixture
def sample_phase_boundaries():
    """Create sample phase boundaries for testing."""
    return {
        'Start': 0.0,
        'BS_Start': 1.0,
        'BS_Peak': 2.0,
        'Phase1_start': 3.0,
        'Phase1_End': 4.0,
        'Phase2_End': 6.0,
        'fin_BS_Peak': 7.0,
        'start_quiet_fin': 8.0,
        'End': 10.0
    }
