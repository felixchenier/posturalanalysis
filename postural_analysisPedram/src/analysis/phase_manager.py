"""Phase line management for postural analysis."""

from typing import Dict, List, Tuple, Any
import plotly.graph_objs as go

from ..core.config import DashboardConfig
from ..data.manager import DataManager


class PhaseLineManager:
    """
    Manages phase lines and their positions for postural analysis.
    
    This class handles the positioning and management of phase markers that divide
    the postural data into meaningful analysis segments. It provides functionality
    for interactive positioning, automatic adjustments, and drag-based updates.
    
    Key Features:
    - Interactive positioning of phase markers via time inputs or drag operations
    - Automatic adjustment of dependent markers (e.g., Phase1_End)
    - Conversion between time values and data indices
    - Generation of phase boundaries for feature calculation
    - Creation of visual elements (lines, shapes) for graph display
    
    The manager ensures that Phase1_End is always positioned at the midpoint
    between Phase1_start and Phase2_End, automatically adjusting when either
    of these points changes.
    
    Attributes:
        config (DashboardConfig): Configuration containing key points and colors
        data_manager (DataManager): Data manager for accessing time range and indices
        _positions (Dict[str, float]): Current positions of each phase marker in seconds
    
    Example:
        >>> phase_manager = PhaseLineManager(config, data_manager)
        >>> boundaries = phase_manager.get_phase_boundaries()
        >>> for name, start, end in boundaries:
        ...     print(f"Phase {name}: {start:.3f}s - {end:.3f}s")
    """
    
    def __init__(self, config: DashboardConfig, data_manager: DataManager):
        """
        Initialize the phase line manager.
        
        Args:
            config (DashboardConfig): Configuration object containing key points
                                     and color settings for phase markers.
            data_manager (DataManager): Data manager instance for accessing
                                      time range and data indexing methods.
        """
        self.config = config
        self.data_manager = data_manager
        self._positions: Dict[str, float] = {}
        self._update_default_positions()
    
    def _update_default_positions(self):
        """
        Update default positions based on current data range.
        
        This internal method distributes all phase markers evenly across the
        available time range. It's called automatically when new data is loaded
        or when the manager is initialized.
        
        The markers are distributed with equal spacing from the minimum to
        maximum time values in the dataset.
        """
        time_min, time_max = self.data_manager.time_range
        
        if time_max > time_min:
            interval = (time_max - time_min) / (len(self.config.key_points) - 1)
            for i, point in enumerate(self.config.key_points):
                self._positions[point] = time_min + i * interval
        else:
            for point in self.config.key_points:
                self._positions[point] = 0.0
    
    def get_positions(self) -> List[float]:
        """
        Get current positions of all phase markers as an ordered list.
        
        Returns:
            List[float]: List of position values in seconds, ordered according
                        to the key_points configuration. Missing positions
                        default to 0.0.
        
        Example:
            >>> positions = phase_manager.get_positions()
            >>> print(f"Current positions: {positions}")
        """
        return [self._positions.get(point, 0.0) for point in self.config.key_points]
    
    def get_phase_boundaries(self) -> List[Tuple[str, float, float]]:
        """
        Get phase boundaries as a list of (phase_name, start_time, end_time) tuples.
        
        This method creates phase definitions by pairing consecutive markers.
        Each phase spans from one marker to the next, creating analysis segments
        that can be used for feature calculation.
        
        Returns:
            List[Tuple[str, float, float]]: List of phase definitions where each
                                          tuple contains (phase_name, start_time, end_time).
                                          Phase names are generated as 'start_marker_to_end_marker'.
        
        Example:
            >>> boundaries = phase_manager.get_phase_boundaries()
            >>> for name, start, end in boundaries:
            ...     print(f"{name}: {start:.3f}s to {end:.3f}s")
        """
        boundaries = []
        positions = self.get_positions()
        
        for i in range(len(positions) - 1):
            phase_name = f"{self.config.key_points[i]}_to_{self.config.key_points[i+1]}"
            start_time = positions[i]
            end_time = positions[i + 1]
            boundaries.append((phase_name, start_time, end_time))
        
        return boundaries
    
    def _auto_adjust_phase1_end(self):
        """
        Automatically adjust Phase1_End to be in the middle between Phase1_start and Phase2_End.
        
        This method implements automatic positioning logic for the Phase1_End marker.
        It calculates the midpoint between Phase1_start and Phase2_End markers
        and updates Phase1_End accordingly. This ensures consistent phase division
        for analysis purposes.
        
        The adjustment only occurs if both Phase1_start and Phase2_End markers
        are present in the current positions.
        
        Side Effects:
            - Updates the _positions dictionary for 'Phase1_End'
            - Prints status message about the adjustment
        
        Note:
            This is called automatically when Phase1_start or Phase2_End positions change.
        """
        if 'Phase1_start' in self._positions and 'Phase2_End' in self._positions:
            phase1_start = self._positions['Phase1_start']
            phase2_end = self._positions['Phase2_End']
            
            # Calculate middle position
            middle_position = (phase1_start + phase2_end) / 2
            
            # Update Phase1_End position
            self._positions['Phase1_End'] = middle_position
            
            print(f"🔄 Auto-adjusted Phase1_End to middle: {middle_position:.3f}s (between {phase1_start:.3f}s and {phase2_end:.3f}s)")
    
    def update_positions_from_inputs(self, time_values: List[Any]) -> bool:
        """
        Update marker positions from user input values.
        
        This method processes time input values from the UI and updates the
        internal position tracking. It validates inputs, ensures they fall
        within the data time range, and triggers automatic adjustments.
        
        Args:
            time_values (List[Any]): List of time values corresponding to each
                                   key point. Values can be None, empty strings,
                                   or numeric values.
        
        Returns:
            bool: True if positions were successfully updated, False if inputs
                 are invalid or don't match the expected number of key points.
        
        Validation:
            - Ensures time_values length matches key_points length
            - Validates numeric conversion of input values
            - Clamps values to the valid time range
            - Triggers auto-adjustment of dependent markers
        
        Example:
            >>> success = phase_manager.update_positions_from_inputs(['0.5', '1.0', '2.0'])
            >>> if success:
            ...     print("Positions updated successfully")
        """
        if not time_values or len(time_values) != len(self.config.key_points):
            return False
        
        time_min, time_max = self.data_manager.time_range
        updated = False
        
        try:
            for i, (point, value) in enumerate(zip(self.config.key_points, time_values)):
                if value is not None and value != '':
                    pos = float(value)
                    # Validate position is within range
                    pos = max(time_min, min(time_max, pos))
                    self._positions[point] = pos
                    updated = True
            
            # Auto-adjust Phase1_End if Phase1_start or Phase2_End changed
            if updated:
                self._auto_adjust_phase1_end()
                
            return True
        except (ValueError, TypeError):
            return False
    
    def update_positions_from_drag(self, relayout_data: Dict[str, Any]) -> bool:
        """
        Update marker positions from graph drag events.
        
        This method processes relayout data from Plotly graph interactions,
        specifically handling drag events on the phase marker shapes. It
        parses the shape modification data and updates marker positions accordingly.
        
        Args:
            relayout_data (Dict[str, Any]): Plotly relayout data containing
                                          shape modification information.
                                          Expected keys like 'shapes[N].x0', 'shapes[N].x1'.
        
        Returns:
            bool: True if any positions were updated from the drag event,
                 False if no valid drag data was found.
        
        Processing Logic:
            - Parses shape index from relayout keys (e.g., 'shapes[0].x0')
            - Maps shape indices to corresponding key points
            - Extracts new position values from x0/x1 properties
            - Validates and clamps positions to valid time range
            - Triggers automatic adjustment of dependent markers
        
        Example:
            >>> relayout = {'shapes[2].x0': 1.5, 'shapes[2].x1': 1.5}
            >>> updated = phase_manager.update_positions_from_drag(relayout)
            >>> if updated:
            ...     print("Marker positions updated from drag")
        """
        if not relayout_data:
            return False
        
        time_min, time_max = self.data_manager.time_range
        updated = False
        
        print(f"🔍 Processing relayout data: {relayout_data}")
        
        for key, value in relayout_data.items():
            print(f"   Key: {key}, Value: {value}")
            
            # Check for shape dragging events
            if 'shapes' in key:
                try:
                    # Extract shape index from key like 'shapes[0].x0'
                    if '[' in key and ']' in key:
                        shape_idx_str = key.split('[')[1].split(']')[0]
                        shape_idx = int(shape_idx_str)
                        
                        if shape_idx < len(self.config.key_points):
                            point = self.config.key_points[shape_idx]
                            
                            # Handle different shape properties
                            if 'x0' in key or 'x1' in key:
                                # Line was dragged horizontally
                                new_pos = max(time_min, min(time_max, value))
                                self._positions[point] = new_pos
                                print(f"   ✅ Updated {point} position to {new_pos:.3f}s")
                                updated = True
                            
                except (ValueError, TypeError, IndexError) as e:
                    print(f"   ❌ Error processing shape key {key}: {e}")
                    continue
        
        # Auto-adjust Phase1_End if any relevant position changed
        if updated:
            self._auto_adjust_phase1_end()
            print(f"   📍 Final positions after auto-adjust: {self._positions}")
        
        return updated
    
    def get_vertical_lines(self) -> List[go.Scatter]:
        """
        Get vertical line traces for graph visualization.
        
        This method creates Plotly Scatter traces that represent the phase
        markers as vertical lines on the graph. Each line spans the full
        y-range of the data and is colored according to the configuration.
        
        Returns:
            List[go.Scatter]: List of Plotly Scatter traces representing
                            vertical lines for each phase marker.
        
        Line Properties:
            - Extends from minimum to maximum y-value of the data
            - Uses dashed line style for visual distinction
            - Colored according to slider_colors configuration
            - Named according to the key point labels
            - Hidden from legend to avoid clutter
        
        Note:
            These traces are for display purposes. Interactive functionality
            is handled by the shapes returned by get_shapes().
        """
        lines = []
        y_min, y_max = self.data_manager.get_y_range()
        
        for point in self.config.key_points:
            pos = self._positions.get(point, 0.0)
            color = self.config.slider_colors.get(point, '#333')
            
            lines.append(go.Scatter(
                x=[pos, pos],
                y=[y_min, y_max],
                mode='lines',
                line=dict(color=color, width=3, dash='dash'),
                name=point,
                showlegend=False
            ))
        
        return lines
    
    def get_shapes(self) -> List[Dict[str, Any]]:
        """
        Get shape definitions for draggable phase lines.
        
        This method creates Plotly shape definitions that enable interactive
        dragging of phase markers. Each shape represents a vertical line that
        users can drag to reposition phase boundaries.
        
        Returns:
            List[Dict[str, Any]]: List of Plotly shape dictionaries defining
                                draggable vertical lines. Each dictionary contains
                                position, styling, and interaction properties.
        
        Shape Properties:
            - Type: 'line' for vertical lines
            - Position: x0=x1=current_position, y0=y_min, y1=y_max
            - Styling: Color and width from configuration
            - Interactive: editable=True for drag functionality
            - Named: Includes point name for identification
        
        Usage:
            The returned shapes should be added to a Plotly figure's layout
            to enable interactive phase marker positioning.
        
        Example:
            >>> shapes = phase_manager.get_shapes()
            >>> fig.update_layout(shapes=shapes)
        """
        shapes = []
        y_min, y_max = self.data_manager.get_y_range()
        
        for point in self.config.key_points:
            pos = self._positions.get(point, 0.0)
            color = self.config.slider_colors.get(point, '#333')
            
            shapes.append({
                'type': 'line',
                'x0': pos, 'y0': y_min, 'x1': pos, 'y1': y_max,
                'line': {'color': color, 'width': 3},
                'editable': True,
                'name': point
            })
        
        return shapes

