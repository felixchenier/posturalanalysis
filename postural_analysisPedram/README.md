# 📊 Postural Analysis Dashboard - Comprehensive Documentation

A sophisticated, object-oriented web-based dashboard for comprehensive postural analysis with multi-condition support, advanced feature calculation, and professional Excel export capabilities.

## 🌟 Overview

This postural analysis system provides a complete solution for analyzing Center of Pressure (CoP) data from postural stability assessments. Built with a modern object-oriented architecture, it offers real-time data visualization, interactive phase marker positioning, comprehensive feature extraction, and professional reporting capabilities.

### Key Capabilities
- **Real-time Data Processing**: Interactive Excel file upload with automatic column detection
- **Advanced Phase Analysis**: 9-point phase segmentation with automatic calculations
- **Comprehensive Feature Extraction**: 50+ postural stability metrics per phase
- **Multi-Condition Support**: Compare multiple experimental conditions per participant
- **Professional Reporting**: Advanced Excel export with organized multi-sheet reports
- **Responsive Web Interface**: Modern UI with French localization and smooth user experience

## 🏗️ System Architecture

### Object-Oriented Design

The system follows a modular, object-oriented architecture with clear separation of concerns:

```
ObjectOrientedDashboard (Main Orchestrator)
├── DashboardConfig (Configuration Management)
├── DataManager (Data Processing & Validation)
├── PhaseLineManager (Phase Boundary Management)
├── FeatureCalculator (Postural Metrics Computation)
├── AdvancedExcelExporter (Professional Report Generation)
├── MultiConditionAnalyzer (Multi-Condition Comparison)
└── DashboardUI (User Interface Components)
```

### Core Components

#### 1. **DataManager** (`src/data/manager.py`)
- **Purpose**: Handles Excel file loading, data validation, and preprocessing
- **Key Features**:
  - Automatic detection of AP (Anterior-Posterior) and ML (Medio-Lateral) columns
  - Data quality validation and error handling
  - Time series generation and indexing
  - Column mapping and data transformation
- **Methods**: `load_excel_from_contents()`, `get_data_trace()`, `get_y_range()`

#### 2. **PhaseLineManager** (`src/analysis/phase_manager.py`)
- **Purpose**: Manages the 9 postural phase boundaries and their positioning
- **Key Features**:
  - Interactive phase marker positioning
  - Automatic Phase1_End calculation (midpoint between Phase1_start and Phase2_End)
  - Real-time boundary updates and validation
  - Draggable markers with input field synchronization
- **Phase Definitions**:
  1. **Quiet_standing**: Start → BS_Start
  2. **BS** (Body Sway): BS_Start → BS_Peak
  3. **Leaning**: BS_Peak → Phase1_start
  4. **Phase1**: Phase1_start → Phase1_End (auto-calculated)
  5. **Phase2**: Phase1_End → Phase2_End
  6. **fin_BS**: Phase2_End → fin_BS_Peak
  7. **fin_leaning**: fin_BS_Peak → start_quiet_fin
  8. **fin_Quiet_standing**: start_quiet_fin → End

#### 3. **FeatureCalculator** (`src/analysis/feature_calculator.py`)
- **Purpose**: Computes comprehensive postural stability metrics
- **Feature Categories**:
  - **Time Domain**: Duration, mean values, standard deviations
  - **Amplitude Domain**: Range, maximum values, initial/final positions
  - **Velocity Domain**: Maximum velocities, path length, mean velocity
  - **Frequency Domain**: Zero-crossing frequencies for quiet standing
  - **Robust Statistics**: IQR, MAD, percentile ranges
  - **Area Metrics**: Sway area ellipses and confidence intervals
- **Normalization**: Optional foot-dimension normalization for inter-subject comparisons

#### 4. **AdvancedExcelExporter** (`src/export/excel_exporter.py`)
- **Purpose**: Generates professional multi-sheet Excel reports
- **Report Structure**:
  - **Participant Info Sheet**: Demographics and test conditions
  - **Phase-specific Sheets**: One sheet per phase with all computed features
  - **Summary Sheet**: Overview of all phases and key metrics
- **Professional Formatting**: Headers, borders, number formatting, and styling

#### 5. **DashboardUI** (`src/ui/dashboard_ui.py`)
- **Purpose**: Creates and manages all user interface components
- **Key Sections**:
  - File upload area with drag-and-drop functionality
  - Participant information form with validation
  - Interactive graph with draggable phase markers
  - Phase control panel with time inputs
  - Feature results display with professional tables
  - Multi-condition management interface

## 📁 Project Structure

```
postural_analysis/
├── src/                           # Main source code
│   ├── main.py                    # Application entry point
│   ├── core/                      # Core configuration
│   │   ├── config.py              # DashboardConfig class
│   │   └── __init__.py
│   ├── data/                      # Data management
│   │   ├── manager.py             # DataManager class
│   │   ├── models.py              # ParticipantInfo dataclass
│   │   └── __init__.py
│   ├── analysis/                  # Analysis components
│   │   ├── phase_manager.py       # PhaseLineManager class
│   │   ├── feature_calculator.py  # FeatureCalculator class
│   │   ├── multi_condition.py     # MultiConditionAnalyzer class
│   │   └── __init__.py
│   ├── export/                    # Export functionality
│   │   ├── excel_exporter.py      # AdvancedExcelExporter class
│   │   └── __init__.py
│   ├── ui/                        # User interface
│   │   ├── dashboard_ui.py        # DashboardUI class
│   │   └── __init__.py
│   ├── app/                       # Main application
│   │   ├── dashboard.py           # ObjectOrientedDashboard class
│   │   ├── callbacks.py           # Dash callbacks
│   │   └── __init__.py
│   ├── utils/                     # Utilities
│   │   ├── constants.py           # Application constants
│   │   └── __init__.py
│   └── feature_extraction.py      # Legacy feature extraction module
├── config/                        # Configuration files
│   └── settings.yaml              # Application settings
├── requirements.txt               # Python dependencies
├── README.md                      # This documentation
├── FEATURE_DEFINITIONS.md         # Detailed feature descriptions
├── CALCULATIONS_EXPLANATION.md    # Phase calculation explanations
├── INDICES_COMPARISON_GUIDE.md    # Analysis comparison guide
└── CONDITION_MANAGEMENT_GUIDE.md  # Condition management detailed guide
```

## 🚀 Installation & Setup

### Prerequisites
- **Python 3.8 or higher**
- **pip** (Python package installer)
- **Modern web browser** (Chrome, Firefox, Safari, Edge)

### Installation Steps

1. **Clone or Download the Project**:
   ```bash
   # If using git
   git clone <repository-url>
   cd postural_analysis
   
   # Or extract from zip file and navigate to the folder
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Installation**:
   ```bash
   python -c "import dash, plotly, pandas, numpy, yaml, openpyxl; print('✅ All dependencies installed successfully!')"
   ```

### Configuration

Edit `config/settings.yaml` to customize the application:

```yaml
# Data processing settings
sampling_rate: 200  # Hz - Data sampling frequency

dashboard:
  # Phase marker definitions
  key_points:
    - Start
    - BS_Start
    - BS_Peak
    - Phase1_start
    - Phase1_End      # Auto-calculated
    - Phase2_End
    - fin_BS_Peak
    - start_quiet_fin
    - End
  
  # Color scheme for phase markers
  slider_colors:
    Start: '#2c3e50'
    BS_Start: '#3498db'
    BS_Peak: '#e74c3c'
    Phase1_start: '#f39c12'
    Phase1_End: '#e67e22'
    Phase2_End: '#27ae60'
    fin_BS_Peak: '#8e44ad'
    start_quiet_fin: '#16a085'
    End: '#34495e'
  
  # Server configuration
  server:
    host: '127.0.0.1'    # Server address
    port: 8052           # Port number
    debug: false         # Debug mode (true for development)
```

## 🎯 Usage Guide

### Starting the Application

1. **Launch the Dashboard**:
   ```bash
   python src/main.py
   ```

2. **Access the Interface**:
   - Open your web browser
   - Navigate to: `http://127.0.0.1:8052`
   - The dashboard interface will load

### Step-by-Step Workflow

#### 1. **Data Upload**
- **Method 1**: Click "📁 Télécharger un Fichier Excel" and select your Excel file
- **Method 2**: Drag and drop your Excel file onto the upload area
- **Automatic Detection**: The system automatically detects:
  - Time column (Time, Temps, etc.)
  - AP column (AP, COP AP, Anterior-Posterior, etc.)
  - ML column (ML, COP ML, Medio-Lateral, etc.)
- **Validation**: Data quality checks and error reporting
- **Visualization**: Interactive graph appears showing your postural data

#### 2. **Participant Information**
Fill in the participant details form:
- **Participant ID**: Unique identifier (e.g., P001) - **Required**
- **Foot Width**: In centimeters (e.g., 9.5 cm) - **Required for normalization**
- **Foot Length**: In centimeters (e.g., 25.0 cm) - **Required for normalization**
- **Eye Condition**: Open or Closed - **Required**
- **Surface Condition**: Foam or Firm - **Required**
- **Normalization Option**: 
  - ✅ **Normalized** (recommended for comparisons between subjects)
  - ❌ **Raw values** (for individual analysis)
- **Edit Mode**: When editing existing conditions, a special "✏️ Confirmer les Modifications" button appears at the bottom of this form

#### 3. **Phase Marker Positioning**
- **Interactive Graph**: Drag the colored vertical lines on the graph
- **Control Panel**: Use the time input fields in the right panel
- **Automatic Calculation**: Phase1_End is automatically calculated as the midpoint
- **Real-time Updates**: All calculations update immediately when markers move
- **Validation**: Markers are constrained within data boundaries

#### 4. **Feature Calculation**
- **Calculate Button**: Click "🧮 Calculer les Caractéristiques"
- **Processing**: Comprehensive feature extraction for all phases
- **Results Display**: Professional table showing all calculated metrics
- **Feature Categories**: 50+ features across multiple domains

#### 5. **Multi-Condition Analysis**
- **Save Calculations**: Click "💾 Sauvegarder les Calculs"
- **Data Validation**: System validates all required fields before saving:
  - Participant ID (required)
  - Foot width and length (required for normalization)
  - Eye condition (Open/Closed)
  - Surface condition (Foam/Firm)
- **Add Conditions**: Upload additional Excel files for different conditions
- **Comparison**: Compare multiple conditions for the same participant
- **Management**: View, edit, and delete saved conditions with intuitive interface

#### 6. **Export Results**
- **Excel Export**: Click "📊 Exporter Excel"
- **Multi-Sheet Report**: Professional Excel file with:
  - Participant information sheet
  - Individual phase analysis sheets
  - Summary and comparison tables
- **Download**: Automatic file download to your computer

### Advanced Features

#### Multi-File Upload
- Upload files from both the top and bottom upload areas
- Automatic scroll to top when uploading from bottom
- Seamless integration with existing analysis

#### Phase Boundary Management
- **Smart Positioning**: Automatic adjustment of dependent markers
- **Validation**: Prevents invalid marker positions
- **Visual Feedback**: Color-coded markers and status indicators

#### Condition Management System
- **Data Validation**: Comprehensive validation before saving conditions
- **Edit Functionality**: 
  - Click ✏️ button to edit saved conditions
  - Form auto-fills with existing data
  - Edit confirmation button appears in participant form
  - Auto-scroll to form for seamless editing experience
- **Delete Functionality**: Remove unwanted conditions with 🗑️ button
- **Smart UI Updates**: Real-time updates to saved conditions list

#### Professional Reporting
- **Standardized Format**: Consistent with research publication standards
- **Complete Documentation**: All parameters and settings included
- **Quality Assurance**: Data validation and error checking

## 🔧 Feature Extraction System

### Comprehensive Metrics

The system computes over 50 features per phase, organized into categories:

#### **Time Domain Features**
- **Duration**: Total time span of the phase
- **Mean_AP/ML**: Average position in each direction
- **SD_AP/ML**: Standard deviation (variability measure)
- **Amplitude_AP/ML**: Total range of movement
- **Initial/Final positions**: Starting and ending positions

#### **Velocity Domain Features**
- **MaxVelocity_AP/ML**: Peak instantaneous velocities
- **PathLength_2D**: Total 2D distance traveled
- **MeanVelocity_2D**: Average movement speed

#### **Frequency Domain Features**
- **QuietStanding_Frequency_AP/ML**: Oscillation frequencies
- **Zero-crossing analysis**: Movement pattern characterization

#### **Robust Statistical Features**
- **IQR_AP/ML**: Interquartile ranges (robust variability)
- **MAD_AP/ML**: Median Absolute Deviation
- **Range95_AP/ML**: 95% percentile ranges

#### **Area-Related Features**
- **SwayArea_Ellipse**: Standard ellipse area
- **SwayArea_Ellipse95**: 95% confidence ellipse area

### Normalization Options

When **normalization is enabled**:
- **AP features**: Divided by foot length → Results in % of foot length
- **ML features**: Divided by foot width → Results in % of foot width
- **Temporal features**: Remain unchanged
- **Benefit**: Enables meaningful comparisons between subjects

## 🔬 Clinical Applications

### Research Applications
- **Postural Control Studies**: Quantitative assessment of balance strategies
- **Intervention Evaluation**: Before/after treatment comparisons
- **Population Studies**: Cross-sectional and longitudinal analyses
- **Protocol Validation**: Standardized measurement approaches

### Clinical Assessment
- **Balance Disorders**: Objective quantification of postural deficits
- **Rehabilitation Monitoring**: Progress tracking over time
- **Fall Risk Assessment**: Stability metric evaluation
- **Treatment Planning**: Evidence-based intervention design

### Data Quality Assurance
- **Automated Validation**: Data quality checks and error detection
- **Standardized Processing**: Consistent analysis across sessions
- **Professional Reporting**: Publication-ready results
- **Audit Trail**: Complete documentation of analysis parameters

## 🛠️ Technical Specifications

### System Requirements
- **Operating System**: Windows, macOS, or Linux
- **Python Version**: 3.8 or higher
- **Memory**: Minimum 4GB RAM (8GB recommended)
- **Storage**: 500MB free space
- **Network**: Internet connection for initial package installation

### Dependencies
```python
# Core web framework
dash>=2.14.0
plotly>=5.17.0

# Data processing
pandas>=2.0.0
numpy>=1.24.0
scipy>=1.10.0

# File handling
openpyxl>=3.1.0
pyyaml>=6.0

# Optional enhancements
scikit-learn>=1.3.0
```

### Performance Characteristics
- **File Size**: Handles Excel files up to 100MB
- **Data Points**: Processes up to 1 million data points
- **Response Time**: Sub-second feature calculation
- **Concurrent Users**: Supports multiple simultaneous analyses
- **Browser Compatibility**: All modern browsers supported

## 🐛 Troubleshooting

### Common Issues & Solutions

#### **1. Import Errors**
```
Error: ModuleNotFoundError: No module named 'feature_extraction'
```
**Solution**: Ensure the `feature_extraction.py` module is in the project directory or Python path.

#### **2. Configuration Issues**
```
Warning: Configuration file not found, using defaults
```
**Solution**: Verify `config/settings.yaml` exists and has proper YAML syntax.

#### **3. Port Conflicts**
```
Error: Address already in use
```
**Solution**: 
- Change port in `config/settings.yaml`
- Or specify different port: `python src/main.py --port 8053`

#### **4. Excel File Problems**
```
Error: Could not detect AP/ML columns
```
**Solution**: 
- Ensure Excel file contains time series data
- Check column names include keywords like "AP", "ML", "Time"
- Verify data is in proper numerical format

#### **5. Feature Calculation Errors**
```
Error: No features calculated
```
**Solution**:
- Verify all phase markers are positioned
- Check that data exists in all defined phases
- Ensure participant information is complete

#### **6. Validation Errors**
```
Error: Les champs suivants sont requis: [field names]
```
**Solution**:
- Fill in all required participant information fields
- Participant ID cannot be empty
- Foot dimensions are required for normalization
- Eye and surface conditions must be selected

#### **7. Condition Management Issues**
```
Warning: Condition déjà sauvegardée avec les mêmes paramètres
```
**Solution**:
- Check if identical condition already exists
- Modify parameters or use edit functionality
- Delete duplicate conditions if needed

### Debug Mode

Enable debug mode for detailed error information:
```yaml
# In config/settings.yaml
dashboard:
  server:
    debug: true
```

### Getting Help

1. **Check Console Output**: Detailed error messages and processing information
2. **Verify Dependencies**: Ensure all packages are correctly installed
3. **Data Format**: Confirm Excel file structure and column names
4. **Browser Console**: Check for JavaScript errors (F12 → Console)

## 📊 Data Format Requirements

### Excel File Structure

Your Excel file should contain:
- **Time Column**: Sequential time values (seconds)
- **AP Column**: Anterior-Posterior CoP data (millimeters)
- **ML Column**: Medio-Lateral CoP data (millimeters)

#### Accepted Column Names:
- **Time**: Time, Temps, time, t, Time(s), Temps(s)
- **AP**: AP, COP AP, Anterior-Posterior, COP_AP, AP(mm)
- **ML**: ML, COP ML, Medio-Lateral, COP_ML, ML(mm)

#### Example Data Format:
```
Time(s)  | COP AP(mm) | COP ML(mm)
---------|------------|------------
0.000    | -2.45      | 1.23
0.005    | -2.41      | 1.28
0.010    | -2.38      | 1.31
...      | ...        | ...
```

### Data Quality Requirements
- **Sampling Rate**: Typically 100-1000 Hz
- **Duration**: Minimum 10 seconds recommended
- **Missing Values**: System handles NaN values gracefully
- **Outliers**: Robust statistical methods minimize outlier impact

## 🔄 Version History & Updates

### Version 2.1 (Current - Enhanced Condition Management)
- ✅ **Advanced Condition Management**: Full CRUD operations for saved conditions
- ✅ **Data Validation System**: Comprehensive validation before saving
- ✅ **Edit Functionality**: In-place editing with seamless UX
- ✅ **Delete Operations**: Safe removal of unwanted conditions
- ✅ **Smart UI Updates**: Real-time interface updates
- ✅ **Enhanced User Experience**: Auto-scroll and intuitive workflows

### Version 2.0 (Object-Oriented Architecture)
- ✅ **Complete Architectural Refactoring**: Modular, maintainable design
- ✅ **Enhanced User Interface**: Modern, responsive web interface
- ✅ **Advanced Feature Extraction**: 50+ postural stability metrics
- ✅ **Multi-Condition Support**: Compare multiple experimental conditions
- ✅ **Professional Excel Export**: Multi-sheet reports with formatting
- ✅ **Improved Error Handling**: Comprehensive validation and user feedback
- ✅ **Configuration Management**: YAML-based settings with fallback defaults
- ✅ **Real-time Updates**: Instant feedback on all interactions
- ✅ **Scroll-to-Top Feature**: Smooth navigation after file uploads

### Version 1.0 (Legacy - Monolithic)
- ✅ **Basic Functionality**: Single-file implementation
- ✅ **Simple Analysis**: Basic postural metrics
- ✅ **Excel Export**: Simple data export capabilities

### Planned Enhancements
- 🔄 **Statistical Analysis Module**: Built-in statistical comparisons
- 🔄 **Batch Processing**: Multiple file processing capabilities
- 🔄 **Advanced Visualizations**: Additional chart types and analysis views
- 🔄 **Database Integration**: Data persistence and historical analysis
- 🔄 **API Development**: Programmatic access to analysis functions

## 👥 Contributing

### Development Setup
1. **Fork the Repository**: Create your own copy
2. **Create Feature Branch**: `git checkout -b feature/new-feature`
3. **Follow Architecture**: Maintain object-oriented design patterns
4. **Add Documentation**: Update relevant documentation files
5. **Test Thoroughly**: Verify all functionality works correctly
6. **Submit Pull Request**: Detailed description of changes

### Code Standards
- **PEP 8 Compliance**: Follow Python style guidelines
- **Type Hints**: Use type annotations where possible
- **Documentation**: Comprehensive docstrings for all classes/methods
- **Error Handling**: Graceful error handling with user feedback
- **Testing**: Unit tests for new functionality (when applicable)

### Architecture Guidelines
- **Single Responsibility**: Each class has one clear purpose
- **Dependency Injection**: Pass dependencies through constructors
- **Configuration-Driven**: Use config files for customizable behavior
- **Separation of Concerns**: UI, logic, and data layers are distinct

## 📄 License & Citation

### Research Use
This software is developed for research purposes in postural analysis and biomechanics. When using this software in research publications, please cite appropriately.

### Academic Context
Developed as part of postural analysis research at UQAM (Université du Québec à Montréal) for advancing quantitative assessment methods in postural control studies.

## 🎯 Support & Contact

### Technical Support
- **Documentation**: Comprehensive guides available in project files
- **Error Reporting**: Check console output for detailed error messages
- **Community**: Contribute to project development and improvements

### Research Collaboration
- **Academic Partnerships**: Open to collaborative research projects
- **Feature Requests**: Suggestions for clinical and research applications
- **Validation Studies**: Contribute to software validation and testing

---

## 🎉 Quick Start Summary

1. **Install**: `pip install -r requirements.txt`
2. **Run**: `python src/main.py`
3. **Access**: `http://127.0.0.1:8052`
4. **Upload**: Drag Excel file with Time, AP, ML columns
5. **Configure**: Set participant info and phase markers
6. **Calculate**: Click calculate button for comprehensive analysis
7. **Export**: Professional Excel report with all results

**Happy Analyzing! 🎯📊**

---

*This documentation provides comprehensive coverage of the Postural Analysis Dashboard system. For additional technical details, see the accompanying documentation files:*

- **FEATURE_DEFINITIONS.md**: Detailed descriptions of all calculated features
- **CALCULATIONS_EXPLANATION.md**: Phase calculation methodologies  
- **INDICES_COMPARISON_GUIDE.md**: Analysis and comparison guidelines
- **CONDITION_MANAGEMENT_GUIDE.md**: Complete guide to condition management features