"""Tests for export components."""

import pytest
import pandas as pd
import tempfile
import openpyxl
from io import BytesIO

from src.export.excel_exporter import AdvancedExcelExporter
from src.data.manager import DataManager
from src.data.models import ParticipantInfo
from src.analysis.phase_manager import PhaseLineManager
from src.analysis.feature_calculator import FeatureCalculator
from src.core.config import DashboardConfig


class TestAdvancedExcelExporter:
    """Test the AdvancedExcelExporter class."""
    
    def test_excel_exporter_initialization(self):
        """Test AdvancedExcelExporter initialization."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        assert exporter.data_manager == data_manager
        assert exporter.phase_manager == phase_manager
        assert exporter.feature_calculator == feature_calculator
    
    def test_participant_info_sheet_creation(self, sample_participant_info):
        """Test creation of participant information sheet."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        # Create a workbook
        workbook = openpyxl.Workbook()
        
        # Create participant info sheet
        exporter._create_participant_info_sheet(workbook, sample_participant_info)
        
        # Check that sheet was created
        assert "Participant_Info" in workbook.sheetnames
        
        sheet = workbook["Participant_Info"]
        
        # Check that basic information is present
        found_id = False
        found_foot_width = False
        found_foot_length = False
        
        for row in sheet.iter_rows(values_only=True):
            if row and len(row) >= 2:
                if "Participant ID" in str(row[0]):
                    assert str(row[1]) == "TEST001"
                    found_id = True
                elif "Foot Width" in str(row[0]):
                    assert float(row[1]) == 9.5
                    found_foot_width = True
                elif "Foot Length" in str(row[0]):
                    assert float(row[1]) == 25.0
                    found_foot_length = True
        
        assert found_id
        assert found_foot_width
        assert found_foot_length
    
    def test_phase_sheet_creation(self):
        """Test creation of individual phase sheets."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        # Create a workbook
        workbook = openpyxl.Workbook()
        
        # Mock phase features
        phase_features = {
            'Duration': 1.5,
            'Mean_AP': 0.123,
            'Mean_ML': 0.456,
            'SD_AP': 0.789,
            'SD_ML': 0.012
        }
        
        # Create phase sheet
        exporter._create_phase_sheet(workbook, "Phase1", phase_features)
        
        # Check that sheet was created
        assert "Phase1" in workbook.sheetnames
        
        sheet = workbook["Phase1"]
        
        # Check that features are present
        found_duration = False
        found_mean_ap = False
        
        for row in sheet.iter_rows(values_only=True):
            if row and len(row) >= 2:
                if "Duration" in str(row[0]):
                    assert float(row[1]) == 1.5
                    found_duration = True
                elif "Mean_AP" in str(row[0]):
                    assert float(row[1]) == 0.123
                    found_mean_ap = True
        
        assert found_duration
        assert found_mean_ap
    
    def test_summary_sheet_creation(self):
        """Test creation of summary sheet."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        # Create a workbook
        workbook = openpyxl.Workbook()
        
        # Mock summary data
        summary_df = pd.DataFrame({
            'Duration': [1.0, 1.5, 2.0],
            'Mean_AP': [0.1, 0.2, 0.3],
            'Mean_ML': [0.15, 0.25, 0.35]
        }, index=['Phase1', 'Phase2', 'Phase3'])
        
        # Create summary sheet
        exporter._create_summary_sheet(workbook, summary_df)
        
        # Check that sheet was created
        assert "Summary" in workbook.sheetnames
        
        sheet = workbook["Summary"]
        
        # Check that data is present (should have headers + data rows)
        data_rows = list(sheet.iter_rows(values_only=True))
        assert len(data_rows) >= 4  # Header + 3 phases
        
        # Check headers
        headers = data_rows[0]
        assert "Phase" in headers
        assert "Duration" in headers
        assert "Mean_AP" in headers
        assert "Mean_ML" in headers
    
    def test_full_excel_export(self, sample_data, sample_participant_info):
        """Test complete Excel export process."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        data_manager.data = sample_data
        data_manager._detect_columns()
        
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        # Set some mock features
        feature_calculator.phase_features = {
            'Phase1': {'Duration': 1.5, 'Mean_AP': 0.1, 'Mean_ML': 0.2},
            'Phase2': {'Duration': 2.0, 'Mean_AP': 0.3, 'Mean_ML': 0.4}
        }
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        # Test export
        success, filename, file_content = exporter.export_to_excel(
            sample_participant_info, 
            feature_calculator.phase_features
        )
        
        assert success is True
        assert isinstance(filename, str)
        assert filename.endswith('.xlsx')
        assert isinstance(file_content, bytes)
        assert len(file_content) > 0
        
        # Test that the Excel file can be opened
        workbook = openpyxl.load_workbook(BytesIO(file_content))
        
        # Check that expected sheets are present
        expected_sheets = ["Participant_Info", "Summary", "Phase1", "Phase2"]
        for sheet_name in expected_sheets:
            assert sheet_name in workbook.sheetnames
    
    def test_export_with_no_features(self, sample_participant_info):
        """Test export behavior when no features are available."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        # Test export with empty features
        success, filename, file_content = exporter.export_to_excel(
            sample_participant_info, 
            {}
        )
        
        assert success is False
        assert filename is None
        assert file_content is None
    
    def test_filename_generation(self, sample_participant_info):
        """Test Excel filename generation."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        filename = exporter._generate_filename(sample_participant_info)
        
        assert isinstance(filename, str)
        assert filename.endswith('.xlsx')
        assert "TEST001" in filename
        assert "advanced_features_export" in filename
        
        # Check that filename contains timestamp
        import re
        timestamp_pattern = r'\d{8}_\d{6}'
        assert re.search(timestamp_pattern, filename)
    
    def test_cell_formatting(self):
        """Test Excel cell formatting."""
        config = DashboardConfig()
        data_manager = DataManager(config)
        phase_manager = PhaseLineManager(config, data_manager)
        feature_calculator = FeatureCalculator(data_manager)
        
        exporter = AdvancedExcelExporter(data_manager, phase_manager, feature_calculator)
        
        # Create a workbook and test formatting
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        
        # Test header formatting
        sheet['A1'] = "Test Header"
        exporter._format_header_cell(sheet['A1'])
        
        assert sheet['A1'].font.bold is True
        assert sheet['A1'].fill.start_color.index != "00000000"  # Has background color
        
        # Test data formatting
        sheet['A2'] = 1.23456789
        exporter._format_data_cell(sheet['A2'])
        
        # Check that number format is applied
        assert sheet['A2'].number_format != "General"
