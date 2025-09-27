"""Data models for postural analysis."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ParticipantInfo:
    """
    Data class for storing participant information.
    
    This dataclass contains all the participant-specific information
    that will be included in analysis and exports.
    
    Attributes:
        participant_id (str): Unique identifier for the participant
        foot_width (Optional[float]): Width of the participant's foot in cm
        foot_length (Optional[float]): Length of the participant's foot in cm
        movement_direction (Optional[str]): Movement direction during test (Forward/Backward/Left/Right/Other)
        eye_condition (Optional[str]): Eye condition during test (Ouverts/Fermés/Other)
        surface_condition (Optional[str]): Surface condition during test (Foam/Firm/Other)
        test_repetition (Optional[str]): Test repetition number (t1/t2/t3/t4/t5/Other)
        description (Optional[str]): Additional notes or comments about the test
        normalize (bool): Whether features were normalized by foot dimensions
    """
    participant_id: str = ""
    foot_width: Optional[float] = None
    foot_length: Optional[float] = None
    movement_direction: Optional[str] = None
    eye_condition: Optional[str] = None
    surface_condition: Optional[str] = None
    test_repetition: Optional[str] = None
    description: Optional[str] = None
    normalize: bool = False

