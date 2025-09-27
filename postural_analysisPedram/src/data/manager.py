"""Data management for postural analysis."""

import base64
import io
from typing import Optional, Tuple
import pandas as pd
import numpy as np
import plotly.graph_objs as go

from ..core.config import DashboardConfig


class DataManager:
    """
    Manages data loading, storage, and processing for postural analysis.
    
    This class handles the complete data lifecycle from Excel file upload
    to data extraction and column identification. It automatically detects
    AP (Anterior-Posterior) and ML (Medio-Lateral) columns and manages
    time series data.
    
    The DataManager is responsible for:
    - Loading Excel files from base64 encoded content
    - Automatically generating time columns based on sampling rate
    - Detecting AP and ML columns by name pattern matching
    - Providing data access methods for visualization and analysis
    - Managing time-based data indexing and range calculations
    
    Attributes:
        config (DashboardConfig): Configuration object containing settings
        _data (Optional[pd.DataFrame]): Loaded postural data
        _time_column (Optional[str]): Name of the time column
        _ap_column (Optional[str]): Name of the AP (Anterior-Posterior) column
        _ml_column (Optional[str]): Name of the ML (Medio-Lateral) column
        _time_range (Tuple[float, float]): Min and max time values in the dataset
    
    Example:
        >>> config = DashboardConfig(sampling_rate=100)
        >>> data_manager = DataManager(config)
        >>> success = data_manager.load_excel_from_contents(excel_contents)
        >>> if success:
        ...     print(f"Data loaded: {data_manager.data.shape}")
    """
    
    def __init__(self, config: DashboardConfig):
        """
        Initialize the DataManager with configuration.
        
        Args:
            config (DashboardConfig): Configuration object containing settings
                like sampling rate and other data processing parameters.
        """
        self.config = config
        self._data: Optional[pd.DataFrame] = None
        self._time_column: Optional[str] = None
        self._ap_column: Optional[str] = None
        self._ml_column: Optional[str] = None
        self._time_range: Tuple[float, float] = (0.0, 0.0)
    
    @property
    def data(self) -> Optional[pd.DataFrame]:
        """
        Get the loaded postural data.
        
        Returns:
            Optional[pd.DataFrame]: The loaded DataFrame containing postural data,
                                  or None if no data has been loaded yet.
        """
        return self._data
    
    @property
    def time_range(self) -> Tuple[float, float]:
        """
        Get the time range of the loaded data.
        
        Returns:
            Tuple[float, float]: A tuple containing (min_time, max_time) in seconds.
                               Returns (0.0, 0.0) if no data is loaded.
        """
        return self._time_range
    
    @property
    def ap_column(self) -> Optional[str]:
        """
        Get the name of the Anterior-Posterior (AP) column.
        
        Returns:
            Optional[str]: The name of the AP column if detected, None otherwise.
                         AP columns are identified by containing 'AP' in their name.
        """
        return self._ap_column
    
    @property
    def ml_column(self) -> Optional[str]:
        """
        Get the name of the Medio-Lateral (ML) column.
        
        Returns:
            Optional[str]: The name of the ML column if detected, None otherwise.
                         ML columns are identified by containing 'ML' in their name.
        """
        return self._ml_column
    
    def load_excel_from_contents(self, contents: str) -> bool:
        """
        Load Excel data from base64 encoded string.
        
        This method processes uploaded Excel files by decoding the base64 content,
        reading the Excel data into a pandas DataFrame, and automatically
        processing the data to identify columns and generate time series.
        
        Args:
            contents (str): Base64 encoded Excel file content from file upload.
                          Expected format: 'data:application/...,<base64_data>'
        
        Returns:
            bool: True if data was successfully loaded and processed, False otherwise.
        
        Side Effects:
            - Updates _data with loaded DataFrame
            - Calls _process_data() to identify columns and generate time series
            - Prints status messages about the loading process
        
        Example:
            >>> success = data_manager.load_excel_from_contents(uploaded_contents)
            >>> if success:
            ...     print(f"Loaded {data_manager.data.shape[0]} rows")
        """
        if contents is None:
            return False
        
        try:
            content_type, content_string = contents.split(',')
            decoded = base64.b64decode(content_string)
            df = pd.read_excel(io.BytesIO(decoded))
            
            # Store the data
            self._data = df
            self._process_data()
            print(f"✅ Fichier analysé: {df.shape}")
            print(f"📊 Colonnes trouvées: {list(df.columns)}")
            print(f"🔍 AP column: {self._ap_column}")
            print(f"🔍 ML column: {self._ml_column}")
            print(f"⏰ Time range: {self._time_range}")
            return True
            
        except Exception as e:
            print(f"❌ Erreur lors du chargement: {e}")
            return False
    
    def _process_data(self):
        """
        Process loaded data to extract column information and time range.
        
        This internal method performs several data processing tasks:
        1. Generates a Time column if not present, using the configured sampling rate
        2. Automatically detects AP and ML columns by name pattern matching
        3. Calculates and stores the time range of the dataset
        
        The method modifies the internal state by updating:
        - _data: Adds Time column if missing
        - _ap_column: Sets the detected AP column name
        - _ml_column: Sets the detected ML column name
        - _time_range: Sets the (min_time, max_time) tuple
        
        Column Detection Logic:
        - AP columns: Any column name containing 'AP' (case-insensitive)
        - ML columns: Any column name containing 'ML' (case-insensitive)
        
        Note:
            This is an internal method called automatically by load_excel_from_contents().
        """
        if self._data is None:
            return
        
        # Add Time column if missing
        if 'Time' not in self._data.columns:
            self._data['Time'] = [i / self.config.sampling_rate for i in range(len(self._data))]
        
        # Find AP and ML columns
        for col in self._data.columns:
            if 'AP' in col.upper():
                self._ap_column = col
            elif 'ML' in col.upper():
                self._ml_column = col
        
        # Set time range
        self._time_range = (self._data['Time'].min(), self._data['Time'].max())
    
    def get_index_for_time(self, target_time: float) -> int:
        """
        Find the closest data index for a given time value.
        
        This method performs nearest-neighbor search to find the data point
        that is closest in time to the target time value. It's used for
        converting time-based positions to array indices.
        
        Args:
            target_time (float): The target time value in seconds.
        
        Returns:
            int: The index of the data point closest to the target time.
                Returns 0 if no data is loaded or Time column is missing.
        
        Example:
            >>> idx = data_manager.get_index_for_time(2.5)
            >>> print(f"Data point at time 2.5s is at index {idx}")
        """
        if self._data is None or 'Time' not in self._data.columns:
            return 0
        
        time_diff = np.abs(self._data['Time'] - target_time)
        return time_diff.idxmin()
    
    def get_data_trace(self, column: str) -> Optional[go.Scatter]:
        """
        Get a plotly Scatter trace for a specific data column.
        
        This method creates a plotly Scatter trace that can be added to graphs.
        It automatically assigns colors based on column type (blue for AP, red for ML)
        and uses the Time column for the x-axis.
        
        Args:
            column (str): Name of the data column to create a trace for.
                        Should be one of the detected AP or ML columns.
        
        Returns:
            Optional[go.Scatter]: A plotly Scatter trace object ready for plotting,
                                or None if the column doesn't exist or no data is loaded.
        
        Color Scheme:
            - AP columns: Blue line
            - ML columns: Red line
            - Other columns: Blue line (default)
        
        Example:
            >>> trace = data_manager.get_data_trace('AP_data')
            >>> if trace:
            ...     fig.add_trace(trace)
        """
        if self._data is None or column not in self._data.columns:
            print(f"❌ Fail to get data trace for column: {column}")
            print(f"   Data available: {self._data is not None}")
            print(f"   Columns: {list(self._data.columns) if self._data is not None else 'None'}")
            return None
        
        print(f"✅ Get data trace for column: {column}")
        print(f"   Data points: {len(self._data)}, Time range: {self._data['Time'].min():.3f} to {self._data['Time'].max():.3f}")
        print(f"   Value range: {self._data[column].min():.3f} to {self._data[column].max():.3f}")
        
        color = 'blue' if 'AP' in column.upper() else 'red'
        trace = go.Scatter(
            x=self._data['Time'], 
            y=self._data[column], 
            mode='lines', 
            name=f'{column}', 
            line=dict(color=color, width=3),
            showlegend=True,
            visible=True,  # Explicitly set visibility
            opacity=1.0    # Make sure it's fully opaque
        )
        print(f"✅ Trace created for {column}: {len(trace.x)} points")
        return trace
    
    def get_y_range(self) -> Tuple[float, float]:
        """
        Get the y-axis range for plotting vertical lines and annotations.
        
        This method calculates the overall range of values across all postural
        data columns (AP and ML) to determine appropriate y-axis limits for
        drawing vertical phase lines that span the entire data range.
        
        Returns:
            Tuple[float, float]: A tuple containing (min_y, max_y) values across
                               all postural data columns. Returns (0, 0) if no data
                               is loaded or no postural columns are detected.
        
        Note:
            The range includes values from both AP and ML columns to ensure
            vertical lines span the entire visible data range.
        """
        if self._data is None:
            print("⚠️ No data available for y_range calculation")
            return (0, 0)
        
        y_values = []
        if self._ap_column and self._ap_column in self._data.columns:
            ap_min, ap_max = self._data[self._ap_column].min(), self._data[self._ap_column].max()
            y_values.extend([ap_min, ap_max])
            print(f"📊 AP column '{self._ap_column}': min={ap_min:.3f}, max={ap_max:.3f}")
        
        if self._ml_column and self._ml_column in self._data.columns:
            ml_min, ml_max = self._data[self._ml_column].min(), self._data[self._ml_column].max()
            y_values.extend([ml_min, ml_max])
            print(f"📊 ML column '{self._ml_column}': min={ml_min:.3f}, max={ml_max:.3f}")
        
        if not y_values:
            print("⚠️ No valid y values found, using default range")
            return (-10, 10)  # Default range instead of (0,0)
        
        y_min, y_max = min(y_values), max(y_values)
        # Add some padding to the range
        padding = (y_max - y_min) * 0.1 if y_max != y_min else 1.0
        result = (y_min - padding, y_max + padding)
        print(f"📊 Y range calculated: {result}")
        return result
    
    def get_phase_data(self, start_time: float, end_time: float) -> Optional[pd.DataFrame]:
        """
        Extract data for a specific phase between two time points.
        
        This method slices the dataset to return only the data points that fall
        within the specified time range. It's used for phase-based feature
        calculation and analysis.
        
        Args:
            start_time (float): Start time of the phase in seconds.
            end_time (float): End time of the phase in seconds.
        
        Returns:
            Optional[pd.DataFrame]: A DataFrame containing only the data points
                                  within the specified time range, or None if
                                  no data is loaded or required columns are missing.
        
        Behavior:
            - Automatically handles reversed time order (start > end)
            - Includes both start and end indices in the result
            - Returns a copy of the data to prevent accidental modification
            - Requires both AP and ML columns to be detected
        
        Example:
            >>> phase_data = data_manager.get_phase_data(1.0, 3.0)
            >>> if phase_data is not None:
            ...     print(f"Phase has {len(phase_data)} data points")
        """
        if self._data is None or self._ap_column is None or self._ml_column is None:
            return None
        
        # Find indices for the time range
        start_idx = self.get_index_for_time(start_time)
        end_idx = self.get_index_for_time(end_time)
        
        # Ensure proper order
        if start_idx > end_idx:
            start_idx, end_idx = end_idx, start_idx
        
        # Extract phase data
        phase_data = self._data.iloc[start_idx:end_idx+1].copy()
        
        return phase_data
