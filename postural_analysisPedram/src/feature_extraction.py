"""Feature extraction for postural CoP signals.

This module defines `FeatureExtractor`, which computes a set of descriptive
metrics from segments of Center of Pressure (CoP) data. It includes optional
pre-filtering, robust guards for numerical stability, and a variety of
time-, amplitude-, velocity-, and area-related features.
"""

import pandas as pd
import numpy as np
from scipy.signal import butter, filtfilt
import os
import yaml

class FeatureExtractor:
    """Compute postural features from segmented CoP data.

    Parameters
    ----------
    normalized : bool, default False
        Whether to normalize AP/ML spatial features by foot dimensions.
    foot_length : float, default 25.0
        Foot length in centimeters (used when `normalized=True`).
    foot_width : float, default 10.0
        Foot width in centimeters (used when `normalized=True`).
    apply_prefilter : bool, default True
        Whether to apply a low-pass Butterworth filter before computing
        features.
    prefilter_cutoff_hz : float, default 10.0
        Filter cutoff frequency in Hz.
    prefilter_order : int, default 2
        Filter order.
    """

    """
    Compute postural features from segmented CoP data for each phase.

    Attributes:
        normalized (bool): Whether to normalize features using foot size.
        foot_length (float): Length of foot in cm (used for normalization).
        foot_width (float): Width of foot in cm (used for normalization).
    """

    def __init__(
        self,
        normalized: bool = False,
        foot_length: float = 25.0,
        foot_width: float = 10.0,
        apply_prefilter: bool = True,
        prefilter_cutoff_hz: float = 10.0,
        prefilter_order: int = 2,
    ):

        """Initialize the feature extractor with optional filtering and
        normalization.
        """
        self.normalized = normalized
        self.foot_length = foot_length
        self.foot_width = foot_width
        self.apply_prefilter = apply_prefilter
        self.prefilter_cutoff_hz = prefilter_cutoff_hz
        self.prefilter_order = prefilter_order

        # Try to override defaults from settings if available
        try:
            cfg = self._load_settings()
            bw = (cfg or {}).get('butterworth', {})
            self.prefilter_cutoff_hz = float(bw.get('cutoff_frequency', self.prefilter_cutoff_hz))
            self.prefilter_order = int(bw.get('order', self.prefilter_order))
        except Exception:
            pass

    def compute_features(self, df: pd.DataFrame, time_col: str, cop_ap: str, cop_ml: str) -> dict:
        """Compute features for a given CoP segment.

        Parameters
        ----------
        df : DataFrame
            Segment of CoP data (must include `time_col`, `cop_ap`, `cop_ml`).
        time_col : str
            Column name for time (seconds).
        cop_ap : str
            Column name for AP signal (mm).
        cop_ml : str
            Column name for ML signal (mm).

        Returns
        -------
        dict
            Mapping of feature name to value.
        """
        # Defensive copy and NaN handling on required columns
        df = df[[time_col, cop_ap, cop_ml]].copy()
        df = df.dropna(subset=[time_col, cop_ap, cop_ml])
        if len(df) < 2:
            return {"Error": "Not enough samples"}

        # Optional pre-filtering
        if self.apply_prefilter:
            try:
                fs = self._infer_sampling_rate(df[time_col].values)
                if fs is not None and fs > 0 and self.prefilter_cutoff_hz < (0.5 * fs):
                    b, a = butter(self.prefilter_order, self.prefilter_cutoff_hz / (0.5 * fs), btype='low')
                    df[cop_ap] = filtfilt(b, a, df[cop_ap].values, method='pad')
                    df[cop_ml] = filtfilt(b, a, df[cop_ml].values, method='pad')
            except Exception:
                # If filtering fails, proceed without filtering
                pass

        features = {}

        # Duration
        duration = float(df[time_col].iloc[-1] - df[time_col].iloc[0])
        features['Duration'] = duration

        # ===== FEATURES FROM PREVIOUS SOFTWARE (ktk-based) =====
        
        # Basic statistics (Moyenne, Écart Type, Étendue)
        features["Moyenne_AP"] = df[cop_ap].mean()
        features["Moyenne_ML"] = df[cop_ml].mean()
        features["Écart_Type_AP"] = df[cop_ap].std()
        features["Écart_Type_ML"] = df[cop_ml].std()
        features["Étendue_AP"] = df[cop_ap].max() - df[cop_ap].min()
        features["Étendue_ML"] = df[cop_ml].max() - df[cop_ml].min()
        
        # Max values
        features["Max_AP"] = df[cop_ap].max()
        features["Max_ML"] = df[cop_ml].max()
        features["Min_AP"] = df[cop_ap].min()
        features["Min_ML"] = df[cop_ml].min()
        
        # Amplitude (Amplitude)
        features["Amplitude_AP"] = abs(df[cop_ap].max() - df[cop_ap].min())
        features["Amplitude_ML"] = abs(df[cop_ml].max() - df[cop_ml].min())
        
        # ===== FEATURES FROM RESEARCH PAPERS =====
        
        # COPmax - COPmean (Guetiti et al. 2024)
        # Ability to maintain close to stability limits
        features["COPmax_minus_COPmean_AP"] = features["Max_AP"] - features["Moyenne_AP"]
        features["COPmax_minus_COPmean_ML"] = features["Max_ML"] - features["Moyenne_ML"]
        features["COPmin_minus_COPmean_AP"] = features["Min_AP"] - features["Moyenne_AP"]
        features["COPmin_minus_COPmean_ML"] = features["Min_ML"] - features["Moyenne_ML"]
        
        # Maximum COP excursion from baseline (from quiet standing mean)
        # This represents displacement from initial quiet standing position
        baseline_ap = df[cop_ap].iloc[:min(10, len(df))].mean()  # First 10 points as baseline
        baseline_ml = df[cop_ml].iloc[:min(10, len(df))].mean()  # First 10 points as baseline
        
        features["Max_Excursion_from_Baseline_AP"] = max(
            abs(features["Max_AP"] - baseline_ap),
            abs(features["Min_AP"] - baseline_ap)
        )
        features["Max_Excursion_from_Baseline_ML"] = max(
            abs(features["Max_ML"] - baseline_ml),
            abs(features["Min_ML"] - baseline_ml)
        )
        
        # Directional excursions (Blanchet et al. 2014, 2019)
        features["Forward_Excursion_AP"] = max(0, features["Max_AP"] - baseline_ap)
        features["Backward_Excursion_AP"] = max(0, baseline_ap - features["Min_AP"])
        features["Right_Excursion_ML"] = max(0, features["Max_ML"] - baseline_ml)
        features["Left_Excursion_ML"] = max(0, baseline_ml - features["Min_ML"])
        
        # Total excursion per axis (sum of both directions)
        features["Total_AP_Excursion"] = features["Forward_Excursion_AP"] + features["Backward_Excursion_AP"]
        features["Total_ML_Excursion"] = features["Right_Excursion_ML"] + features["Left_Excursion_ML"]
        
        # Slope/Pente (Pente)
        if duration > 0:
            features["Pente_AP"] = (df[cop_ap].iloc[-1] - df[cop_ap].iloc[0]) / duration
            features["Pente_ML"] = (df[cop_ml].iloc[-1] - df[cop_ml].iloc[0]) / duration
        else:
            features["Pente_AP"] = 0.0
            features["Pente_ML"] = 0.0
        
        # Initial and final values (yo, yff)
        # features["yo_AP"] = df[cop_ap].iloc[0]
        # features["yo_ML"] = df[cop_ml].iloc[0]
        # features["yff_AP"] = df[cop_ap].iloc[-1]
        # features["yff_ML"] = df[cop_ml].iloc[-1]
        
        # ===== CROSS-PHASE EXTREMUM FEATURES =====
        # These features are calculated for combined phase intervals
        # For Phase1 and Phase2: find max/min across the entire B-D interval
        
        # Store raw values for potential cross-phase calculations (these will be removed before final output)
        time_vals = df[time_col].values.astype(float)
        ap_vals = df[cop_ap].values.astype(float)
        ml_vals = df[cop_ml].values.astype(float)
        
        # ===== VELOCITY FEATURES (Vitesse) =====
        
        # Method 1: Original method from previous software
        # abs((values[i] - values[i + 2]) / 0.01) - assumes 100 Hz sampling
        dt_fixed = 0.01  # Fixed time interval as in previous software
        
        # Calculate velocity for AP (original method)
        v_ap_original = []
        for i in range(len(ap_vals) - 2):
            vel = abs((ap_vals[i] - ap_vals[i + 2]) / dt_fixed)
            v_ap_original.append(vel)
        
        # Calculate velocity for ML (original method)
        v_ml_original = []
        for i in range(len(ml_vals) - 2):
            vel = abs((ml_vals[i] - ml_vals[i + 2]) / dt_fixed)
            v_ml_original.append(vel)
        
        # Method 2: Improved velocity calculation using actual time intervals
        # This is more accurate for variable sampling rates
        dt_actual = np.diff(time_vals)
        dt_actual = np.where(dt_actual <= 0, np.median(dt_actual[dt_actual > 0]), dt_actual)  # Handle zero/negative dt
        
        v_ap_improved = np.abs(np.diff(ap_vals) / dt_actual)
        v_ml_improved = np.abs(np.diff(ml_vals) / dt_actual)
        
        # Original velocity statistics (for backward compatibility)
        if v_ap_original:
            features["Vitesse_Moyenne_AP"] = np.mean(v_ap_original)
            features["Vitesse_Écart_Type_AP"] = np.std(v_ap_original)
            features["Vitesse_Max_AP"] = np.max(v_ap_original)
        else:
            features["Vitesse_Moyenne_AP"] = 0.0
            features["Vitesse_Écart_Type_AP"] = 0.0
            features["Vitesse_Max_AP"] = 0.0
            
        if v_ml_original:
            features["Vitesse_Moyenne_ML"] = np.mean(v_ml_original)
            features["Vitesse_Écart_Type_ML"] = np.std(v_ml_original)
            features["Vitesse_Max_ML"] = np.max(v_ml_original)
        else:
            features["Vitesse_Moyenne_ML"] = 0.0
            features["Vitesse_Écart_Type_ML"] = 0.0
            features["Vitesse_Max_ML"] = 0.0
        
        # Improved velocity statistics (research paper standard)
        if len(v_ap_improved) > 0:
            features["Vitesse_Améliorée_Moyenne_AP"] = float(np.mean(v_ap_improved))
            features["Vitesse_Améliorée_Écart_Type_AP"] = float(np.std(v_ap_improved))
            features["Vitesse_Améliorée_Max_AP"] = float(np.max(v_ap_improved))
        else:
            features["Vitesse_Améliorée_Moyenne_AP"] = 0.0
            features["Vitesse_Améliorée_Écart_Type_AP"] = 0.0
            features["Vitesse_Améliorée_Max_AP"] = 0.0
            
        if len(v_ml_improved) > 0:
            features["Vitesse_Améliorée_Moyenne_ML"] = float(np.mean(v_ml_improved))
            features["Vitesse_Améliorée_Écart_Type_ML"] = float(np.std(v_ml_improved))
            features["Vitesse_Améliorée_Max_ML"] = float(np.max(v_ml_improved))
        else:
            features["Vitesse_Améliorée_Moyenne_ML"] = 0.0
            features["Vitesse_Améliorée_Écart_Type_ML"] = 0.0
            features["Vitesse_Améliorée_Max_ML"] = 0.0
        
        # ===== COMMENTED OUT PREVIOUS FEATURES (for later decision) =====
        
        # # Mean & Std (commented out - replaced with French names above)
        # features["Mean_AP"] = df[cop_ap].mean()
        # features["Mean_ML"] = df[cop_ml].mean()
        # features["SD_AP"] = df[cop_ap].std()
        # features["SD_ML"] = df[cop_ml].std()

        # # Amplitude (commented out - replaced with French names above)
        # features["Amplitude_AP"] = df[cop_ap].max() - df[cop_ap].min()
        # features["Amplitude_ML"] = df[cop_ml].max() - df[cop_ml].min()

        # # Max absolute level (commented out - replaced with French names above)
        # features["MaxAbs_AP"] = float(np.nanmax(np.abs(df[cop_ap].values)))
        # features["MaxAbs_ML"] = float(np.nanmax(np.abs(df[cop_ml].values)))

        # # Slope (commented out - replaced with French names above)
        # if duration > 0:
        #     features["Slope_AP"] = (df[cop_ap].iloc[-1] - df[cop_ap].iloc[0]) / duration
        #     features["Slope_ML"] = (df[cop_ml].iloc[-1] - df[cop_ml].iloc[0]) / duration
        # else:
        #     features["Slope_AP"] = 0.0
        #     features["Slope_ML"] = 0.0

        # # yo & yff (commented out - replaced with French names above)
        # features["yo_AP"] = df[cop_ap].iloc[0]
        # features["yo_ML"] = df[cop_ml].iloc[0]
        # features["yff_AP"] = df[cop_ap].iloc[-1]
        # features["yff_ML"] = df[cop_ml].iloc[-1]

        # # Velocity metrics with guards (commented out - replaced with French method above)
        # dt = np.diff(time_vals)
        # # Guard: avoid zero/negative dt
        # dt[dt <= 0] = np.nan
        # dv_ap = np.diff(ap_vals)
        # dv_ml = np.diff(ml_vals)
        # v_ap = np.abs(dv_ap / dt)
        # v_ml = np.abs(dv_ml / dt)
        # features["MaxVelocity_AP"] = float(np.nanmax(v_ap)) if v_ap.size else 0.0
        # features["MaxVelocity_ML"] = float(np.nanmax(v_ml)) if v_ml.size else 0.0

        # Path length (2D) and mean velocity
        d_ap = np.diff(ap_vals)
        d_ml = np.diff(ml_vals)
        step_len = np.sqrt(d_ap**2 + d_ml**2)
        path_length = float(np.nansum(step_len)) if step_len.size else 0.0
        features["PathLength_2D"] = path_length
        features["MeanVelocity_2D"] = (path_length / duration) if duration > 0 else 0.0

        # ===== QUIET STANDING FEATURES (commented out - for later decision) =====
        
        # # Quiet standing features (within full interval) - commented out
        # for axis, col in zip(["AP", "ML"], [cop_ap, cop_ml]):
        #     signal = df[col].values
        #     mean_val = np.mean(signal)
        #     zero_crossings = np.where(np.diff(np.signbit(signal - mean_val)))[0]
        #     duration = time[-1] - time[0] if len(time) > 1 else 1
        #     freq = len(zero_crossings) / (2 * duration) if duration > 0 else 0

        #     features[f"QuietStanding_Mean_{axis}"] = mean_val
        #     features[f"QuietStanding_Frequency_{axis}"] = freq

        # # Robust dispersion (MAD-based) - commented out
        # for axis, arr in zip(["AP", "ML"], [ap_vals, ml_vals]):
        #     med = np.median(arr)
        #     mad = np.median(np.abs(arr - med))
        #     robust_sd = 1.4826 * mad
        #     features[f"MAD_{axis}"] = float(mad)
        #     features[f"RobustSD_{axis}"] = float(robust_sd)

        # # Sway area approximations using ellipse - commented out
        # # Classic ellipse area ~ pi * SD_AP * SD_ML; 95% ellipse multiply by chi2(2,0.95)=5.991
        # sd_ap = features["Écart_Type_AP"]  # Using French names
        # sd_ml = features["Écart_Type_ML"]
        # features["SwayArea_Ellipse"] = float(np.pi * sd_ap * sd_ml)
        # features["SwayArea_Ellipse95"] = float(5.991 * np.pi * sd_ap * sd_ml)
            
        # Add %BoS features (always calculated for research compatibility)
        bos_features = self.compute_percent_bos_features(features)
        features.update(bos_features)
        
        # Normalization if needed (only spatial features)
        if self.normalized:
            features = self._normalize(features)

        print("✅ Extraction des caractéristiques terminée.")
        return features
    
    def _normalize(self, feats: dict) -> dict:
        """
        Normalize ONLY spatial features by foot dimensions (research paper standard).
        
        Based on research papers, only spatial displacement features should be normalized,
        NOT velocity, slope, or temporal features.

        Parameters
        ----------
        feats : dict
            Raw feature mapping.

        Returns
        -------
        dict
            Normalized feature mapping with only spatial features scaled.
        """
        import re
        
        # Define which features should be normalized (spatial features only)
        _SPATIAL_KEYS = re.compile(
            r'^(Moyenne|Étendue|Amplitude|Max|Min|CrossPhase_Extremum|COPmax_minus_COPmean|'
            r'COPmin_minus_COPmean|Max_Excursion_from_Baseline|Forward_Excursion|'
            r'Backward_Excursion|Right_Excursion|Left_Excursion|Total_.*_Excursion|'
            r'RMS_.*_Axis|Max_Excursion_.*|Mean_.*_Axis)_(AP|ML)$'
        )

        norm_ap = float(self.foot_length) if self.foot_length else 25.0  # cm
        norm_ml = float(self.foot_width) if self.foot_width else 10.0    # cm

        normalized = {}
        for key, value in feats.items():
            if isinstance(value, (int, float, np.floating)) and _SPATIAL_KEYS.match(key):
                # Only normalize spatial features
                if key.endswith("_AP"):
                    normalized[key] = value / norm_ap
                elif key.endswith("_ML"):
                    normalized[key] = value / norm_ml
                else:
                    normalized[key] = value
            else:
                # Keep velocity, slope, temporal features unchanged
                normalized[key] = value

        return normalized

    def compute_percent_bos_features(self, features: dict, movement_direction: str = None) -> dict:
        """
        Compute %BoS (Percent Base of Support) features according to research papers.
        
        This method calculates maximum COP excursions as percentages of foot dimensions,
        following the standard from Blanchet et al. and Guetiti et al.
        
        Formula:
        %BoS_AP = 100 × (Forward_Excursion + Backward_Excursion) / Foot_Length
        %BoS_ML = 100 × (Right_Excursion + Left_Excursion) / Foot_Width
        
        Args:
            features (dict): Raw features dictionary
            movement_direction (str): Movement direction for axis-specific calculations
            
        Returns:
            dict: Dictionary with %BoS features added
        """
        bos_features = {}
        
        foot_length_cm = float(self.foot_length) if self.foot_length else 25.0  # cm
        foot_width_cm = float(self.foot_width) if self.foot_width else 10.0     # cm
        
        # Convert mm to cm if needed (assuming input is in mm)
        unit_conversion = 0.1  # mm to cm
        
        # Calculate total excursions
        if 'Forward_Excursion_AP' in features and 'Backward_Excursion_AP' in features:
            ap_total_cm = (features['Forward_Excursion_AP'] + features['Backward_Excursion_AP']) * unit_conversion
            bos_features['AP_Total_Excursion_cm'] = ap_total_cm
            bos_features['AP_PercentBoS'] = 100.0 * ap_total_cm / foot_length_cm
        
        if 'Right_Excursion_ML' in features and 'Left_Excursion_ML' in features:
            ml_total_cm = (features['Right_Excursion_ML'] + features['Left_Excursion_ML']) * unit_conversion
            bos_features['ML_Total_Excursion_cm'] = ml_total_cm
            bos_features['ML_PercentBoS'] = 100.0 * ml_total_cm / foot_width_cm
        
        # Individual directional excursions as %BoS
        directional_excursions = {
            'Forward_Excursion_AP': ('Forward_PercentBoS_AP', foot_length_cm),
            'Backward_Excursion_AP': ('Backward_PercentBoS_AP', foot_length_cm),
            'Right_Excursion_ML': ('Right_PercentBoS_ML', foot_width_cm),
            'Left_Excursion_ML': ('Left_PercentBoS_ML', foot_width_cm)
        }
        
        for original_key, (bos_key, foot_dimension) in directional_excursions.items():
            if original_key in features:
                excursion_cm = features[original_key] * unit_conversion
                bos_features[bos_key] = 100.0 * excursion_cm / foot_dimension
        
        # Maximum excursion from baseline as %BoS
        if 'Max_Excursion_from_Baseline_AP' in features:
            excursion_cm = features['Max_Excursion_from_Baseline_AP'] * unit_conversion
            bos_features['Max_Excursion_Baseline_PercentBoS_AP'] = 100.0 * excursion_cm / foot_length_cm
        
        if 'Max_Excursion_from_Baseline_ML' in features:
            excursion_cm = features['Max_Excursion_from_Baseline_ML'] * unit_conversion
            bos_features['Max_Excursion_Baseline_PercentBoS_ML'] = 100.0 * excursion_cm / foot_width_cm
        
        # COPmax - COPmean as %BoS (research paper specific)
        if 'COPmax_minus_COPmean_AP' in features:
            cop_diff_cm = abs(features['COPmax_minus_COPmean_AP']) * unit_conversion
            bos_features['COPmax_minus_COPmean_PercentBoS_AP'] = 100.0 * cop_diff_cm / foot_length_cm
        
        if 'COPmax_minus_COPmean_ML' in features:
            cop_diff_cm = abs(features['COPmax_minus_COPmean_ML']) * unit_conversion
            bos_features['COPmax_minus_COPmean_PercentBoS_ML'] = 100.0 * cop_diff_cm / foot_width_cm
        
        return bos_features

    def compute_axis_specific_features(self, df: pd.DataFrame, time_col: str, cop_ap: str, cop_ml: str, 
                                     movement_direction: str) -> dict:
        """
        Compute axis-specific features based on movement direction.
        
        Based on Blanchet et al. 2019 and Guetiti et al. 2024:
        - Leaning axis: AP for forward/backward, ML for left/right
        - Perpendicular axis: ML for forward/backward, AP for left/right
        
        Args:
            df (pd.DataFrame): Phase data
            time_col (str): Name of the time column
            cop_ap (str): Name of the CoP AP column
            cop_ml (str): Name of the CoP ML column
            movement_direction (str): 'Avant', 'Arrière', 'Droite', 'Gauche'
            
        Returns:
            dict: Dictionary with axis-specific features
        """
        features = {}
        
        # Determine leaning and perpendicular axes based on movement direction
        if movement_direction in ['Avant', 'Arrière']:
            leaning_axis = 'AP'
            perpendicular_axis = 'ML'
            leaning_col = cop_ap
            perp_col = cop_ml
        elif movement_direction in ['Droite', 'Gauche']:
            leaning_axis = 'ML'
            perpendicular_axis = 'AP'
            leaning_col = cop_ml
            perp_col = cop_ap
        else:
            # Default to AP as leaning axis
            leaning_axis = 'AP'
            perpendicular_axis = 'ML'
            leaning_col = cop_ap
            perp_col = cop_ml
        
        # RMS amplitude on leaning axis (main movement axis)
        features[f"RMS_Leaning_Axis_{leaning_axis}"] = df[leaning_col].std()
        
        # RMS amplitude on perpendicular axis (stabilization axis)
        features[f"RMS_Perpendicular_Axis_{perpendicular_axis}"] = df[perp_col].std()
        
        # Maximum excursion on leaning axis
        features[f"Max_Excursion_Leaning_{leaning_axis}"] = df[leaning_col].max() - df[leaning_col].min()
        
        # Maximum excursion on perpendicular axis (unwanted oscillations)
        features[f"Max_Excursion_Perpendicular_{perpendicular_axis}"] = df[perp_col].max() - df[perp_col].min()
        
        # Mean position on each axis
        features[f"Mean_Leaning_{leaning_axis}"] = df[leaning_col].mean()
        features[f"Mean_Perpendicular_{perpendicular_axis}"] = df[perp_col].mean()
        
        return features

    def compute_cross_phase_extremum(self, full_df: pd.DataFrame, time_col: str, cop_ap: str, cop_ml: str, 
                                   start_time: float, end_time: float) -> dict:
        """
        Compute maximum/minimum values across a combined phase interval.
        
        For positive signals: finds maximum
        For negative signals: finds minimum (most negative value)
        
        Args:
            full_df (pd.DataFrame): Complete CoP DataFrame
            time_col (str): Name of the time column
            cop_ap (str): Name of the CoP AP column
            cop_ml (str): Name of the CoP ML column
            start_time (float): Start time of the interval (e.g., Phase1 start)
            end_time (float): End time of the interval (e.g., Phase2 end)
            
        Returns:
            dict: Dictionary with cross-phase extremum features
        """
        # Extract data for the combined interval
        interval_df = full_df[(full_df[time_col] >= start_time) & (full_df[time_col] <= end_time)].copy()
        
        if len(interval_df) < 2:
            return {
                "CrossPhase_Extremum_AP": 0.0,
                "CrossPhase_Extremum_ML": 0.0,
                "CrossPhase_Extremum_Time_AP": start_time,
                "CrossPhase_Extremum_Time_ML": start_time
            }
        
        features = {}
        
        # For AP axis
        ap_values = interval_df[cop_ap].values
        ap_mean = np.mean(ap_values)
        
        if ap_mean >= 0:  # Positive signal - find maximum
            extremum_idx_ap = np.argmax(ap_values)
            features["CrossPhase_Extremum_AP"] = float(ap_values[extremum_idx_ap])
        else:  # Negative signal - find minimum (most negative)
            extremum_idx_ap = np.argmin(ap_values)
            features["CrossPhase_Extremum_AP"] = float(ap_values[extremum_idx_ap])
        
        # Time when extremum occurs for AP
        features["CrossPhase_Extremum_Time_AP"] = float(interval_df[time_col].iloc[extremum_idx_ap])
        
        # For ML axis
        ml_values = interval_df[cop_ml].values
        ml_mean = np.mean(ml_values)
        
        if ml_mean >= 0:  # Positive signal - find maximum
            extremum_idx_ml = np.argmax(ml_values)
            features["CrossPhase_Extremum_ML"] = float(ml_values[extremum_idx_ml])
        else:  # Negative signal - find minimum (most negative)
            extremum_idx_ml = np.argmin(ml_values)
            features["CrossPhase_Extremum_ML"] = float(ml_values[extremum_idx_ml])
        
        # Time when extremum occurs for ML
        features["CrossPhase_Extremum_Time_ML"] = float(interval_df[time_col].iloc[extremum_idx_ml])
        
        return features

    # -------------------------
    # Helpers
    # -------------------------
    def _infer_sampling_rate(self, time_array: np.ndarray):
        """Infer sampling rate from a time vector (seconds).

        Uses the median Δt to reduce sensitivity to jitter or outliers.
        Returns None when estimation is not feasible.
        """
        if time_array is None or len(time_array) < 2:
            return None
        diffs = np.diff(time_array)
        diffs = diffs[np.isfinite(diffs) & (diffs > 0)]
        if diffs.size == 0:
            return None
        dt = np.median(diffs)
        return 1.0 / dt if dt > 0 else None

    def _load_settings(self):
        """Load YAML settings from `src/config/settings.yaml` when present."""
        try:
            base_dir = os.path.dirname(__file__)
            cfg_path = os.path.join(base_dir, 'config', 'settings.yaml')
            with open(cfg_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        except Exception:
            return {}

    def compute_quiet_standing_features(self, df: pd.DataFrame, time_col: str, cop_ap: str, cop_ml: str, start: float, end: float) -> dict:
        """
        Compute mean and frequency for quiet standing phase (e.g., A-B or G-H).

        Args:
            df (pd.DataFrame): Full CoP DataFrame.
            time_col (str): Name of the time column.
            cop_ap (str): Name of the CoP AP column.
            cop_ml (str): Name of the CoP ML column.
            start (float): Start time of the interval.
            end (float): End time of the interval.

        Returns:
            dict: Dictionary with quiet standing features for AP and ML.
        """
        segment = df[(df[time_col] >= start) & (df[time_col] <= end)]
        time = segment[time_col].values

        features = {}

        for axis, col in zip(["AP", "ML"], [cop_ap, cop_ml]):
            signal = segment[col].values
            mean_val = np.mean(signal)
            zero_crossings = np.where(np.diff(np.signbit(signal - mean_val)))[0]
            duration = time[-1] - time[0] if len(time) > 1 else 1
            freq = len(zero_crossings) / (2 * duration) if duration > 0 else 0

            features[f"QuietStanding_Mean_{axis}"] = mean_val
            features[f"QuietStanding_Frequency_{axis}"] = freq

        return features
