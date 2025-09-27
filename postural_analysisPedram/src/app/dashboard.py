"""Main dashboard application."""

import os
import yaml
import dash

from ..core.config import DashboardConfig
from ..data.manager import DataManager
from ..analysis.phase_manager import PhaseLineManager
from ..analysis.feature_calculator import FeatureCalculator
from ..analysis.multi_condition import MultiConditionAnalyzer
from ..export.excel_exporter import AdvancedExcelExporter
from ..ui.dashboard_ui import DashboardUI


class ObjectOrientedDashboard:
    """
    Main dashboard class that orchestrates all components for postural analysis.
    
    This is the central class that brings together all dashboard components
    to create a complete postural analysis application. It manages the
    initialization, configuration, and coordination of all subsystems.
    
    Architecture:
    - Configuration management from YAML files
    - Data management for Excel file processing
    - Phase marker management for analysis segmentation
    - Feature calculation for postural metrics
    - UI management for user interaction
    - Dash application setup and callback coordination
    
    Key Features:
    - Automatic configuration loading with fallback defaults
    - Component integration and dependency management
    - Interactive phase line positioning with automatic adjustments
    - Feature calculation for each phase
    - Comprehensive Excel export with organized feature tables
    - Real-time updates and responsive user interface
    
    The dashboard provides a complete workflow from data upload through
    feature calculation to results export, all within an interactive
    web-based interface.
    
    Attributes:
        config (DashboardConfig): Application configuration
        data_manager (DataManager): Handles data loading and processing
        phase_manager (PhaseLineManager): Manages phase marker positioning
        feature_calculator (FeatureCalculator): Computes postural features
        ui (DashboardUI): Manages user interface components
        app (dash.Dash): The main Dash application instance
    
    Example:
        >>> dashboard = ObjectOrientedDashboard()
        >>> dashboard.run()  # Starts the web server
    """
    
    def __init__(self):
        """
        Initialize the dashboard with all required components.
        
        This constructor performs the complete setup sequence:
        1. Load configuration from YAML file
        2. Initialize all component classes with proper dependencies
        3. Create the Dash application
        4. Setup all callback functions for interactivity
        
        The initialization order is important as components have dependencies
        on each other (e.g., PhaseLineManager needs DataManager).
        """
        self.config = self._load_config()
        self.data_manager = DataManager(self.config)
        self.phase_manager = PhaseLineManager(self.config, self.data_manager)
        self.feature_calculator = FeatureCalculator(self.data_manager)
        self.excel_exporter = AdvancedExcelExporter(self.data_manager, self.phase_manager, self.feature_calculator)
        self.multi_condition_analyzer = MultiConditionAnalyzer()
        self.ui = DashboardUI(self.config)
        self.app = self._create_app()
        self._setup_callbacks()
    
    def _load_config(self) -> DashboardConfig:
        """
        Load configuration from YAML file with comprehensive error handling.
        
        This method attempts to load configuration from 'config/settings.yaml'
        relative to the current file. It provides detailed logging of the
        loading process and gracefully falls back to defaults if needed.
        
        Returns:
            DashboardConfig: A configuration object with either loaded values
                           from YAML or default values if loading fails.
        
        Configuration Loading Process:
            1. Locate settings.yaml in config subdirectory
            2. Parse YAML content and extract configuration sections
            3. Create DashboardConfig with loaded values
            4. Provide detailed logging of loaded settings
            5. Fall back to defaults if any step fails
        
        Error Handling:
            - FileNotFoundError: YAML file missing, use defaults
            - yaml.YAMLError: Invalid YAML syntax, use defaults
            - Other exceptions: Unexpected errors, use defaults
            - All errors are logged with appropriate messages
        
        Loaded Settings:
            - sampling_rate: Data sampling frequency in Hz
            - key_points: List of phase marker names
            - slider_colors: Color mapping for UI elements
            - server configuration: host, port, debug settings
        
        Example Configuration:
            ```yaml
            sampling_rate: 200
            dashboard:
              key_points: ['Start', 'End']
              slider_colors:
                Start: '#2c3e50'
                End: '#34495e'
              server:
                host: '127.0.0.1'
                port: 8052
                debug: false
            ```
        """
        # Look for config in the project root
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'settings.yaml')
        try:
            with open(config_path, 'r', encoding='utf-8') as file:
                config_data = yaml.safe_load(file)
            print(f"✅ Configuration chargée depuis: {config_path}")
            
            # Extract configuration with detailed logging
            sampling_rate = config_data.get('sampling_rate', 200)
            print(f"   📊 Sampling rate: {sampling_rate} Hz")
            
            dashboard_config = config_data.get('dashboard', {})
            key_points = dashboard_config.get('key_points')
            if key_points:
                print(f"   🎯 Key points loaded from config: {key_points}")
            else:
                print(f"   ⚠️  No key_points found in config, will use defaults")
            
            slider_colors = dashboard_config.get('slider_colors')
            if slider_colors:
                print(f"   🎨 Slider colors loaded from config: {list(slider_colors.keys())}")
            else:
                print(f"   ⚠️  No slider_colors found in config, will use defaults")
            
            server_config = dashboard_config.get('server', {})
            host = server_config.get('host', '127.0.0.1')
            port = server_config.get('port', 8052)
            debug = server_config.get('debug', False)
            print(f"   🌐 Server config: {host}:{port}, debug: {debug}")
            
            # Create config object with loaded values
            config = DashboardConfig(
                sampling_rate=sampling_rate,
                key_points=key_points,
                slider_colors=slider_colors,
                host=host,
                port=port,
                debug=debug
            )
            
            print(f"✅ Configuration object created successfully")
            return config
            
        except FileNotFoundError:
            print(f"⚠️  Fichier de configuration introuvable: {config_path}")
            print("   Utilisation des valeurs de configuration par défaut")
            return DashboardConfig()
        except yaml.YAMLError as e:
            print(f"❌ Erreur lors de l'analyse du fichier YAML: {e}")
            print("   Utilisation des valeurs de configuration par défaut")
            return DashboardConfig()
        except Exception as e:
            print(f"❌ Erreur inattendue lors du chargement de la configuration: {e}")
            print("   Utilisation des valeurs de configuration par défaut")
            return DashboardConfig()
    
    def _create_app(self) -> dash.Dash:
        """
        Create and configure the Dash application instance.
        
        This method initializes the core Dash application with proper
        configuration settings and assigns the UI layout.
        
        Returns:
            dash.Dash: Configured Dash application ready for callback setup
                      and server execution.
        
        Configuration:
            - suppress_callback_exceptions: Prevents errors during initial loading
              when components referenced in callbacks don't exist yet
            - Layout assignment: Uses the UI manager to create the complete layout
        
        Note:
            The app is created but not yet running. Call run() to start the server.
        """
        app = dash.Dash(__name__)
        app.config.suppress_callback_exceptions = True
        
        # Add custom CSS for smooth scrolling
        app.index_string = '''
        <!DOCTYPE html>
        <html>
            <head>
                {%metas%}
                <title>{%title%}</title>
                {%favicon%}
                {%css%}
                <style>
                    html {
                        scroll-behavior: smooth;
                    }
                    /* Notification animations */
                    .notification {
                        animation: slideIn 0.3s ease-out;
                        margin-bottom: 10px;
                    }
                    
                    @keyframes slideIn {
                        from {
                            transform: translateX(100%);
                            opacity: 0;
                        }
                        to {
                            transform: translateX(0);
                            opacity: 1;
                        }
                    }
                    
                    .notification.success {
                        background-color: #d4edda;
                        color: #155724;
                        border: 1px solid #c3e6cb;
                        padding: 12px;
                        border-radius: 4px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    }
                    
                    .notification.error {
                        background-color: #f8d7da;
                        color: #721c24;
                        border: 1px solid #f5c6cb;
                        padding: 12px;
                        border-radius: 4px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    }
                    
                    .notification.info {
                        background-color: #d1ecf1;
                        color: #0c5460;
                        border: 1px solid #bee5eb;
                        padding: 12px;
                        border-radius: 4px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    }
                </style>
            </head>
            <body>
                {%app_entry%}
                <footer>
                    {%config%}
                    {%scripts%}
                    {%renderer%}
                </footer>
            </body>
        </html>
        '''
        
        # Set the layout
        app.layout = self.ui.create_layout()
        
        return app
    
    def _setup_callbacks(self):
        """Setup all dashboard callbacks."""
        # Import and setup callbacks from separate module
        from .callbacks import setup_callbacks
        setup_callbacks(self)
    
    def run(self, debug: bool = None, host: str = None, port: int = None):
        """
        Run the dashboard server.
        
        Args:
            debug (bool, optional): Enable debug mode. Uses config default if None.
            host (str, optional): Server host. Uses config default if None.
            port (int, optional): Server port. Uses config default if None.
        """
        # Use provided values or fall back to config
        debug = debug if debug is not None else self.config.debug
        host = host if host is not None else self.config.host
        port = port if port is not None else self.config.port
        
        print(f"🚀 Starting dashboard server...")
        print(f"   📍 Host: {host}")
        print(f"   🔌 Port: {port}")
        print(f"   🐛 Debug: {debug}")
        print(f"   🌐 URL: http://{host}:{port}")
        print(f"   ⏹️  Press Ctrl+C to stop")
        
        try:
            self.app.run(
                debug=debug,
                host=host,
                port=port,
                dev_tools_ui=debug,
                dev_tools_props_check=debug
            )
        except KeyboardInterrupt:
            print(f"\n👋 Dashboard server stopped by user")
        except Exception as e:
            print(f"❌ Error starting server: {e}")
            raise
