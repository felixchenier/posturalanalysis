"""Multi-condition analysis management."""

import datetime
from typing import Dict, List, Optional, Any

from ..data.models import ParticipantInfo


class MultiConditionAnalyzer:
    """
    Manages multiple analysis conditions for a single participant.
    
    This class accumulates analysis results from multiple Excel files,
    each representing different experimental conditions. Each condition
    is stored separately and can be exported together.
    
    Features:
        - Accumulate multiple analysis sessions
        - Store results with condition identifiers
        - Export all conditions in one Excel file
        - Support up to 8 different conditions per participant
    
    Attributes:
        accumulated_data (Dict): Stores all analysis results by condition
        participant_base_info (ParticipantInfo): Base participant information
    """
    
    def __init__(self):
        self.accumulated_data: Dict[str, Dict] = {}
        self.participant_base_info: Optional[ParticipantInfo] = None
    
    def condition_exists(self, condition_identifier: str) -> bool:
        """
        Check if a condition already exists.
        
        Args:
            condition_identifier (str): Unique identifier for the condition
            
        Returns:
            bool: True if condition already exists, False otherwise
        """
        return condition_identifier in self.accumulated_data
    
    def add_analysis_result(self, condition_identifier: str, participant_info: ParticipantInfo, 
                          features: Dict[str, Dict[str, float]], filename: str = "") -> bool:
        """
        Add analysis result for a specific condition.
        
        Args:
            condition_identifier (str): Unique identifier for this condition
            participant_info (ParticipantInfo): Participant information for this condition
            features (Dict): Calculated features by phase
            filename (str): Original Excel filename
            
        Returns:
            bool: True if successfully added, False if condition already exists
        """
        # Check for duplicate condition
        if self.condition_exists(condition_identifier):
            print(f"⚠️ Condition already exists: {condition_identifier}")
            return False
        
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.accumulated_data[condition_identifier] = {
            'participant_info': participant_info,
            'features': features,
            'timestamp': timestamp,
            'filename': filename
        }
        
        # Store base participant info (ID, foot dimensions) from first condition
        if self.participant_base_info is None:
            self.participant_base_info = ParticipantInfo(
                participant_id=participant_info.participant_id,
                foot_width=participant_info.foot_width,
                foot_length=participant_info.foot_length,
                movement_direction=None,  # This varies by condition
                eye_condition=None,       # This varies by condition
                surface_condition=None    # This varies by condition
            )
        
        print(f"✅ Analysis result added: {condition_identifier} at {timestamp}")
        return True
    
    def get_condition_count(self) -> int:
        """Get the number of accumulated conditions."""
        return len(self.accumulated_data)
    
    def get_conditions_summary(self) -> List[Dict[str, str]]:
        """
        Get summary of all accumulated conditions.
        
        Returns:
            List[Dict]: Summary information for each condition
        """
        summaries = []
        for condition_id, data in self.accumulated_data.items():
            participant_info = data['participant_info']
            features = data['features']
            
            summary = {
                'condition_id': condition_id,
                'movement_direction': participant_info.movement_direction or "Non spécifié",
                'eye_condition': participant_info.eye_condition or "Non spécifié",
                'surface_condition': participant_info.surface_condition or "Non spécifié",
                'timestamp': data['timestamp'],
                'filename': data['filename'],
                'features_count': sum(len(phase_features) for phase_features in features.values()),
                'phases_count': len(features)
            }
            summaries.append(summary)
        
        return summaries
    
    def clear_all_data(self):
        """
        Clear all accumulated analysis data and reset the analyzer state.
        
        This method removes all stored analysis results and participant information,
        effectively resetting the MultiConditionAnalyzer to its initial state.
        This is useful when starting a new analysis session or when data needs
        to be completely refreshed.
        
        Side Effects:
            - Clears the accumulated_data dictionary completely
            - Resets participant_base_info to None
            - Prints a confirmation message to console
            - All previously stored conditions and results are permanently lost
        
        Usage:
            Typically called when:
            - Starting a new participant analysis session
            - Resetting the application state
            - Clearing invalid or corrupted data
            - User requests to start fresh
        
        Note:
            This operation is irreversible. Ensure that any important data
            has been exported before calling this method.
        
        Example:
            >>> analyzer = MultiConditionAnalyzer()
            >>> analyzer.add_analysis_result(...)  # Add some data
            >>> analyzer.clear_all_data()  # Reset everything
            🗑️ All accumulated analysis data cleared
        """
        self.accumulated_data.clear()
        self.participant_base_info = None
        print("🗑️ All accumulated analysis data cleared")
    
    def get_all_data_for_export(self) -> Dict[str, Any]:
        """Get all accumulated data formatted for export."""
        return {
            'participant_base_info': self.participant_base_info,
            'conditions_data': self.accumulated_data,
            'conditions_count': len(self.accumulated_data)
        }
    
    def create_condition_identifier(self, participant_info: ParticipantInfo) -> str:
        """
        Create a condition identifier from participant information.
        
        Args:
            participant_info (ParticipantInfo): Participant information
            
        Returns:
            str: Condition identifier (e.g., "P001_Forward_Ouverts_Foam_Normalized")
        """
        participant_id = participant_info.participant_id or "Unknown"
        movement_direction = participant_info.movement_direction or "Unknown"
        eye_condition = participant_info.eye_condition or "Unknown"
        surface_condition = participant_info.surface_condition or "Unknown"
        normalize_suffix = "Normalized" if participant_info.normalize else "Raw"
        return f"{participant_id}_{movement_direction}_{eye_condition}_{surface_condition}_{normalize_suffix}"

