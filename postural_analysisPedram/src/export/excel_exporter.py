"""Advanced Excel export functionality."""

import datetime
from io import BytesIO
from typing import Tuple, Dict, List, Any

# Import Excel handling libraries
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

from ..data.models import ParticipantInfo
from ..data.manager import DataManager
from ..analysis.phase_manager import PhaseLineManager
from ..analysis.feature_calculator import FeatureCalculator


class AdvancedExcelExporter:
    """
    Advanced Excel exporter for organizing features by phases and participants.
    
    This class creates a sophisticated Excel export structure where:
    - Each phase gets its own worksheet
    - Each feature becomes a separate table within the phase sheet
    - Tables are organized with participants as rows and conditions as columns
    - Professional formatting with headers, borders, and styling
    
    Features:
        - Multi-sheet organization by analysis phases
        - Feature-specific tables within each sheet
        - Participant and condition matrix organization
        - Professional styling and formatting
        - Comprehensive data export for research analysis
    
    Attributes:
        data_manager (DataManager): Data manager for accessing raw data
        phase_manager (PhaseLineManager): Phase manager for boundary information
        feature_calculator (FeatureCalculator): Calculator containing computed features
    """
    
    def __init__(self, data_manager: DataManager, phase_manager: PhaseLineManager, feature_calculator: FeatureCalculator):
        """
        Initialize the advanced Excel exporter.
        
        Args:
            data_manager (DataManager): Data manager for accessing raw data
            phase_manager (PhaseLineManager): Phase manager for boundary information
            feature_calculator (FeatureCalculator): Calculator containing computed features
        """
        self.data_manager = data_manager
        self.phase_manager = phase_manager
        self.feature_calculator = feature_calculator
        self.participant_data_store = {}  # Will store data for multiple participants
    
    def add_participant_data(self, participant_info: ParticipantInfo, features: Dict[str, Dict[str, float]]):
        """
        Add participant data to the store for export.
        
        Args:
            participant_info (ParticipantInfo): Participant information
            features (Dict[str, Dict[str, float]]): Calculated features by phase
        """
        # Create condition key from participant info
        condition_key = self._create_condition_key(participant_info)
        participant_key = participant_info.participant_id or "Participant_Unknown"
        
        if participant_key not in self.participant_data_store:
            self.participant_data_store[participant_key] = {}
        
        self.participant_data_store[participant_key][condition_key] = {
            'participant_info': participant_info,
            'features': features
        }
    
    def _create_condition_key(self, participant_info: ParticipantInfo) -> str:
        """
        Create a condition key from participant information.
        
        Args:
            participant_info (ParticipantInfo): Participant information
            
        Returns:
            str: Condition key like "Forward_Ouverts_Foam_t1_Normalized" or "Backward_Fermés_Firm_t2_Raw"
        """
        movement_direction = participant_info.movement_direction or "Unknown"
        eye_condition = participant_info.eye_condition or "Unknown"
        surface_condition = participant_info.surface_condition or "Unknown"
        test_repetition = participant_info.test_repetition or "t1"
        normalize_suffix = "Normalized" if participant_info.normalize else "Raw"
        return f"{movement_direction}_{eye_condition}_{surface_condition}_{test_repetition}_{normalize_suffix}"
    
    def export_to_excel(self, current_participant: ParticipantInfo, current_features: Dict[str, Dict[str, float]]) -> Tuple[bool, str, bytes]:
        """
        Export all participant data to Excel with advanced organization.
        
        This method creates a comprehensive Excel file with:
        - One sheet per analysis phase
        - One table per feature within each sheet
        - Participants as rows, conditions as columns
        
        Args:
            current_participant (ParticipantInfo): Current participant to add (used for filename only if no stored data)
            current_features (Dict[str, Dict[str, float]]): Current features to add (only used if no stored data)
            
        Returns:
            Tuple[bool, str, bytes]: (success, filename, file_content) for download
        """
        try:
            if not OPENPYXL_AVAILABLE:
                print("❌ openpyxl not available - cannot export to Excel")
                return False, None, None
            
            # If we don't have stored data, add current participant data
            if not self.participant_data_store and current_features:
                self.add_participant_data(current_participant, current_features)
            
            # Check if we have any data to export
            if not self.participant_data_store:
                print("❌ No participant data to export")
                return False, None, None
            
            # Create workbook
            wb = Workbook()
            wb.remove(wb.active)  # Remove default sheet
            
            # Get all unique phases from stored data
            all_phases = set()
            for participant_data in self.participant_data_store.values():
                for condition_data in participant_data.values():
                    all_phases.update(condition_data['features'].keys())
            
            if not all_phases:
                print("❌ No phase data found to export")
                return False, None, None
            
            # Create summary sheets first
            self._create_summary_sheets(wb, current_participant)
            
            # Create a sheet for each phase with all conditions as columns
            sorted_phases = sorted(list(all_phases))
            for phase_name in sorted_phases:
                ws = wb.create_sheet(self._sanitize_sheet_name(phase_name))
                self._create_phase_sheet(ws, phase_name)
            
            # Generate filename with timestamp and participant info
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            participant_id = current_participant.participant_id or "MultiCondition"
            filename = f"multi_condition_export_{participant_id}_{timestamp}.xlsx"
            
            # Save to BytesIO for download
            buffer = BytesIO()
            wb.save(buffer)
            buffer.seek(0)
            file_content = buffer.getvalue()
            buffer.close()
            
            # Get export statistics
            condition_count = sum(len(participant_data) for participant_data in self.participant_data_store.values())
            participant_count = len(self.participant_data_store)
            
            print(f"✅ Multi-condition export successful: {filename}")
            print(f"📊 Exported {participant_count} participants with {condition_count} total conditions across {len(all_phases)} phases")
            
            return True, filename, file_content
            
        except Exception as e:
            print(f"❌ Multi-condition export failed: {e}")
            import traceback
            traceback.print_exc()
            return False, None, None
    
    def _get_phases_in_order(self) -> List[str]:
        """
        Get phases in the correct order based on key_points sequence.
        
        Returns:
            List[str]: Phase names in the order they appear in the analysis workflow
        """
        # Get the key points from data manager config
        key_points = self.data_manager.config.key_points
        phases_in_order = []
        
        # Create phase names in sequential order
        for i in range(len(key_points) - 1):
            phase_name = f"{key_points[i]}_to_{key_points[i+1]}"
            phases_in_order.append(phase_name)
        
        return phases_in_order
    
    def _create_summary_sheets(self, wb: Workbook, current_participant: ParticipantInfo):
        """
        Create summary sheets at the beginning of the workbook.
        
        Args:
            wb (Workbook): Excel workbook
            current_participant (ParticipantInfo): Current participant information
        """
        # Sheet 1: Multi-Condition Overview
        ws_overview = wb.create_sheet("1_Multi_Condition_Overview", 0)
        self._create_multi_condition_overview_sheet(ws_overview)
        
        # Sheet 2: Participant Information Summary
        ws_participant = wb.create_sheet("2_Participant_Info", 1)
        self._create_participant_summary_sheet(ws_participant, current_participant)
        
        # Sheet 3: Indicator Lines Summary
        ws_indicators = wb.create_sheet("3_Indicator_Lines", 2)
        self._create_indicators_summary_sheet(ws_indicators)
        
        # Sheet 4: Phases Summary
        ws_phases = wb.create_sheet("4_Phases_Summary", 3)
        self._create_phases_summary_sheet(ws_phases)
    
    def _create_multi_condition_overview_sheet(self, ws):
        """Create a comprehensive multi-condition overview sheet."""
        # Title
        ws['A1'] = "🔄 VUE D'ENSEMBLE MULTI-CONDITIONS"
        title_cell = ws['A1']
        title_cell.font = Font(size=18, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="8B4513", end_color="8B4513", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center")
        ws.merge_cells('A1:G1')
        
        # Summary statistics
        total_participants = len(self.participant_data_store)
        total_conditions = sum(len(participant_data) for participant_data in self.participant_data_store.values())
        
        # Get all unique conditions
        all_conditions = set()
        for participant_data in self.participant_data_store.values():
            all_conditions.update(participant_data.keys())
        
        # Statistics section
        ws['A3'] = "📊 STATISTIQUES GÉNÉRALES"
        stats_header = ws['A3']
        stats_header.font = Font(size=14, bold=True, color="FFFFFF")
        stats_header.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws.merge_cells('A3:D3')
        
        stats_data = [
            ("Nombre de participants", total_participants),
            ("Nombre total de conditions", total_conditions),
            ("Conditions uniques", len(all_conditions)),
            ("Date d'export", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        ]
        
        for row, (label, value) in enumerate(stats_data, 4):
            label_cell = ws.cell(row=row, column=1, value=label)
            label_cell.font = Font(bold=True)
            ws.cell(row=row, column=2, value=str(value))
        
        # Conditions overview table
        conditions_start_row = len(stats_data) + 6
        ws.cell(row=conditions_start_row, column=1, value="📋 DÉTAIL DES CONDITIONS")
        conditions_header = ws.cell(row=conditions_start_row, column=1)
        conditions_header.font = Font(size=14, bold=True, color="FFFFFF")
        conditions_header.fill = PatternFill(start_color="E67E22", end_color="E67E22", fill_type="solid")
        ws.merge_cells(f'A{conditions_start_row}:J{conditions_start_row}')
        
        # Table headers
        headers = ["Participant", "Condition", "Direction", "Yeux", "Surface", "Répétition", "Description", "Normalisation", "Phases", "Features"]
        header_row = conditions_start_row + 1
        for col, header in enumerate(headers, 1):
            header_cell = ws.cell(row=header_row, column=col, value=header)
            header_cell.font = Font(bold=True, color="FFFFFF")
            header_cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            header_cell.alignment = Alignment(horizontal="center")
        
        # Add data rows
        current_row = header_row + 1
        for participant_key, participant_data in sorted(self.participant_data_store.items()):
            for condition_key, condition_data in sorted(participant_data.items()):
                participant_info = condition_data['participant_info']
                features = condition_data['features']
                
                # Participant ID
                ws.cell(row=current_row, column=1, value=participant_info.participant_id or "N/A")
                
                # Condition key
                ws.cell(row=current_row, column=2, value=condition_key)
                
                # Movement direction
                ws.cell(row=current_row, column=3, value=participant_info.movement_direction or "N/A")
                
                # Eye condition
                ws.cell(row=current_row, column=4, value=participant_info.eye_condition or "N/A")
                
                # Surface condition
                ws.cell(row=current_row, column=5, value=participant_info.surface_condition or "N/A")
                
                # Test repetition
                ws.cell(row=current_row, column=6, value=participant_info.test_repetition or "N/A")
                
                # Description (truncate if too long)
                description = participant_info.description or "N/A"
                if len(description) > 50:
                    description = description[:47] + "..."
                ws.cell(row=current_row, column=7, value=description)
                
                # Normalization
                norm_text = "Oui" if participant_info.normalize else "Non"
                ws.cell(row=current_row, column=8, value=norm_text)
                
                # Number of phases
                ws.cell(row=current_row, column=9, value=len(features))
                
                # Total features
                total_features = sum(len(phase_features) for phase_features in features.values())
                ws.cell(row=current_row, column=10, value=total_features)
                
                current_row += 1
        
        # Add borders to the conditions table
        table_end_row = current_row - 1
        self._add_table_borders(ws, header_row, 1, table_end_row, 10)
        
        # Adjust column widths
        column_widths = [15, 25, 12, 12, 12, 10, 20, 12, 10, 10]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width
    
    def _create_participant_summary_sheet(self, ws, participant_info: ParticipantInfo):
        """Create a comprehensive participant information summary sheet."""
        # Title
        ws['A1'] = "📊 INFORMATIONS PARTICIPANT"
        title_cell = ws['A1']
        title_cell.font = Font(size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="2F4F4F", end_color="2F4F4F", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center")
        ws.merge_cells('A1:D1')
        
        # Headers
        headers = ["Information", "Valeur", "Description", "Unité"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Participant data with descriptions
        participant_data = [
            ("ID", participant_info.participant_id or "Non spécifié", "Identifiant unique", "-"),
            ("Largeur Pied", participant_info.foot_width if participant_info.foot_width is not None else "Non spécifié", "Largeur pied dominant", "cm"),
            ("Longueur Pied", participant_info.foot_length if participant_info.foot_length is not None else "Non spécifié", "Longueur pied dominant", "cm"),
            ("Direction", participant_info.movement_direction or "Non spécifié", "Direction mouvement", "-"),
            ("Yeux", participant_info.eye_condition or "Non spécifié", "État des yeux", "-"),
            ("Surface", participant_info.surface_condition or "Non spécifié", "Type de surface", "-"),
            ("Répétition", participant_info.test_repetition or "Non spécifié", "Numéro de répétition du test", "-"),
            ("Description", participant_info.description or "Non spécifié", "Notes additionnelles", "-"),
            ("Date Export", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Date génération rapport", "-")
        ]
        
        for row, (label, value, description, unit) in enumerate(participant_data, 4):
            ws.cell(row=row, column=1, value=label).font = Font(bold=True)
            ws.cell(row=row, column=2, value=value)
            ws.cell(row=row, column=3, value=description)
            ws.cell(row=row, column=4, value=unit)
        
        # Add borders and adjust column widths
        self._add_table_borders(ws, 3, 1, len(participant_data) + 3, 4)
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 35
        ws.column_dimensions['D'].width = 10
    
    def _create_indicators_summary_sheet(self, ws):
        """Create a comprehensive indicator lines summary sheet."""
        # Title
        ws['A1'] = "📍 LIGNES INDICATRICES"
        title_cell = ws['A1']
        title_cell.font = Font(size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="2F4F4F", end_color="2F4F4F", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center")
        ws.merge_cells('A1:E1')
        
        # Headers
        headers = ["Indicateur", "Temps (s)", "Index", "Couleur", "Description"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Get indicator data from phase manager
        key_points = self.data_manager.config.key_points
        positions = self.phase_manager.get_positions()
        colors = self.data_manager.config.slider_colors
        
        # Descriptions for each indicator
        descriptions = {
            'Start': 'Début de l\'enregistrement',
            'BS_Start': 'Début du Base de Support',
            'BS_Peak': 'Pic du Base de Support',
            'Phase1_start': 'Début de la Phase 1',
            'Phase1_End': 'Fin de la Phase 1 (calculé automatiquement)',
            'Phase2_End': 'Fin de la Phase 2',
            'fin_BS_Peak': 'Fin du Pic BS',
            'start_quiet_fin': 'Début de la période finale calme',
            'End': 'Fin de l\'enregistrement'
        }
        
        # Add data for each indicator
        for row, (indicator, position) in enumerate(zip(key_points, positions), 4):
            index = self.data_manager.get_index_for_time(position)
            color = colors.get(indicator, '#333333')
            description = descriptions.get(indicator, 'Indicateur personnalisé')
            
            ws.cell(row=row, column=1, value=indicator).font = Font(bold=True)
            ws.cell(row=row, column=2, value=f"{position:.3f}")
            ws.cell(row=row, column=3, value=index)
            
            # Color cell with actual color
            color_cell = ws.cell(row=row, column=4, value=color)
            try:
                # Remove # from color code for openpyxl
                clean_color = color.replace('#', '') if color.startswith('#') else color
                color_cell.fill = PatternFill(start_color=clean_color, end_color=clean_color, fill_type="solid")
                color_cell.font = Font(color="FFFFFF" if color in ['#2c3e50', '#34495e'] else "000000")
            except:
                pass  # If color is invalid, just show the text
            
            ws.cell(row=row, column=5, value=description)
        
        # Add borders and adjust column widths
        self._add_table_borders(ws, 3, 1, len(key_points) + 3, 5)
        ws.column_dimensions['A'].width = 18
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 12
        ws.column_dimensions['E'].width = 35
    
    def _create_phases_summary_sheet(self, ws):
        """Create a comprehensive phases summary sheet."""
        # Title
        ws['A1'] = "⏱️ PHASES D'ANALYSE"
        title_cell = ws['A1']
        title_cell.font = Font(size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="2F4F4F", end_color="2F4F4F", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center")
        ws.merge_cells('A1:F1')
        
        # Headers
        headers = ["Phase", "Début (s)", "Fin (s)", "Durée (s)", "Idx Début", "Idx Fin"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="E67E22", end_color="E67E22", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Get phase boundaries
        boundaries = self.phase_manager.get_phase_boundaries()
        
        # Add data for each phase
        for row, (phase_name, start_time, end_time) in enumerate(boundaries, 4):
            duration = end_time - start_time
            start_index = self.data_manager.get_index_for_time(start_time)
            end_index = self.data_manager.get_index_for_time(end_time)
            
            ws.cell(row=row, column=1, value=phase_name).font = Font(bold=True)
            ws.cell(row=row, column=2, value=f"{start_time:.3f}")
            ws.cell(row=row, column=3, value=f"{end_time:.3f}")
            ws.cell(row=row, column=4, value=f"{duration:.3f}")
            ws.cell(row=row, column=5, value=start_index)
            ws.cell(row=row, column=6, value=end_index)
        
        # Add borders and adjust column widths
        self._add_table_borders(ws, 3, 1, len(boundaries) + 3, 6)
        for col in range(1, 7):
            ws.column_dimensions[get_column_letter(col)].width = 16
    
    def _sanitize_sheet_name(self, name: str) -> str:
        """Sanitize sheet name for Excel compatibility."""
        # Remove invalid characters and truncate to 31 characters
        invalid_chars = ['\\', '/', '*', '[', ']', ':', '?']
        for char in invalid_chars:
            name = name.replace(char, '_')
        return name[:31]
    
    def _create_phase_sheet(self, ws, phase_name: str):
        """Create a phase sheet with comprehensive feature tables organized by participants and conditions."""
        # Set sheet title
        ws['A1'] = f"📊 Phase: {phase_name}"
        title_cell = ws['A1']
        title_cell.font = Font(size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color="2F4F4F", end_color="2F4F4F", fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center")
        
        # Get all features for this phase
        phase_features = self._get_phase_features(phase_name)
        
        if not phase_features:
            ws.merge_cells('A1:F1')
            ws['A3'] = "Aucune donnée disponible pour cette phase"
            return
        
        # Get all participants and conditions
        all_participants = set()
        all_conditions = set()
        for participant_data in self.participant_data_store.values():
            for condition_key, condition_data in participant_data.items():
                if phase_name in condition_data['features']:
                    participant_id = condition_data['participant_info'].participant_id
                    all_participants.add(participant_id)
                    all_conditions.add(condition_key)
        
        all_participants = sorted(list(all_participants))
        all_conditions = sorted(list(all_conditions))
        
        # Calculate title merge range based on data width
        title_end_col = max(len(all_conditions) + 1, 6)
        ws.merge_cells(f'A1:{get_column_letter(title_end_col)}1')
        
        # Create master table with all features
        current_row = self._create_comprehensive_feature_table(
            ws, phase_name, phase_features, all_participants, all_conditions, 3
        )
    
    def _get_phase_features(self, phase_name: str) -> Dict[str, Any]:
        """Get all features for a specific phase across all participants."""
        phase_features = {}
        
        for participant_key, participant_data in self.participant_data_store.items():
            for condition_key, condition_data in participant_data.items():
                if phase_name in condition_data['features']:
                    phase_data = condition_data['features'][phase_name]
                    for feature_name, feature_value in phase_data.items():
                        if feature_name not in phase_features:
                            phase_features[feature_name] = {}
                        if participant_key not in phase_features[feature_name]:
                            phase_features[feature_name][participant_key] = {}
                        phase_features[feature_name][participant_key][condition_key] = feature_value
        
        return phase_features
    
    def _create_feature_table(self, ws, feature_name: str, phase_name: str, start_row: int) -> int:
        """Create a table for a specific feature."""
        # Feature title
        ws.cell(row=start_row, column=1, value=f"Feature: {feature_name}")
        feature_cell = ws.cell(row=start_row, column=1)
        feature_cell.font = Font(size=12, bold=True, color="FFFFFF")
        feature_cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        
        # Get data for this feature
        phase_features = self._get_phase_features(phase_name)
        if feature_name not in phase_features:
            return start_row + 1
        
        feature_data = phase_features[feature_name]
        
        # Get all unique conditions and participants
        all_conditions = set()
        all_participants = set()
        for participant_key, conditions in feature_data.items():
            all_participants.add(participant_key)
            all_conditions.update(conditions.keys())
        
        all_conditions = sorted(list(all_conditions))
        all_participants = sorted(list(all_participants))
        
        # Create header row
        header_row = start_row + 1
        ws.cell(row=header_row, column=1, value="Participant")
        header_cell = ws.cell(row=header_row, column=1)
        header_cell.font = Font(bold=True, color="FFFFFF")
        header_cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        header_cell.alignment = Alignment(horizontal="center")
        
        # Add condition headers
        for col_idx, condition in enumerate(all_conditions, 2):
            cell = ws.cell(row=header_row, column=col_idx, value=condition)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Add participant data
        current_row = header_row + 1
        for participant in all_participants:
            ws.cell(row=current_row, column=1, value=participant)
            participant_cell = ws.cell(row=current_row, column=1)
            participant_cell.font = Font(bold=True)
            participant_cell.fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
            
            for col_idx, condition in enumerate(all_conditions, 2):
                value = feature_data.get(participant, {}).get(condition, "N/A")
                cell = ws.cell(row=current_row, column=col_idx, value=value)
                
                # Format numeric values
                if isinstance(value, (int, float)) and value != "N/A":
                    cell.number_format = '0.000'
                    cell.alignment = Alignment(horizontal="right")
                else:
                    cell.alignment = Alignment(horizontal="center")
            
            current_row += 1
        
        # Add borders to the table
        self._add_table_borders(ws, start_row, 1, current_row - 1, len(all_conditions) + 1)
        
        # Auto-adjust column widths
        for col_idx in range(1, len(all_conditions) + 2):
            col_letter = get_column_letter(col_idx)
            ws.column_dimensions[col_letter].width = 15
        
        return current_row
    
    def _create_comprehensive_feature_table(self, ws, phase_name: str, phase_features: Dict, 
                                          all_participants: List[str], all_conditions: List[str], 
                                          start_row: int) -> int:
        """Create a comprehensive table with all features for a phase arranged horizontally (row-wise)."""
        current_row = start_row
        
        # Get all unique features across all participants and conditions
        all_feature_names = set()
        for participant_data in self.participant_data_store.values():
            for condition_data in participant_data.values():
                if phase_name in condition_data['features']:
                    all_feature_names.update(condition_data['features'][phase_name].keys())
        
        if not all_feature_names:
            return current_row
        
        # Separate AP and ML features
        ap_features = []
        ml_features = []
        other_features = []
        
        for feature_name in sorted(all_feature_names):
            if feature_name.lower().endswith('_ap') or '_AP' in feature_name:
                ap_features.append(feature_name)
            elif feature_name.lower().endswith('_ml') or '_ML' in feature_name:
                ml_features.append(feature_name)
            else:
                other_features.append(feature_name)
        
        # Create organized feature groups with headers
        feature_groups = []
        if ap_features:
            feature_groups.append(("📊 CARACTÉRISTIQUES AP (Antéro-Postérieur)", ap_features))
        if ml_features:
            feature_groups.append(("📊 CARACTÉRISTIQUES ML (Médio-Latéral)", ml_features))
        if other_features:
            feature_groups.append(("📊 AUTRES CARACTÉRISTIQUES", other_features))
        
        # Calculate layout: arrange tables horizontally with spacing and group headers
        table_width = len(all_conditions) + 1  # +1 for participant column
        spacing = 1  # One cell spacing between tables
        group_spacing = 3  # Extra spacing between feature groups
        
        # Create tables grouped by AP/ML
        max_table_height = 0
        current_col = 1
        
        for group_title, features in feature_groups:
            if not features:
                continue
                
            # Add group header
            group_header_cell = ws.cell(row=current_row, column=current_col, value=group_title)
            group_header_cell.font = Font(size=14, bold=True, color="FFFFFF")
            group_header_cell.fill = PatternFill(start_color="2F4F4F", end_color="2F4F4F", fill_type="solid")
            group_header_cell.alignment = Alignment(horizontal="center")
            
            # Calculate group header width (span across all tables in this group)
            group_width = len(features) * (table_width + spacing) - spacing
            group_end_col = current_col + group_width - 1
            if group_end_col > current_col:
                ws.merge_cells(f'{get_column_letter(current_col)}{current_row}:{get_column_letter(group_end_col)}{current_row}')
            
            # Move to next row for the actual feature tables
            feature_row = current_row + 1
            
            # Create tables for this group
            group_max_height = 0
            for feature_index, feature_name in enumerate(features):
                table_height = self._create_single_feature_table(
                    ws, feature_name, phase_name, all_participants, all_conditions, 
                    feature_row, current_col
                )
                group_max_height = max(group_max_height, table_height)
                current_col += table_width + spacing
            
            # Update overall max height (including group header)
            max_table_height = max(max_table_height, group_max_height + 1)
            
            # Add extra spacing between groups
            current_col += group_spacing
        
        # Return the row after all tables
        return current_row + max_table_height
    
    def _create_single_feature_table(self, ws, feature_name: str, phase_name: str, 
                                   all_participants: List[str], all_conditions: List[str],
                                   start_row: int, start_col: int) -> int:
        """Create a single feature table at specified position."""
        current_row = start_row
        
        # Feature title
        feature_title_cell = ws.cell(row=current_row, column=start_col, value=f"🔢 {feature_name}")
        feature_title_cell.font = Font(size=12, bold=True, color="FFFFFF")
        feature_title_cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        feature_title_cell.alignment = Alignment(horizontal="center")
        
        # Merge title across all columns
        title_end_col = start_col + len(all_conditions)
        ws.merge_cells(f'{get_column_letter(start_col)}{current_row}:{get_column_letter(title_end_col)}{current_row}')
        current_row += 1
        
        # Create header row
        header_cell = ws.cell(row=current_row, column=start_col, value="Participant")
        header_cell.font = Font(bold=True, color="FFFFFF")
        header_cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        header_cell.alignment = Alignment(horizontal="center")
        
        # Add condition headers
        for col_offset, condition in enumerate(all_conditions, 1):
            condition_cell = ws.cell(row=current_row, column=start_col + col_offset, value=condition)
            condition_cell.font = Font(bold=True, color="FFFFFF")
            condition_cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            condition_cell.alignment = Alignment(horizontal="center")
        
        current_row += 1
        table_start_row = current_row - 1  # For border calculation
        
        # Add participant data rows
        for participant_id in all_participants:
            participant_cell = ws.cell(row=current_row, column=start_col, value=participant_id)
            participant_cell.font = Font(bold=True)
            participant_cell.fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
            participant_cell.alignment = Alignment(horizontal="center")
            
            # Add data for each condition
            for col_offset, condition_key in enumerate(all_conditions, 1):
                # Find the value for this participant and condition
                value = "N/A"
                for participant_data in self.participant_data_store.values():
                    for stored_condition_key, condition_data in participant_data.items():
                        if (condition_data['participant_info'].participant_id == participant_id and 
                            stored_condition_key == condition_key and 
                            phase_name in condition_data['features'] and
                            feature_name in condition_data['features'][phase_name]):
                            value = condition_data['features'][phase_name][feature_name]
                            break
                
                data_cell = ws.cell(row=current_row, column=start_col + col_offset, value=value)
                
                # Format numeric values
                if isinstance(value, (int, float)) and value != "N/A":
                    data_cell.number_format = '0.000'
                    data_cell.alignment = Alignment(horizontal="right")
                else:
                    data_cell.alignment = Alignment(horizontal="center")
                    if value == "N/A":
                        data_cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
            
            current_row += 1
        
        # Add borders to the table
        table_end_row = current_row - 1
        table_end_col = start_col + len(all_conditions)
        self._add_table_borders(ws, table_start_row, start_col, table_end_row, table_end_col)
        
        # Auto-adjust column widths
        ws.column_dimensions[get_column_letter(start_col)].width = 15  # Participant column
        for col_offset in range(1, len(all_conditions) + 1):
            col_letter = get_column_letter(start_col + col_offset)
            ws.column_dimensions[col_letter].width = 14
        
        # Return the height of this table
        return current_row - start_row
    
    def _add_table_borders(self, ws, start_row: int, start_col: int, end_row: int, end_col: int):
        """Add professional borders to a specified table range in Excel worksheet."""
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for row in range(start_row, end_row + 1):
            for col in range(start_col, end_col + 1):
                ws.cell(row=row, column=col).border = thin_border

