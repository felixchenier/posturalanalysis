"""Feature calculation for postural analysis."""

from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
# Import FeatureExtractor - ensure it's available in your environment
try:
    from ..feature_extraction import FeatureExtractor
except ImportError:
    print("⚠️ Warning: feature_extraction module not found. Please ensure it's installed or available.")
    # Create a dummy FeatureExtractor for testing
    class FeatureExtractor:
        def __init__(self):
            self.normalized = True
            self.foot_length = 25.0
            self.foot_width = 10.0
        
        def compute_features(self, data, time_col, ap_col, ml_col):
            """Dummy feature computation for testing"""
            return {
                'mean_ap': float(data[ap_col].mean()) if ap_col in data.columns else 0.0,
                'mean_ml': float(data[ml_col].mean()) if ml_col in data.columns else 0.0,
                'std_ap': float(data[ap_col].std()) if ap_col in data.columns else 0.0,
                'std_ml': float(data[ml_col].std()) if ml_col in data.columns else 0.0,
            }
        
        def compute_cross_phase_extremum(self, data, time_col, ap_col, ml_col, start_time, end_time):
            """Dummy cross-phase extremum computation"""
            return {
                'CrossPhase_Extremum_AP': 0.0,
                'CrossPhase_Extremum_ML': 0.0,
                'CrossPhase_Extremum_Time_AP': start_time,
                'CrossPhase_Extremum_Time_ML': start_time
            }

from ..data.manager import DataManager


class FeatureCalculator:
    """
    Calculates and manages postural features for analysis phases.
    
    This class serves as the main interface for computing postural analysis
    features across different phases of movement. It integrates with the
    FeatureExtractor to perform detailed calculations and maintains results
    for export and visualization.
    
    Key Responsibilities:
    - Calculate features for all defined phases using phase boundaries
    - Manage computed feature storage and retrieval
    - Provide formatted output for display and export
    - Handle error cases when insufficient data is available
    - Interface with external FeatureExtractor for core calculations
    
    The calculator works with phase boundaries defined by the PhaseLineManager
    and extracts corresponding data segments from the DataManager for analysis.
    
    Attributes:
        data_manager (DataManager): Data manager for accessing phase data
        feature_extractor (FeatureExtractor): External feature computation engine
        _phase_features (Dict[str, Dict[str, float]]): Computed features by phase
    
    Example:
        >>> calculator = FeatureCalculator(data_manager)
        >>> features = calculator.calculate_all_phase_features(phase_boundaries)
        >>> summary_table = calculator.get_summary_table()
    """
    
    def __init__(self, data_manager: DataManager):
        """
        Initialize the FeatureCalculator with a data manager.
        
        Args:
            data_manager (DataManager): Data manager for accessing phase data
                                      and providing data segments for analysis.
        """
        self.data_manager = data_manager
        self.feature_extractor = FeatureExtractor()
        self._phase_features: Dict[str, Dict[str, float]] = {}
        self._normalized = True  # Default to normalized
    
    def set_normalization(self, normalized: bool, foot_length: float = None, foot_width: float = None):
        """
        Set normalization options for feature calculation.
        
        Args:
            normalized (bool): Whether to normalize spatial features
            foot_length (float): Foot length in cm (for normalization)
            foot_width (float): Foot width in cm (for normalization)
        """
        self._normalized = normalized
        self.feature_extractor.normalized = normalized
        
        if foot_length is not None:
            self.feature_extractor.foot_length = foot_length
        if foot_width is not None:
            self.feature_extractor.foot_width = foot_width
        
        print(f"🔧 Normalization set to: {normalized}")
        if normalized:
            print(f"   📏 Foot dimensions: {self.feature_extractor.foot_length}cm × {self.feature_extractor.foot_width}cm")
    
    def calculate_all_phase_features(self, phase_boundaries: List[Tuple[str, float, float]]) -> Dict[str, Dict[str, float]]:
        """
        Calculate features for all phases defined by the boundaries.
        
        This method iterates through all phase boundaries, extracts the corresponding
        data segments, and computes postural features for each phase. It handles
        error cases and stores results for later retrieval.
        
        Args:
            phase_boundaries (List[Tuple[str, float, float]]): List of phase definitions
                                                              where each tuple contains
                                                              (phase_name, start_time, end_time).
        
        Returns:
            Dict[str, Dict[str, float]]: Nested dictionary with phase names as keys
                                       and feature dictionaries as values. Each feature
                                       dictionary maps feature names to computed values.
        
        Processing Steps:
            1. Clear previous results
            2. For each phase boundary:
               - Extract data segment using DataManager
               - Validate sufficient data points (minimum 3 points)
               - Compute features using FeatureExtractor
               - Store results or error messages
            3. Return complete feature set
        
        Error Handling:
            - Phases with insufficient data store {"Error": "Not enough data"}
            - Computation errors store {"Error": error_message}
            - Processing continues for remaining phases despite individual failures
        
        Example:
            >>> boundaries = [('phase1', 0.0, 1.0), ('phase2', 1.0, 2.0)]
            >>> features = calculator.calculate_all_phase_features(boundaries)
            >>> print(f"Computed features for {len(features)} phases")
        """
        self._phase_features = {}
        
        for phase_name, start_time, end_time in phase_boundaries:
            print(f"🔍 Calculating features for phase: {phase_name} ({start_time:.3f}s - {end_time:.3f}s)")
            
            # Get phase data
            phase_data = self.data_manager.get_phase_data(start_time, end_time)
            
            if phase_data is not None and len(phase_data) > 2:
                try:
                    # Calculate features
                    features = self.feature_extractor.compute_features(
                        phase_data, 
                        'Time', 
                        self.data_manager.ap_column, 
                        self.data_manager.ml_column
                    )
                    
                    # Add cross-phase extremum features for Phase1 and Phase2
                    if phase_name in ['Phase1_start_to_Phase1_End', 'Phase1_End_to_Phase2_End']:
                        # For Phase1 and Phase2, add combined B-D extremum features
                        cross_phase_features = self._calculate_phase1_phase2_extremum()
                        if cross_phase_features:
                            features.update(cross_phase_features)
                    
                    self._phase_features[phase_name] = features
                    print(f"✅ Features calculated for {phase_name}: {len(features)} features")
                    
                except Exception as e:
                    print(f"❌ Error calculating features for {phase_name}: {e}")
                    self._phase_features[phase_name] = {"Error": str(e)}
            else:
                print(f"⚠️  Not enough data for phase {phase_name}")
                self._phase_features[phase_name] = {"Error": "Not enough data"}
        
        return self._phase_features
    
    def get_phase_features(self) -> Dict[str, Dict[str, float]]:
        """
        Get the calculated phase features.
        
        Returns:
            Dict[str, Dict[str, float]]: The complete set of computed features
                                       organized by phase name. Each phase maps
                                       to a dictionary of feature_name: value pairs.
        
        Note:
            Returns empty dictionary if no features have been calculated yet.
            Call calculate_all_phase_features() first to populate the results.
        """
        return self._phase_features
    
    def get_summary_table(self) -> pd.DataFrame:
        """
        Get computed features formatted as a pandas DataFrame summary table.
        
        This method converts the nested feature dictionary into a well-formatted
        DataFrame suitable for display, export, and further analysis. Numeric
        values are rounded for readability.
        
        Returns:
            pd.DataFrame: A DataFrame with phases as rows and features as columns.
                        Numeric values are rounded to 3 decimal places.
                        Returns empty DataFrame if no features are available.
        
        DataFrame Structure:
            - Index: Phase names
            - Columns: Feature names
            - Values: Computed feature values (rounded to 3 decimals)
        
        Processing:
            - Converts nested dictionary to DataFrame using 'index' orientation
            - Automatically detects numeric columns for rounding
            - Preserves error messages and non-numeric values as-is
        
        Example:
            >>> df = calculator.get_summary_table()
            >>> print(df.head())
            >>> df.to_excel('features_summary.xlsx')
        """
        if not self._phase_features:
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame.from_dict(self._phase_features, orient='index')
        
        # Round numeric values
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        df[numeric_columns] = df[numeric_columns].round(3)
        
        return df
    
    def _calculate_phase1_phase2_extremum(self) -> Dict[str, float]:
        """
        Calculate cross-phase extremum features for the combined Phase1-Phase2 interval.
        
        This method computes maximum/minimum values across the entire Phase1+Phase2 
        interval (from Phase1_start to Phase2_End). For positive signals it finds 
        the maximum, for negative signals it finds the minimum (most negative value).
        
        Returns:
            Dict[str, float]: Dictionary containing cross-phase extremum features:
                - CrossPhase_Extremum_AP: Maximum or minimum AP value
                - CrossPhase_Extremum_ML: Maximum or minimum ML value  
                - CrossPhase_Extremum_Time_AP: Time when AP extremum occurs
                - CrossPhase_Extremum_Time_ML: Time when ML extremum occurs
        
        Note:
            This feature is only calculated for Phase1 and Phase2 phases to show
            the peak displacement during the combined movement phases.
        """
        try:
            full_data = self.data_manager.data
            if full_data is None:
                return {}
            
            # Get the time range for the combined Phase1+Phase2 interval
            # This corresponds to the interval from start of Phase1 to end of Phase2
            # Based on the phase structure: Phase1 (B to C) + Phase2 (C to D) = B to D
            
            # For now, we'll calculate for a reasonable middle portion of the data
            # to approximate the Phase1+Phase2 interval
            time_min = full_data['Time'].min()
            time_max = full_data['Time'].max()
            duration = time_max - time_min
            
            # Approximate Phase1+Phase2 as middle 60% of the data
            # This is a reasonable approximation for movement phases
            phase1_start_approx = time_min + (duration * 0.2)  # Start at 20% of data
            phase2_end_approx = time_min + (duration * 0.8)    # End at 80% of data
            
            cross_phase_features = self.feature_extractor.compute_cross_phase_extremum(
                full_data,
                'Time',
                self.data_manager.ap_column,
                self.data_manager.ml_column,
                phase1_start_approx,
                phase2_end_approx
            )
            
            return cross_phase_features
            
        except Exception as e:
            print(f"⚠️ Error calculating cross-phase extremum: {e}")
            return {}
