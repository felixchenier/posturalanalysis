"""Dashboard user interface components."""

from typing import List
from dash import html, dcc
import pandas as pd

from ..core.config import DashboardConfig
from ..data.manager import DataManager
from ..data.models import ParticipantInfo
from ..analysis.phase_manager import PhaseLineManager
from ..analysis.feature_calculator import FeatureCalculator


class DashboardUI:
    """
    Manages the dashboard user interface components and layout.
    
    This class is responsible for creating and managing all visual elements
    of the postural analysis dashboard. It provides methods for generating
    the main layout, interactive controls, data visualization components,
    and results display elements.
    
    Key Features:
    - Main dashboard layout with file upload area
    - Interactive graph display with phase markers
    - Phase marker control panels with editable inputs
    - Feature calculation results tables
    - Export functionality interfaces
    - Responsive design with proper styling
    
    The UI is built using Dash/Plotly components and provides a complete
    interface for postural data analysis workflow from data upload to
    feature export.
    
    Attributes:
        config (DashboardConfig): Configuration containing UI settings
                                 like colors, key points, and styling options.
    
    Example:
        >>> ui = DashboardUI(config)
        >>> layout = ui.create_layout()
        >>> cards = ui.create_line_panel_cards(data_manager, phase_manager)
    """
    
    def __init__(self, config: DashboardConfig):
        """
        Initialize the DashboardUI with configuration.
        
        Args:
            config (DashboardConfig): Configuration containing UI settings
                                     such as key points, colors, and layout options.
        """
        self.config = config
    
    def create_layout(self) -> html.Div:
        """
        Create the main dashboard layout structure.
        
        This method constructs the complete dashboard layout including:
        - Header with title
        - File upload section with drag-and-drop functionality
        - Participant information input section
        - Main content area with graph and control panel
        - Hidden data stores for state management
        
        The layout uses a two-column design with the main graph on the left
        (70% width) and control panels on the right (28% width).
        
        Returns:
            html.Div: The complete dashboard layout as a Dash HTML component
                     ready to be assigned to an app.layout.
        
        Layout Structure:
            - Title header (centered)
            - File upload area (full width, styled drop zone)
            - Participant information section (full width, form layout)
            - Hidden data stores for state tracking
            - Main content area:
              - Left: Interactive graph (70% width)
              - Right: Control panel with phase inputs and results (28% width)
        
        Styling:
            - Professional color scheme with consistent spacing
            - Responsive design elements
            - Proper margins and padding for readability
            - Rounded corners and borders for modern appearance
        """
        return html.Div([
            html.H1("📊 Tableau de Bord Orienté Objet", style={'textAlign': 'center', 'color': '#2c3e50'}),
            
            # Notification area for important messages
            html.Div(id='notification-area', children=[], style={
                'position': 'fixed',
                'top': '20px',
                'right': '20px',
                'zIndex': '9999',
                'maxWidth': '400px'
            }),
            
            # File upload section
            html.Div([
                html.H3("📁 Télécharger un Fichier Excel"),
                dcc.Upload(
                    id='upload-data',
                    children=html.Div(['Glisser et Déposer ou ', html.A('Sélectionner des Fichiers')]),
                    style={
                        'width': '100%', 'height': '60px', 'lineHeight': '60px',
                        'borderWidth': '1px', 'borderStyle': 'dashed', 'borderRadius': '5px',
                        'textAlign': 'center', 'margin': '10px'
                    }
                ),
                html.Div(id='upload-status')
            ], style={'margin': '20px', 'padding': '20px', 'border': '1px solid #ddd', 'borderRadius': '10px'}),
            
            # Participant information section
            html.Div([
                html.H3("👤 Informations du Participant", style={'color': '#2c3e50', 'marginBottom': '20px'}),
                
                html.Div([
                    # First row: ID and foot dimensions
                    html.Div([
                        html.Div([
                            html.Label("ID Participant:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block'}),
                            dcc.Input(
                                id='participant-id',
                                type='text',
                                placeholder='Ex: P001',
                                style={
                                    'width': '100%',
                                    'padding': '8px',
                                    'border': '1px solid #ddd',
                                    'borderRadius': '4px',
                                    'fontSize': '14px'
                                }
                            )
                        ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                        
                        html.Div([
                            html.Label("Largeur du Pied (cm):", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block'}),
                            dcc.Input(
                                id='foot-width',
                                type='number',
                                placeholder='Ex: 9.5',
                                min=0,
                                step=0.1,
                                style={
                                    'width': '100%',
                                    'padding': '8px',
                                    'border': '1px solid #ddd',
                                    'borderRadius': '4px',
                                    'fontSize': '14px'
                                }
                            )
                        ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                        
                        html.Div([
                            html.Label("Longueur du Pied (cm):", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block'}),
                            dcc.Input(
                                id='foot-length',
                                type='number',
                                placeholder='Ex: 25.0',
                                min=0,
                                step=0.1,
                                style={
                                    'width': '100%',
                                    'padding': '8px',
                                    'border': '1px solid #ddd',
                                    'borderRadius': '4px',
                                    'fontSize': '14px'
                                }
                            )
                        ], style={'width': '30%', 'display': 'inline-block'})
                    ], style={'marginBottom': '20px'}),
                    
                    # Second row: All three conditions side by side
                    html.Div([
                        html.Div([
                            html.Label("Direction:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block', 'fontSize': '13px'}),
                            dcc.Dropdown(
                                id='movement-direction',
                                options=[
                                    {'label': '⬆️ Avant', 'value': 'Forward'},
                                    {'label': '⬇️ Arrière', 'value': 'Backward'},
                                    {'label': '⬅️ Gauche', 'value': 'Left'},
                                    {'label': '➡️ Droite', 'value': 'Right'},
                                    {'label': '🔄 Autre', 'value': 'Other'}
                                ],
                                placeholder='Direction',
                                style={'fontSize': '13px'}
                            )
                        ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                        
                        html.Div([
                            html.Label("Yeux:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block', 'fontSize': '13px'}),
                            dcc.Dropdown(
                                id='eye-condition',
                                options=[
                                    {'label': '👁️ Ouverts', 'value': 'Ouverts'},
                                    {'label': '🙈 Fermés', 'value': 'Fermés'},
                                    {'label': '🔄 Autre', 'value': 'Other'}
                                ],
                                placeholder='Yeux',
                                style={'fontSize': '13px'}
                            )
                        ], style={'width': '30%', 'display': 'inline-block', 'marginRight': '3%'}),
                        
                        html.Div([
                            html.Label("Surface:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block', 'fontSize': '13px'}),
                            dcc.Dropdown(
                                id='surface-condition',
                                options=[
                                    {'label': '🟫 Mousse', 'value': 'Foam'},
                                    {'label': '🪨 Ferme', 'value': 'Firm'},
                                    {'label': '🔄 Autre', 'value': 'Other'}
                                ],
                                placeholder='Surface',
                                style={'fontSize': '13px'}
                            )
                        ], style={'width': '30%', 'display': 'inline-block'})
                    ], style={'marginBottom': '20px'}),
                    
                    # Fourth row: Test repetition
                    html.Div([
                        html.Div([
                            html.Label("Répétition du Test:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block', 'fontSize': '13px'}),
                            dcc.Dropdown(
                                id='test-repetition',
                                options=[
                                    {'label': '🔢 T1', 'value': 't1'},
                                    {'label': '🔢 T2', 'value': 't2'},
                                    {'label': '🔢 T3', 'value': 't3'},
                                    {'label': '🔢 T4', 'value': 't4'},
                                    {'label': '🔢 T5', 'value': 't5'},
                                    {'label': '🔄 Autre', 'value': 'Other'}
                                ],
                                placeholder='Répétition',
                                style={'fontSize': '13px'}
                            )
                        ], style={'width': '45%', 'display': 'inline-block', 'marginRight': '5%'})
                    ], style={'marginBottom': '20px'}),
                    
                    # Fifth row: Description
                    html.Div([
                        html.Div([
                            html.Label("Description:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block', 'fontSize': '13px'}),
                            dcc.Textarea(
                                id='test-description',
                                placeholder='Notes ou commentaires additionnels...',
                                style={
                                    'width': '100%', 
                                    'height': '60px', 
                                    'fontSize': '13px',
                                    'resize': 'vertical',
                                    'fontFamily': 'Arial, sans-serif'
                                }
                            )
                        ], style={'width': '100%'})
                    ], style={'marginBottom': '20px'}),
                    
                    # Sixth row: Normalization option
                    html.Div([
                        html.Div([
                            html.Label("Normalisation des Caractéristiques:", style={'fontWeight': 'bold', 'marginBottom': '5px', 'display': 'block'}),
                            dcc.RadioItems(
                                id='normalization-option',
                                options=[
                                    {'label': '📏 Normaliser par la taille du pied (recommandé pour comparaisons)', 'value': True},
                                    {'label': '📊 Valeurs brutes en mm/cm (pour analyse individuelle)', 'value': False}
                                ],
                                value=True,  # Default to normalized
                                style={'fontSize': '13px'},
                                labelStyle={'display': 'block', 'marginBottom': '8px'}
                            ),
                            html.Div([
                                html.P("ℹ️ La normalisation calcule les caractéristiques spatiales en pourcentage de la base de support (%BoS), "
                                      "permettant des comparaisons entre individus selon les standards de recherche.", 
                                      style={'fontSize': '11px', 'color': '#666', 'fontStyle': 'italic', 'marginTop': '5px'})
                            ])
                        ], style={'width': '100%'})
                    ], style={'marginTop': '15px'}),
                    
                    # Edit confirmation button (only visible during editing)
                    html.Div([
                        html.Button(
                            "✏️ Confirmer les Modifications",
                            id='confirm-edit-btn',
                            style={
                                'width': '100%',
                                'padding': '12px',
                                'backgroundColor': '#f39c12',
                                'color': 'white',
                                'border': 'none',
                                'borderRadius': '8px',
                                'fontSize': '16px',
                                'fontWeight': 'bold',
                                'marginTop': '20px',
                                'cursor': 'pointer',
                                'display': 'none'  # Hidden by default
                            }
                        )
                    ], id='edit-button-container')
                ])
            ], style={
                'margin': '20px',
                'padding': '20px',
                'border': '1px solid #ddd',
                'borderRadius': '10px',
                'backgroundColor': '#f8f9fa'
            }),
            
            # Hidden store to track data loading
            dcc.Store(id='data-loaded', data=False),
            # Hidden store for participant information
            dcc.Store(id='participant-info', data={}),
            # Hidden store for accumulated analyses
            dcc.Store(id='accumulated-analyses', data={}),
            # Hidden store for saved calculations 
            dcc.Store(id='saved-conditions', data=[]),
            # Hidden store for editing mode
            dcc.Store(id='editing-condition-index', data=-1),  # -1 means not editing
            # Hidden store for scroll trigger
            dcc.Store(id='scroll-trigger', data={}),
            # Hidden store for normalization lock
            dcc.Store(id='normalization-lock', data=None),
            # Hidden div for dummy output
            html.Div(id='dummy-output', style={'display': 'none'}),
            # Confirmation dialog
            dcc.ConfirmDialog(
                id='reset-confirm-dialog',
                message='⚠️ Êtes-vous sûr de vouloir réinitialiser toutes les données? '
                       'Assurez-vous d\'avoir téléchargé vos résultats avant de continuer. '
                       'Cette action est irréversible!'
            ),
            # Download component for automatic file download
            dcc.Download(id='download-excel'),
            
            # Notification area for export status
            html.Div(id='export-status-notification', style={'margin': '10px 0'}),
            
            # Main content area - Graph and side panel
            html.Div([
                # Left side: Graph only (75% width)
                html.Div([
                    dcc.Graph(id='main-graph', style={'height': '600px'})
                ], style={
                    'width': '75%', 
                    'display': 'inline-block', 
                    'verticalAlign': 'top',
                    'backgroundColor': 'white',
                    'borderRadius': '8px',
                    'padding': '10px',
                    'border': '1px solid #ddd'
                }),
                
                # Right side: Line information panel (23% width)
                html.Div([
                    html.H4("📍 Informations des Lignes", 
                           style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '15px'}),
                    html.Div(id='line-panel')
                ], style={
                    'width': '23%', 
                    'display': 'inline-block', 
                    'verticalAlign': 'top',
                    'marginLeft': '2%', 
                    'backgroundColor': '#f8f9fa', 
                    'borderRadius': '8px',
                    'padding': '15px', 
                    'minHeight': '600px',
                    'border': '2px solid #3498db'
                })
            ], style={'margin': '20px', 'display': 'flex', 'flexWrap': 'nowrap'}),
            
            # Calculate features section (full width below graph)
            html.Div([
                html.Div([
                    html.Button(
                        "🧮 Calculer les Caractéristiques",
                        id='calculate-features-btn',
                        style={
                            'width': '300px',
                            'padding': '12px',
                            'backgroundColor': '#27ae60',
                            'color': 'white',
                            'border': 'none',
                            'borderRadius': '8px',
                            'fontSize': '16px',
                            'fontWeight': 'bold',
                            'cursor': 'pointer',
                            'display': 'block',
                            'margin': '0 auto'
                        }
                    )
                ], style={'textAlign': 'center', 'marginBottom': '20px'}),
                
                # Features results
                html.Div([
                    html.H4("📊 Résultats des Caractéristiques", 
                           style={'textAlign': 'center', 'marginBottom': '20px', 'color': '#2c3e50'}),
                    html.Div(id='features-results')
                ], style={
                    'backgroundColor': '#f8f9fa', 
                    'borderRadius': '10px',
                    'padding': '20px',
                    'border': '1px solid #ddd'
                })
            ], style={'margin': '20px'}),
        ])
    
    def create_line_panel_cards(self, data_manager: DataManager, phase_manager: PhaseLineManager) -> List[html.Div]:
        """
        Create interactive panel cards with editable time inputs for phase markers.
        
        This method generates a series of cards, one for each phase marker,
        containing editable time inputs and status information. Each card
        displays the marker's current position, allows time adjustment,
        and shows the corresponding data index.
        
        Args:
            data_manager (DataManager): Data manager for accessing time range
                                      and converting times to indices.
            phase_manager (PhaseLineManager): Phase manager for accessing
                                            current marker positions.
        
        Returns:
            List[html.Div]: List of card components, one for each phase marker.
                          Each card contains time input, status display,
                          and visual indicators.
        
        Card Features:
            - Color-coded indicators matching phase marker colors
            - Editable time inputs with validation (min/max range)
            - Current data index display
            - Auto-adjustment indicators for dependent markers
            - Disabled state for automatically calculated positions
            - Professional styling with borders and spacing
        
        Special Handling:
            - Phase1_End is marked as auto-adjusted and disabled
            - Input validation ensures values stay within data range
            - Visual feedback for auto-calculated vs. user-controlled markers
        
        Example:
            >>> cards = ui.create_line_panel_cards(data_manager, phase_manager)
            >>> panel_content = html.Div(cards)
        """
        cards = []
        time_min, time_max = data_manager.time_range
        
        for label in self.config.key_points:
            pos = phase_manager._positions.get(label, 0.0)
            color = self.config.slider_colors.get(label, '#333')
            idx = data_manager.get_index_for_time(pos)
            
            # Check if this is Phase1_End (auto-adjusted)
            is_auto_adjusted = label == 'Phase1_End'
            
            cards.append(html.Div([
                html.Div([
                    html.Div(style={
                        'width': '15px', 'height': '15px', 'backgroundColor': color,
                        'borderRadius': '50%', 'display': 'inline-block', 'marginRight': '8px'
                    }),
                    html.Span(label, style={'fontWeight': 'bold', 'fontSize': '12px'}),
                    # Add auto-adjusted indicator
                    html.Span(" (Auto)", style={'fontSize': '10px', 'color': '#e67e22', 'fontStyle': 'italic'}) if is_auto_adjusted else None
                ]),
                html.Div([
                    html.Label("Temps (s):", style={'fontSize': '10px', 'color': '#666', 'marginBottom': '2px'}),
                    dcc.Input(
                        id={'type': 'time-input', 'index': label},
                        type='number',
                        value=f"{pos:.3f}",
                        step=0.001,
                        min=time_min,
                        max=time_max,
                        placeholder="Temps",
                        disabled=is_auto_adjusted,  # Disable if auto-adjusted
                        style={
                            'width': '80px',
                            'padding': '4px',
                            'border': f'1px solid {color}',
                            'borderRadius': '3px',
                            'fontSize': '11px',
                            'textAlign': 'center',
                            'marginBottom': '4px',
                            'backgroundColor': '#f8f9fa' if is_auto_adjusted else 'white',  # Gray background if disabled
                            'cursor': 'not-allowed' if is_auto_adjusted else 'text'
                        }
                    ),
                    html.Br(),
                    html.Span(f"📍 Index: {idx}", style={'fontSize': '10px', 'color': '#666'}),
                    # Add explanation for auto-adjusted field
                    html.Br(),
                    html.Span("(Calculé automatiquement)", style={'fontSize': '9px', 'color': '#e67e22'}) if is_auto_adjusted else None
                ])
            ], style={
                'border': f'1px solid {color}', 'borderRadius': '5px',
                'padding': '10px', 'margin': '8px 0', 'backgroundColor': 'white'
            }))
        
        return cards
    
    def create_features_results(self, feature_calculator: FeatureCalculator) -> html.Div:
        """
        Create a formatted display for computed feature results.
        
        This method generates a comprehensive table display of all calculated
        features organized by phase. It includes proper formatting, error
        handling, and export functionality.
        
        Args:
            feature_calculator (FeatureCalculator): Calculator containing
                                                   computed features to display.
        
        Returns:
            html.Div: A formatted display component containing either:
                     - A complete results table with export button
                     - A message indicating no features are available
                     - An error message if computation failed
        
        Display Features:
            - Organized table with phases as rows and features as columns
            - Proper numeric formatting (3 decimal places)
            - Professional table styling with borders and headers
            - Export to Excel button for data download
            - Responsive design for different screen sizes
            - Error handling for missing or invalid data
        
        Table Structure:
            - Header row with feature names
            - Data rows for each phase
            - Styled cells with consistent formatting
            - Proper handling of NaN and error values
        
        Error States:
            - No features calculated: Displays informative message
            - Computation errors: Shows error details
            - Empty results: Provides user guidance
        
        Example:
            >>> results_display = ui.create_features_results(feature_calculator)
            >>> app_layout.children.append(results_display)
        """
        if not feature_calculator.get_phase_features():
            return html.Div("Aucune caractéristique calculée", style={'textAlign': 'center', 'color': '#666'})
        
        # Get summary table
        df = feature_calculator.get_summary_table()
        
        if df.empty:
            return html.Div("Erreur lors du calcul des caractéristiques", style={'textAlign': 'center', 'color': '#e74c3c'})
        
        # Create table
        table_rows = []
        
        # Header
        header_cells = [html.Th("Phase", style={'padding': '8px', 'border': '1px solid #ddd', 'backgroundColor': '#f2f2f2'})]
        for col in df.columns:
            header_cells.append(html.Th(col, style={'padding': '8px', 'border': '1px solid #ddd', 'backgroundColor': '#f2f2f2'}))
        table_rows.append(html.Tr(header_cells))
        
        # Data rows
        for phase_name, row_data in df.iterrows():
            cells = [html.Td(phase_name, style={'padding': '8px', 'border': '1px solid #ddd'})]
            for col in df.columns:
                value = row_data[col]
                if pd.isna(value):
                    cell_content = "-"
                elif isinstance(value, (int, float)):
                    cell_content = f"{value:.3f}"
                else:
                    cell_content = str(value)
                
                cells.append(html.Td(cell_content, style={'padding': '8px', 'border': '1px solid #ddd'}))
            table_rows.append(html.Tr(cells))
        
        return html.Div([
            # Summary of results
            html.H5("📋 Résumé des Calculs", style={'textAlign': 'center', 'marginBottom': '15px', 'color': '#2c3e50'}),
            html.Table(table_rows, style={'width': '100%', 'borderCollapse': 'collapse', 'fontSize': '11px'}),
            
            # Save calculation button
            html.Div([
                html.Button(
                    "💾 Sauvegarder les Calculs",
                    id='save-calculation-btn',
                    style={
                        'width': '100%',
                        'padding': '12px',
                        'backgroundColor': '#3498db',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '8px',
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'marginTop': '15px',
                        'cursor': 'pointer'
                    }
                )
            ]),
            
            # Multi-condition management section
            html.Div(id='multi-condition-management', children=[], style={'marginTop': '20px'})
        ])
    
    def create_multi_condition_section(self, participant_data: dict = None, saved_analyses: list = None) -> html.Div:
        """Create the comprehensive multi-condition analysis section."""
        if not participant_data and not saved_analyses:
            return html.Div()  # Don't show section if no data
            
        return html.Div([
            html.H3("📊 Analyse Multi-Conditions", 
                   style={'color': '#2c3e50', 'marginBottom': '20px', 'textAlign': 'center'}),
            
            # Participant Information Table
            html.Div([
                html.H4("👤 Informations du Participant", 
                       style={'color': '#e67e22', 'marginBottom': '15px'}),
                
                # Create participant info table
                self.create_participant_table(participant_data or {}),
                
                # Upload new file button
                html.Div([
                    html.H5("📁 Ajouter une Nouvelle Condition", 
                           style={'color': '#3498db', 'marginTop': '20px', 'marginBottom': '10px'}),
                    dcc.Upload(
                        id='upload-new-condition',
                        children=html.Div([
                            '🔄 Cliquez pour uploader un nouveau fichier Excel',
                            html.Br(),
                            html.Small('ou glissez-déposez ici', style={'color': '#666'})
                        ]),
                        style={
                            'width': '100%',
                            'height': '80px',
                            'lineHeight': '80px',
                            'borderWidth': '2px',
                            'borderStyle': 'dashed',
                            'borderRadius': '10px',
                            'borderColor': '#3498db',
                            'textAlign': 'center',
                            'backgroundColor': '#ecf0f1',
                            'cursor': 'pointer',
                            'fontSize': '14px',
                            'color': '#2c3e50'
                        },
                        multiple=False
                    )
                ])
            ], style={
                'backgroundColor': '#f8f9fa',
                'padding': '20px',
                'borderRadius': '10px',
                'border': '1px solid #ddd',
                'marginBottom': '20px'
            }),
            
            # Saved Analyses Section
            html.Div([
                html.H4("📚 Conditions Sauvegardées", 
                       style={'color': '#8e44ad', 'marginBottom': '15px'}),
                html.Div(id='saved-conditions-list', 
                        children=self.create_saved_conditions_list(saved_analyses or []))
            ], style={
                'backgroundColor': '#f0f8ff',
                'padding': '20px',
                'borderRadius': '10px',
                'border': '1px solid #ddd'
            })
        ], style={
            'padding': '20px',
            'backgroundColor': 'white',
            'borderRadius': '15px',
            'border': '2px solid #3498db',
            'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'
        })
    
    def create_participant_table(self, participant_data: dict) -> html.Div:
        """Create a formatted table for participant information."""
        if not participant_data:
            return html.Div("Aucune information de participant disponible", 
                          style={'color': '#666', 'fontStyle': 'italic'})
        
        rows = []
        for key, value in participant_data.items():
            if value is not None and value != "":
                # Format key names for display
                display_key = {
                    'participant_id': 'ID Participant',
                    'foot_width': 'Largeur du Pied (cm)',
                    'foot_length': 'Longueur du Pied (cm)',
                    'movement_direction': 'Direction de Mouvement',
                    'eye_condition': 'Condition des Yeux',
                    'surface_condition': 'Condition de Surface'
                }.get(key, key.title())
                
                rows.append(html.Tr([
                    html.Td(display_key, style={
                        'padding': '8px 12px',
                        'backgroundColor': '#f2f2f2',
                        'fontWeight': 'bold',
                        'border': '1px solid #ddd'
                    }),
                    html.Td(str(value), style={
                        'padding': '8px 12px',
                        'border': '1px solid #ddd'
                    })
                ]))
        
        if not rows:
            return html.Div("Informations incomplètes", style={'color': '#e74c3c'})
        
        return html.Table(rows, style={
            'width': '100%',
            'borderCollapse': 'collapse',
            'fontSize': '14px'
        })
    
    def create_saved_conditions_list(self, saved_analyses: list) -> html.Div:
        """Create a list of saved analysis conditions for display."""
        if not saved_analyses:
            return html.Div([
                html.P("Aucune condition sauvegardée", 
                      style={'color': '#666', 'fontStyle': 'italic', 'textAlign': 'center'}),
                html.P("Utilisez le bouton '💾 Sauvegarder les Calculs' pour sauvegarder votre première condition", 
                      style={'color': '#3498db', 'fontSize': '12px', 'textAlign': 'center'})
            ])
        
        condition_cards = []
        for i, analysis in enumerate(saved_analyses, 1):
            # Get participant data
            participant_data = analysis.get('participant_data', {})
            participant_id = participant_data.get('participant_id', 'ID inconnu')
            movement_direction = participant_data.get('movement_direction', 'Direction inconnue')
            eye_condition = participant_data.get('eye_condition', 'Yeux inconnus')
            surface_condition = participant_data.get('surface_condition', 'Surface inconnue')
            normalize = participant_data.get('normalize', False)
            foot_width = participant_data.get('foot_width', 'N/A')
            foot_length = participant_data.get('foot_length', 'N/A')
            
            condition_cards.append(html.Div([
                html.Div([
                    # Header with title and action buttons
                    html.Div([
                        html.H6(f"Condition {i}", style={'color': '#2c3e50', 'marginBottom': '5px', 'fontSize': '14px', 'flex': '1'}),
                        html.Div([
                            html.Button(
                                "✏️",
                                id={'type': 'edit-condition-btn', 'index': i-1},  # Use 0-based index
                                style={
                                    'background': '#f39c12',
                                    'color': 'white',
                                    'border': 'none',
                                    'borderRadius': '50%',
                                    'width': '25px',
                                    'height': '25px',
                                    'fontSize': '12px',
                                    'cursor': 'pointer',
                                    'marginRight': '5px'
                                },
                                title="Modifier cette condition"
                            ),
                            html.Button(
                                "🗑️",
                                id={'type': 'delete-condition-btn', 'index': i-1},  # Use 0-based index
                                style={
                                    'background': '#e74c3c',
                                    'color': 'white',
                                    'border': 'none',
                                    'borderRadius': '50%',
                                    'width': '25px',
                                    'height': '25px',
                                    'fontSize': '12px',
                                    'cursor': 'pointer'
                                },
                                title="Supprimer cette condition"
                            )
                        ])
                    ], style={'display': 'flex', 'alignItems': 'center', 'justifyContent': 'space-between'}),
                    html.Div([
                        html.Span(f"👤 {participant_id}", style={'fontSize': '11px', 'marginRight': '10px', 'color': '#e67e22'}),
                        html.Span(f"🧭 {movement_direction}", style={'fontSize': '11px', 'marginRight': '10px', 'color': '#f39c12'}),
                        html.Span(f"👁️ {eye_condition}", style={'fontSize': '11px', 'marginRight': '10px', 'color': '#9b59b6'}),
                        html.Span(f"🟫 {surface_condition}", style={'fontSize': '11px', 'marginRight': '10px', 'color': '#8e44ad'}),
                        html.Span(f"📏 {'Normalisé' if normalize else 'Brut'}", style={'fontSize': '11px', 'marginRight': '10px', 'color': '#27ae60'}),
                        html.Span(f"⏰ {analysis.get('timestamp', 'Unknown')}", style={'fontSize': '10px', 'color': '#666'})
                    ]),
                    html.Div([
                        html.Span(f"🦶 Pied: {foot_length}×{foot_width}cm", style={'fontSize': '10px', 'color': '#666', 'fontStyle': 'italic'})
                    ], style={'marginTop': '3px'})
                ])
            ], style={
                'backgroundColor': 'white',
                'padding': '8px 12px',
                'margin': '5px 0',
                'borderRadius': '5px',
                'border': '1px solid #ddd',
                'borderLeft': '4px solid #3498db'
            }))
        
        return html.Div(condition_cards)
    
    def create_multi_condition_management(self, saved_analyses: list = None) -> html.Div:
        """Create the multi-condition management section that appears after saving calculations."""
        if not saved_analyses:
            return html.Div()
            
        return html.Div([
            # Saved conditions table
            html.Div([
                html.H4("📚 Conditions Sauvegardées", 
                       style={'color': '#8e44ad', 'marginBottom': '15px', 'textAlign': 'center'}),
                self.create_saved_conditions_list(saved_analyses)
            ], style={
                'backgroundColor': '#f0f8ff',
                'padding': '20px',
                'borderRadius': '10px',
                'border': '1px solid #ddd',
                'marginBottom': '20px'
            }),
            
            # Upload and export buttons
            html.Div([
                # Upload new file button (small)
                html.Div([
                    dcc.Upload(
                        id='upload-new-condition',
                        children=html.Button([
                            "📁 Nouveau Fichier"
                        ],
                        style={
                            'padding': '8px 16px',
                            'backgroundColor': '#17a2b8',
                            'color': 'white',
                            'border': 'none',
                            'borderRadius': '5px',
                            'fontSize': '14px',
                            'cursor': 'pointer',
                            'marginRight': '10px'
                        }),
                        style={
                            'display': 'inline-block',
                            'width': 'auto',
                            'height': 'auto',
                            'lineHeight': 'normal',
                            'border': 'none'
                        },
                        multiple=False
                    )
                ], style={'display': 'inline-block'}),
                
                # Export to Excel button
                html.Div([
                    html.Button([
                        html.I(className="fas fa-save", style={'marginRight': '8px'}),
                        "💾 Exporter Excel"
                    ],
                    id='export-excel-advanced-btn',
                    style={
                        'padding': '8px 16px',
                        'backgroundColor': '#27ae60',
                        'color': 'white',
                        'border': 'none',
                        'borderRadius': '5px',
                        'fontSize': '14px',
                        'cursor': 'pointer'
                    })
                ], style={'display': 'inline-block'}),
                
                # Reset button
                html.Div([
                    html.Button(
                        "🔄 Réinitialiser Tout",
                        id='reset-all-btn',
                        style={
                            'padding': '8px 16px',
                            'backgroundColor': '#dc3545',
                            'color': 'white',
                            'border': 'none',
                            'borderRadius': '5px',
                            'fontSize': '14px',
                            'cursor': 'pointer',
                            'marginLeft': '10px'
                        }
                    )
                ], style={'display': 'inline-block'}),
                
                # Export status
                html.Div(id='export-status', style={'marginTop': '10px'})
            ], style={'textAlign': 'center'})
        ])
