"""
Postural Analysis Dashboard Package

A comprehensive dashboard for postural analysis with multi-condition support,
feature calculation, and advanced Excel export capabilities.
"""

__version__ = "1.0.0"
__author__ = "Postural Analysis Team"

# Main exports
from .app.dashboard import ObjectOrientedDashboard
from .data.models import ParticipantInfo
from .core.config import DashboardConfig

__all__ = [
    "ObjectOrientedDashboard",
    "ParticipantInfo", 
    "DashboardConfig"
]
