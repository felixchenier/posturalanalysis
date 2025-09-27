"""Dashboard callbacks for interactivity."""

import datetime
import json
import os
import threading
import tempfile
import subprocess
from typing import Any, List, Tuple, Dict, Optional

import dash
from dash import Input, Output, State, ALL, no_update, callback_context, html
import plotly.graph_objs as go
import pandas as pd

# Import for file dialog
try:
    import tkinter as tk
    from tkinter import filedialog
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False

from ..data.models import ParticipantInfo


def save_excel_to_downloads(filename: str, file_content: bytes) -> Tuple[bool, str]:
    """
    Save Excel file to Downloads folder and open file explorer.
    Fallback method when tkinter dialog doesn't work.
    
    Args:
        filename (str): Default filename
        file_content (bytes): Excel file content
        
    Returns:
        Tuple[bool, str]: (success, message)
    """
    try:
        # Get Downloads folder path
        import os
        downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
        
        # Ensure unique filename
        base_name, ext = os.path.splitext(filename)
        counter = 1
        save_path = os.path.join(downloads_path, filename)
        
        while os.path.exists(save_path):
            new_filename = f"{base_name}_{counter}{ext}"
            save_path = os.path.join(downloads_path, new_filename)
            counter += 1
        
        # Save the file
        with open(save_path, 'wb') as f:
            f.write(file_content)
        
        # Open file explorer to the Downloads folder
        try:
            if os.name == 'nt':  # Windows
                subprocess.Popen(['explorer', '/select,', save_path])
            elif os.name == 'posix':  # macOS/Linux
                if os.uname().sysname == 'Darwin':  # macOS
                    subprocess.Popen(['open', '-R', save_path])
                else:  # Linux
                    subprocess.Popen(['xdg-open', downloads_path])
        except:
            pass  # If opening explorer fails, that's ok
        
        return True, f"✅ Fichier sauvegardé dans Downloads: {os.path.basename(save_path)}"
        
    except Exception as e:
        return False, f"❌ Erreur lors de la sauvegarde: {str(e)}"


def save_excel_with_dialog_threaded(filename: str, file_content: bytes) -> Tuple[bool, str]:
    """
    Save Excel file with file dialog in a separate thread to avoid blocking.
    
    Args:
        filename (str): Default filename
        file_content (bytes): Excel file content
        
    Returns:
        Tuple[bool, str]: (success, message)
    """
    if not TKINTER_AVAILABLE:
        print("❌ tkinter not available, using Downloads fallback")
        return save_excel_to_downloads(filename, file_content)
    
    print(f"💾 Save request received for: {filename}")
    
    # Use threading to run dialog without blocking
    result_container = {'save_path': None, 'error': None, 'completed': False}
    
    def run_dialog_thread():
        """Run the file dialog in a separate thread"""
        try:
            # Create root window and hide it
            root = tk.Tk()
            root.withdraw()
            
            # Make sure the window appears on top
            root.lift()
            root.attributes('-topmost', True)
            root.after_idle(root.attributes, '-topmost', False)
            
            # Set default extension and file types
            file_extension = os.path.splitext(filename)[1]
            filetypes = [
                ('Excel files', '*.xlsx'),
                ('All files', '*.*')
            ]
            
            print(f"🔍 Opening file dialog for: {filename}")
            
            # Open save dialog
            save_path = filedialog.asksaveasfilename(
                title="Sauvegarder le fichier Excel",
                defaultextension=file_extension,
                filetypes=filetypes,
                initialfile=filename,
                parent=root
            )
            
            result_container['save_path'] = save_path
            result_container['completed'] = True
            
            # Destroy the root window
            root.destroy()
            
        except Exception as e:
            result_container['error'] = str(e)
            result_container['completed'] = True
    
    try:
        # Start the dialog in a separate thread
        dialog_thread = threading.Thread(target=run_dialog_thread, daemon=True)
        dialog_thread.start()
        
        # Wait for completion with timeout
        timeout_seconds = 30  # 30 second timeout
        dialog_thread.join(timeout=timeout_seconds)
        
        if dialog_thread.is_alive():
            print(f"⏰ Dialog timeout after {timeout_seconds} seconds, using Downloads fallback")
            return save_excel_to_downloads(filename, file_content)
        
        # Check for errors
        if result_container['error']:
            print(f"❌ Dialog error: {result_container['error']}")
            return save_excel_to_downloads(filename, file_content)
        
        save_path = result_container.get('save_path')
        
        if save_path:
            # Save the file
            with open(save_path, 'wb') as f:
                f.write(file_content)
            print(f"✅ File saved successfully to: {save_path}")
            return True, f"✅ Fichier sauvegardé: {save_path}"
        else:
            print("⚠️ User cancelled the dialog, using Downloads fallback")
            return save_excel_to_downloads(filename, file_content)
            
    except Exception as e:
        print(f"❌ Threading error: {e}")
        return save_excel_to_downloads(filename, file_content)


def save_excel_with_dialog(filename: str, file_content: bytes) -> Tuple[bool, str]:
    """
    Save Excel file using Windows Save Dialog.
    Uses a simple approach that should work without blocking.
    
    Args:
        filename (str): Default filename
        file_content (bytes): Excel file content
        
    Returns:
        Tuple[bool, str]: (success, message)
    """
    print(f"💾 Save request received for: {filename}")
    
    if not TKINTER_AVAILABLE:
        print("❌ tkinter not available, using Downloads fallback")
        return save_excel_to_downloads(filename, file_content)
    
    try:
        print(f"🔍 Opening Windows Save Dialog for: {filename}")
        
        # Create root window
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        root.wm_attributes('-topmost', True)  # Make sure it's on top
        
        # Set file types
        filetypes = [
            ('Excel files', '*.xlsx'),
            ('All files', '*.*')
        ]
        
        # Open save dialog - this will block but that's what user wants
        save_path = filedialog.asksaveasfilename(
            title="Sauvegarder le fichier Excel",
            defaultextension=".xlsx",
            filetypes=filetypes,
            initialfile=filename,
            parent=root
        )
        
        # Clean up
        root.destroy()
        
        if save_path:
            # Save the file
            with open(save_path, 'wb') as f:
                f.write(file_content)
            print(f"✅ File saved successfully to: {save_path}")
            return True, f"✅ Fichier sauvegardé: {save_path}"
        else:
            print("⚠️ User cancelled the save dialog")
            return False, "⚠️ Sauvegarde annulée par l'utilisateur"
            
    except Exception as e:
        print(f"❌ Dialog error: {e}")
        print("🔄 Falling back to Downloads folder...")
        return save_excel_to_downloads(filename, file_content)


def setup_callbacks(dashboard):
    """Setup all dashboard callbacks.
    
    Args:
        dashboard: The ObjectOrientedDashboard instance
    """
    
    @dashboard.app.callback(
        [Output('upload-status', 'children'),
         Output('data-loaded', 'data'),
         Output('main-graph', 'figure')],
        [Input('upload-data', 'contents')],
        [State('upload-data', 'filename')]
    )
    def handle_file_upload(contents, filename):
        """Handle Excel file upload and create initial graph."""
        if contents is None:
            return "", False, go.Figure()
        
        # Load data
        success = dashboard.data_manager.load_excel_from_contents(contents)
        
        if success:
            # Update phase manager with new data range
            dashboard.phase_manager._update_default_positions()
            
            # Create initial graph
            fig = go.Figure()
            
            # Add phase lines first (behind data)
            phase_lines = dashboard.phase_manager.get_vertical_lines()
            for line in phase_lines:
                fig.add_trace(line)
            
            # Add data traces on top
            if dashboard.data_manager.ap_column:
                ap_trace = dashboard.data_manager.get_data_trace(dashboard.data_manager.ap_column)
                if ap_trace:
                    fig.add_trace(ap_trace)
            
            if dashboard.data_manager.ml_column:
                ml_trace = dashboard.data_manager.get_data_trace(dashboard.data_manager.ml_column)
                if ml_trace:
                    fig.add_trace(ml_trace)
            
            # Get data range for proper axis scaling
            y_min, y_max = dashboard.data_manager.get_y_range()
            
            # Update layout WITHOUT shapes first to test
            fig.update_layout(
                title=f"Données Posturales - {filename}",
                xaxis_title="Temps (s)",
                yaxis_title="Déplacement",
                hovermode='x unified',
                # Force y-axis range to show data properly
                yaxis=dict(
                    range=[y_min, y_max],
                    autorange=False
                ),
                # Ensure proper scaling
                autosize=True,
                height=600,
                showlegend=True  # Make sure legend is visible
            )
            
            # Add draggable shapes back
            shapes = dashboard.phase_manager.get_shapes()
            fig.update_layout(shapes=shapes)
            print(f"🔍 Figure has {len(fig.data)} traces after adding data")
            
            status = f"✅ Fichier '{filename}' chargé avec succès!"
            return status, True, fig
        else:
            return f"❌ Erreur lors du chargement de '{filename}'", False, go.Figure()
    
    @dashboard.app.callback(
        Output('line-panel', 'children'),
        [Input('data-loaded', 'data')]
    )
    def update_line_panel(data_loaded):
        """Update the line panel with interactive controls."""
        if not data_loaded:
            return "Veuillez d'abord charger un fichier Excel."
        
        return dashboard.ui.create_line_panel_cards(dashboard.data_manager, dashboard.phase_manager)
    
    @dashboard.app.callback(
        [Output('main-graph', 'figure', allow_duplicate=True),
         Output('line-panel', 'children', allow_duplicate=True)],
        [Input({'type': 'time-input', 'index': ALL}, 'value')],
        [State('main-graph', 'figure'),
         State('data-loaded', 'data')],
        prevent_initial_call=True
    )
    def update_from_time_inputs(time_values, current_figure, data_loaded):
        """Update graph when time inputs change."""
        if not data_loaded or not time_values:
            return no_update, no_update
        
        # Update positions
        success = dashboard.phase_manager.update_positions_from_inputs(time_values)
        
        if success:
            # Update figure
            fig = go.Figure(current_figure)
            
            # Update shapes
            shapes = dashboard.phase_manager.get_shapes()
            fig.update_layout(shapes=shapes)
            
            # Update line panel
            panel = dashboard.ui.create_line_panel_cards(dashboard.data_manager, dashboard.phase_manager)
            
            return fig, panel
        
        return no_update, no_update
    
    @dashboard.app.callback(
        [Output('main-graph', 'figure', allow_duplicate=True),
         Output('line-panel', 'children', allow_duplicate=True)],
        [Input('main-graph', 'relayoutData')],
        [State('data-loaded', 'data')],
        prevent_initial_call=True
    )
    def update_from_graph_drag(relayout_data, data_loaded):
        """Update positions when shapes are dragged on graph."""
        if not data_loaded or not relayout_data:
            return no_update, no_update
        
        # Update positions from drag
        success = dashboard.phase_manager.update_positions_from_drag(relayout_data)
        
        if success:
            # Create new figure with updated positions
            fig = go.Figure()
            
            # Add phase lines first (behind data)
            phase_lines = dashboard.phase_manager.get_vertical_lines()
            for line in phase_lines:
                fig.add_trace(line)
            
            # Add data traces on top
            if dashboard.data_manager.ap_column:
                ap_trace = dashboard.data_manager.get_data_trace(dashboard.data_manager.ap_column)
                if ap_trace:
                    fig.add_trace(ap_trace)
            
            if dashboard.data_manager.ml_column:
                ml_trace = dashboard.data_manager.get_data_trace(dashboard.data_manager.ml_column)
                if ml_trace:
                    fig.add_trace(ml_trace)
            
            # Get data range for proper axis scaling
            y_min, y_max = dashboard.data_manager.get_y_range()
            
            fig.update_layout(
                title="Données Posturales",
                xaxis_title="Temps (s)",
                yaxis_title="Déplacement",
                hovermode='x unified',
                # Force y-axis range to show data properly
                yaxis=dict(
                    range=[y_min, y_max],
                    autorange=False
                ),
                # Ensure proper scaling
                autosize=True,
                height=600,
                showlegend=True
            )
            
            # Add updated shapes back
            shapes = dashboard.phase_manager.get_shapes()
            fig.update_layout(shapes=shapes)
            print(f"🔍 Drag callback: Figure has {len(fig.data)} traces")
            
            # Update line panel
            panel = dashboard.ui.create_line_panel_cards(dashboard.data_manager, dashboard.phase_manager)
            
            return fig, panel
        
        return no_update, no_update
    
    @dashboard.app.callback(
        Output('features-results', 'children'),
        [Input('calculate-features-btn', 'n_clicks')],
        [State('participant-id', 'value'),
         State('foot-width', 'value'),
         State('foot-length', 'value'),
         State('movement-direction', 'value'),
         State('eye-condition', 'value'),
         State('surface-condition', 'value'),
         State('test-repetition', 'value'),
         State('test-description', 'value'),
         State('normalization-option', 'value'),
         State('data-loaded', 'data')],
        prevent_initial_call=True
    )
    def calculate_features(n_clicks, participant_id, foot_width, foot_length, 
                          movement_direction, eye_condition, surface_condition, test_repetition, description, normalize, data_loaded):
        """Calculate features when button is clicked."""
        if not n_clicks or not data_loaded:
            return no_update
        
        # Create participant info
        participant_info = ParticipantInfo(
            participant_id=participant_id or "",
            foot_width=foot_width,
            foot_length=foot_length,
            movement_direction=movement_direction,
            eye_condition=eye_condition,
            surface_condition=surface_condition,
            test_repetition=test_repetition,
            description=description,
            normalize=normalize or False
        )
        
        # Set normalization in feature calculator
        dashboard.feature_calculator.set_normalization(
            normalized=normalize or False,
            foot_length=foot_length,
            foot_width=foot_width
        )
        
        # Get phase boundaries
        boundaries = dashboard.phase_manager.get_phase_boundaries()
        
        # Calculate features
        features = dashboard.feature_calculator.calculate_all_phase_features(boundaries)
        
        if features:
            return dashboard.ui.create_features_results(dashboard.feature_calculator)
        else:
            return "❌ Erreur lors du calcul des caractéristiques"
    
    @dashboard.app.callback(
        Output('multi-condition-management', 'children'),
        [Input('data-loaded', 'data'),
         Input('calculate-features-btn', 'n_clicks')],
        [State('saved-conditions', 'data')],
        prevent_initial_call=False  # Allow initial call to show existing conditions
    )
    def update_multi_condition_display(data_loaded, calculate_clicks, saved_conditions):
        """Update multi-condition management display when data is loaded or features are calculated."""
        # Always show the management UI if there are saved conditions, regardless of trigger
        if saved_conditions and len(saved_conditions) > 0:
            return dashboard.ui.create_multi_condition_management(saved_conditions)
        else:
            return html.Div()  # Empty div if no saved conditions
    
    @dashboard.app.callback(
        [Output('saved-conditions', 'data'),
         Output('editing-condition-index', 'data', allow_duplicate=True),
         Output('confirm-edit-btn', 'style', allow_duplicate=True),
         Output('notification-area', 'children', allow_duplicate=True),
         Output('multi-condition-management', 'children', allow_duplicate=True)],
        [Input('save-calculation-btn', 'n_clicks'),
         Input('confirm-edit-btn', 'n_clicks')],
        [State('participant-id', 'value'),
         State('foot-width', 'value'),
         State('foot-length', 'value'),
         State('movement-direction', 'value'),
         State('eye-condition', 'value'),
         State('surface-condition', 'value'),
         State('test-repetition', 'value'),
         State('test-description', 'value'),
         State('normalization-option', 'value'),
         State('editing-condition-index', 'data'),
         State('saved-conditions', 'data')],
        prevent_initial_call=True
    )
    def save_calculation(save_clicks, edit_clicks, participant_id, foot_width, foot_length,
                        movement_direction, eye_condition, surface_condition, test_repetition, description, normalize, editing_index, saved_conditions):
        """Save current calculation to multi-condition analyzer."""
        if not save_clicks and not edit_clicks:
            return no_update, no_update, no_update, no_update, no_update
        
        # Validation: Check required fields
        validation_errors = []
        if not participant_id or participant_id.strip() == "":
            validation_errors.append("ID Participant")
        if not foot_width or foot_width <= 0:
            validation_errors.append("Largeur du Pied")
        if not foot_length or foot_length <= 0:
            validation_errors.append("Longueur du Pied")
        if not movement_direction:
            validation_errors.append("Direction de Mouvement")
        if not eye_condition:
            validation_errors.append("Condition des Yeux")
        if not surface_condition:
            validation_errors.append("Condition de Surface")
        
        # If there are validation errors, show error message
        if validation_errors:
            error_ui = html.Div([
                html.H4("❌ Champs Requis Manquants", style={'color': 'red', 'margin-bottom': '10px'}),
                html.P("Veuillez remplir tous les champs obligatoires:", style={'margin-bottom': '10px'}),
                html.Ul([html.Li(f"• {field}") for field in validation_errors]),
                html.P("Tous les champs doivent être remplis avant de pouvoir sauvegarder une condition.",
                       style={'font-style': 'italic', 'color': '#666', 'margin-top': '10px'})
            ], style={
                'padding': '15px',
                'border': '2px solid red',
                'border-radius': '5px',
                'background-color': '#f8d7da',
                'margin': '10px 0'
            })
            
            # Return current saved_conditions without changes and show error
            current_management_ui = dashboard.ui.create_multi_condition_management(saved_conditions or [])
            combined_ui = html.Div([error_ui, current_management_ui])
            
            return saved_conditions or [], editing_index, no_update, no_update, combined_ui
        
        # Get current features
        current_features = dashboard.feature_calculator.get_phase_features()
        if not current_features:
            return no_update, no_update, no_update, no_update, "❌ Aucune caractéristique à sauvegarder"
        
        # Create participant info
        participant_info = ParticipantInfo(
            participant_id=participant_id or "",
            foot_width=foot_width,
            foot_length=foot_length,
            movement_direction=movement_direction,
            eye_condition=eye_condition,
            surface_condition=surface_condition,
            test_repetition=test_repetition,
            description=description,
            normalize=normalize or False
        )
        
        # Check if we are in editing mode
        is_editing = editing_index is not None and editing_index >= 0
        
        # Create condition identifier
        condition_id = dashboard.multi_condition_analyzer.create_condition_identifier(participant_info)
        
        # If editing, remove the old condition first
        if is_editing and editing_index < len(saved_conditions):
            old_condition = saved_conditions[editing_index]
            old_participant_data = old_condition.get('participant_data', {})
            
            # Recreate old participant info to get old condition identifier
            old_participant_info = ParticipantInfo(
                participant_id=old_participant_data.get('participant_id', ''),
                foot_width=old_participant_data.get('foot_width'),
                foot_length=old_participant_data.get('foot_length'),
                movement_direction=old_participant_data.get('movement_direction'),
                eye_condition=old_participant_data.get('eye_condition'),
                surface_condition=old_participant_data.get('surface_condition'),
                normalize=old_participant_data.get('normalize', False)
            )
            
            old_condition_id = dashboard.multi_condition_analyzer.create_condition_identifier(old_participant_info)
            
            # Remove old condition from analyzer
            if hasattr(dashboard.multi_condition_analyzer, 'accumulated_data'):
                dashboard.multi_condition_analyzer.accumulated_data.pop(old_condition_id, None)
            
            print(f"✏️ Updating condition {editing_index + 1}: {old_condition_id} -> {condition_id}")
        
        # Check if condition already exists (but skip check if we're editing and it's the same condition)
        if dashboard.multi_condition_analyzer.condition_exists(condition_id) and not is_editing:
            # Create warning message UI
            warning_ui = html.Div([
                html.H4("⚠️ Condition Déjà Existante", style={'color': 'orange', 'margin-bottom': '10px'}),
                html.P(f"La condition '{condition_id}' existe déjà dans les conditions sauvegardées.", 
                       style={'margin-bottom': '10px'}),
                html.P("Veuillez modifier les paramètres (Participant ID, Condition des Yeux, Condition de Surface, ou Normalisation) pour créer une nouvelle condition.",
                       style={'font-style': 'italic', 'color': '#666'})
            ], style={
                'padding': '15px',
                'border': '2px solid orange',
                'border-radius': '5px',
                'background-color': '#fff3cd',
                'margin': '10px 0'
            })
            
            # Return current saved_conditions without changes and show warning
            current_management_ui = dashboard.ui.create_multi_condition_management(saved_conditions or [])
            combined_ui = html.Div([warning_ui, current_management_ui])
            
            return saved_conditions or [], editing_index, no_update, no_update, combined_ui
        
        # Add to analyzer (this will succeed since we checked above)
        success = dashboard.multi_condition_analyzer.add_analysis_result(
            condition_id, participant_info, current_features
        )
        
        if not success:
            # This shouldn't happen since we checked above, but just in case
            return no_update, no_update, no_update, no_update, "❌ Erreur lors de la sauvegarde"
        
        # Update saved conditions
        saved_conditions = saved_conditions or []
        
        new_condition = {
            'participant_data': {
                'participant_id': participant_id,
                'foot_width': foot_width,
                'foot_length': foot_length,
                'movement_direction': movement_direction,
                'eye_condition': eye_condition,
                'surface_condition': surface_condition,
                'normalize': normalize
            },
            'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'condition_id': condition_id
        }
        
        if is_editing and editing_index < len(saved_conditions):
            # Replace the existing condition
            saved_conditions[editing_index] = new_condition
            print(f"✅ Condition {editing_index + 1} updated successfully")
        else:
            # Add new condition
            saved_conditions.append(new_condition)
            print(f"✅ New condition added successfully")
        
        # Create success message and management UI
        if is_editing:
            success_message = f"Condition '{condition_id}' mise à jour avec succès!"
            success_title = "✅ Condition Mise à Jour"
        else:
            success_message = f"Condition '{condition_id}' ajoutée avec succès!"
            success_title = "✅ Condition Sauvegardée"
            
        success_ui = html.Div([
            html.H4(success_title, style={'color': 'green', 'margin-bottom': '10px'}),
            html.P(success_message, style={'margin-bottom': '10px', 'color': '#155724'})
        ], style={
            'padding': '15px',
            'border': '2px solid green',
            'border-radius': '5px',
            'background-color': '#d4edda',
            'margin': '10px 0'
        })
        
        management_ui = dashboard.ui.create_multi_condition_management(saved_conditions)
        combined_ui = html.Div([success_ui, management_ui])
        
        # Reset edit button to hidden after successful save
        edit_btn_style = {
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
            'display': 'none'  # Hide edit button after save
        }
        
        # Reset editing index and hide edit button after successful save
        return saved_conditions, -1, edit_btn_style, [], combined_ui
    
    @dashboard.app.callback(
        Output('export-status-notification', 'children'),
        [Input('export-excel-advanced-btn', 'n_clicks')],
        [State('saved-conditions', 'data')],
        prevent_initial_call=True
    )
    def export_to_excel_with_dialog(n_clicks, saved_conditions):
        """Export analysis results to Excel using file dialog for save location."""
        if not n_clicks:
            return no_update
        
        # Check if we have saved conditions to export
        if not saved_conditions or len(saved_conditions) == 0:
            return html.Div([
                html.I(className="fas fa-exclamation-triangle", style={'marginRight': '8px'}),
                "❌ Aucune condition sauvegardée trouvée pour l'export"
            ], className="notification error", style={
                'backgroundColor': '#f8d7da',
                'color': '#721c24',
                'border': '1px solid #f5c6cb',
                'padding': '12px',
                'borderRadius': '4px',
                'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
            })
        
        try:
            # Create a new Excel exporter instance for multi-condition export
            from ..export.excel_exporter import AdvancedExcelExporter
            multi_exporter = AdvancedExcelExporter(
                dashboard.data_manager, 
                dashboard.phase_manager, 
                dashboard.feature_calculator
            )
            
            # Add all saved conditions to the exporter
            for condition_data in saved_conditions:
                participant_data = condition_data['participant_data']
                
                # Create ParticipantInfo object
                participant_info = ParticipantInfo(
                    participant_id=participant_data.get('participant_id', ''),
                    foot_width=participant_data.get('foot_width'),
                    foot_length=participant_data.get('foot_length'),
                    movement_direction=participant_data.get('movement_direction'),
                    eye_condition=participant_data.get('eye_condition'),
                    surface_condition=participant_data.get('surface_condition'),
                    normalize=participant_data.get('normalize', False)
                )
                
                # Get features from multi_condition_analyzer
                condition_id = condition_data.get('condition_id', '')
                if condition_id in dashboard.multi_condition_analyzer.accumulated_data:
                    features = dashboard.multi_condition_analyzer.accumulated_data[condition_id]['features']
                    multi_exporter.add_participant_data(participant_info, features)
            
            # Export to Excel with all conditions
            # Use the first participant info as the base for filename generation
            first_condition = saved_conditions[0]
            first_participant_data = first_condition['participant_data']
            base_participant_info = ParticipantInfo(
                participant_id=first_participant_data.get('participant_id', ''),
                foot_width=first_participant_data.get('foot_width'),
                foot_length=first_participant_data.get('foot_length'),
                movement_direction=first_participant_data.get('movement_direction'),
                eye_condition=first_participant_data.get('eye_condition'),
                surface_condition=first_participant_data.get('surface_condition'),
                normalize=first_participant_data.get('normalize', False)
            )
            
            # For the export_to_excel method, we'll pass empty features since we've already added all data
            success, filename, file_content = multi_exporter.export_to_excel(base_participant_info, {})
            
            if success:
                # Use file dialog to save
                save_success, save_message = save_excel_with_dialog(filename, file_content)
                
                if save_success:
                    print(f"✅ Multi-condition Excel export with dialog successful")
                    print(f"📊 Exported {len(saved_conditions)} conditions")
                    
                    return html.Div([
                        html.I(className="fas fa-check-circle", style={'marginRight': '8px'}),
                        save_message
                    ], className="notification success", style={
                        'backgroundColor': '#d4edda',
                        'color': '#155724',
                        'border': '1px solid #c3e6cb',
                        'padding': '12px',
                        'borderRadius': '4px',
                        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
                    })
                else:
                    return html.Div([
                        html.I(className="fas fa-exclamation-triangle", style={'marginRight': '8px'}),
                        save_message
                    ], className="notification error", style={
                        'backgroundColor': '#f8d7da',
                        'color': '#721c24',
                        'border': '1px solid #f5c6cb',
                        'padding': '12px',
                        'borderRadius': '4px',
                        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
                    })
            else:
                return html.Div([
                    html.I(className="fas fa-times-circle", style={'marginRight': '8px'}),
                    "❌ Échec de la génération du fichier Excel"
                ], className="notification error", style={
                    'backgroundColor': '#f8d7da',
                    'color': '#721c24',
                    'border': '1px solid #f5c6cb',
                    'padding': '12px',
                    'borderRadius': '4px',
                    'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
                })
                
        except Exception as e:
            error_message = f"❌ Erreur lors de l'export: {str(e)}"
            print(error_message)
            return html.Div([
                html.I(className="fas fa-times-circle", style={'marginRight': '8px'}),
                error_message
            ], className="notification error", style={
                'backgroundColor': '#f8d7da',
                'color': '#721c24',
                'border': '1px solid #f5c6cb',
                'padding': '12px',
                'borderRadius': '4px',
                'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
            })
    
    @dashboard.app.callback(
        [Output('upload-status', 'children', allow_duplicate=True),
         Output('data-loaded', 'data', allow_duplicate=True),
         Output('main-graph', 'figure', allow_duplicate=True),
         Output('notification-area', 'children', allow_duplicate=True),
         Output('scroll-trigger', 'data', allow_duplicate=True)],
        [Input('upload-new-condition', 'contents')],
        [State('upload-new-condition', 'filename')],
        prevent_initial_call=True
    )
    def handle_new_condition_upload(contents, filename):
        """Handle Excel file upload from the bottom upload area."""
        if contents is None:
            return no_update, no_update, no_update, no_update, no_update
        
        # Load data
        success = dashboard.data_manager.load_excel_from_contents(contents)
        
        if success:
            # Update phase manager with new data range
            dashboard.phase_manager._update_default_positions()
            
            # Create initial graph
            fig = go.Figure()
            
            # Add phase lines first (behind data)
            phase_lines = dashboard.phase_manager.get_vertical_lines()
            for line in phase_lines:
                fig.add_trace(line)
            
            # Add data traces on top
            if dashboard.data_manager.ap_column:
                ap_trace = dashboard.data_manager.get_data_trace(dashboard.data_manager.ap_column)
                if ap_trace:
                    fig.add_trace(ap_trace)
            
            if dashboard.data_manager.ml_column:
                ml_trace = dashboard.data_manager.get_data_trace(dashboard.data_manager.ml_column)
                if ml_trace:
                    fig.add_trace(ml_trace)
            
            # Get data range for proper axis scaling
            y_min, y_max = dashboard.data_manager.get_y_range()
            
            # Update layout WITHOUT shapes first to test
            fig.update_layout(
                title=f"Données Posturales - {filename}",
                xaxis_title="Temps (s)",
                yaxis_title="Déplacement",
                hovermode='x unified',
                # Force y-axis range to show data properly
                yaxis=dict(
                    range=[y_min, y_max],
                    autorange=False
                ),
                # Ensure proper scaling
                autosize=True,
                height=600,
                showlegend=True  # Make sure legend is visible
            )
            
            # Add draggable shapes back
            shapes = dashboard.phase_manager.get_shapes()
            fig.update_layout(shapes=shapes)
            print(f"🔍 New condition upload: Figure has {len(fig.data)} traces after adding data")
            
            status = f"✅ Nouveau fichier '{filename}' chargé avec succès!"
            
            # Create notification
            notification = html.Div([
                html.Div([
                    html.Span(f"📁 Fichier '{filename}' chargé! Redirection vers le graphique...", 
                             style={'color': '#155724', 'fontWeight': 'bold'}),
                    html.Button('×', 
                               id={'type': 'close-notification', 'index': 'upload-success'},
                               style={
                                   'background': 'none',
                                   'border': 'none',
                                   'float': 'right',
                                   'fontSize': '18px',
                                   'cursor': 'pointer',
                                   'color': '#155724'
                               })
                ], className='notification success')
            ])
            
            # Trigger scroll to top
            scroll_trigger = {'timestamp': datetime.datetime.now().isoformat()}
            
            return status, True, fig, notification, scroll_trigger
        else:
            error_notification = html.Div([
                html.Div([
                    html.Span(f"❌ Erreur lors du chargement de '{filename}'", 
                             style={'color': '#721c24', 'fontWeight': 'bold'}),
                    html.Button('×', 
                               id={'type': 'close-notification', 'index': 'upload-error'},
                               style={
                                   'background': 'none',
                                   'border': 'none',
                                   'float': 'right',
                                   'fontSize': '18px',
                                   'cursor': 'pointer',
                                   'color': '#721c24'
                               })
                ], className='notification error')
            ])
            return f"❌ Erreur lors du chargement de '{filename}'", False, no_update, error_notification, no_update
    
    @dashboard.app.callback(
        Output('line-panel', 'children', allow_duplicate=True),
        [Input('upload-new-condition', 'contents')],
        [State('upload-new-condition', 'filename')],
        prevent_initial_call=True
    )
    def update_line_panel_from_new_upload(contents, filename):
        """Update line panel when new condition file is uploaded."""
        if contents is None:
            return no_update
        
        # Check if data was successfully loaded by checking if data_manager has data
        if dashboard.data_manager.data is not None and not dashboard.data_manager.data.empty:
            return dashboard.ui.create_line_panel_cards(dashboard.data_manager, dashboard.phase_manager)
        else:
            return no_update
    
    @dashboard.app.callback(
        Output('notification-area', 'children', allow_duplicate=True),
        [Input({'type': 'close-notification', 'index': ALL}, 'n_clicks')],
        prevent_initial_call=True
    )
    def close_notification(n_clicks):
        """Close notification when X button is clicked."""
        if any(n_clicks):
            return []
        return no_update
    
    # Clientside callback to handle smooth scrolling to top
    dashboard.app.clientside_callback(
        """
        function(scroll_trigger) {
            if (scroll_trigger && scroll_trigger.timestamp) {
                setTimeout(function() {
                    window.scrollTo({
                        top: 0,
                        behavior: 'smooth'
                    });
                }, 200);
            }
            return window.dash_clientside.no_update;
        }
        """,
        Output('dummy-output', 'children'),
        [Input('scroll-trigger', 'data')]
    )
    
    @dashboard.app.callback(
        [Output('saved-conditions', 'data', allow_duplicate=True),
         Output('multi-condition-management', 'children', allow_duplicate=True)],
        [Input({'type': 'delete-condition-btn', 'index': ALL}, 'n_clicks')],
        [State('saved-conditions', 'data')],
        prevent_initial_call=True
    )
    def delete_condition(n_clicks_list, saved_conditions):
        """Delete a specific condition from saved conditions."""
        if not n_clicks_list or not any(n_clicks_list) or not saved_conditions:
            return no_update, no_update
        
        # Find which button was clicked
        ctx = callback_context
        if not ctx.triggered:
            return no_update, no_update
        
        # Get the index of the clicked button
        button_id = ctx.triggered[0]['prop_id']
        import json
        button_data = json.loads(button_id.split('.')[0])
        delete_index = button_data['index']
        
        # Remove the condition at the specified index
        if 0 <= delete_index < len(saved_conditions):
            # Create new list without the deleted item
            updated_conditions = [
                condition for i, condition in enumerate(saved_conditions) 
                if i != delete_index
            ]
            
            # Also remove from multi_condition_analyzer
            if delete_index < len(saved_conditions):
                # Get the condition identifier to remove from analyzer
                deleted_condition = saved_conditions[delete_index]
                participant_data = deleted_condition.get('participant_data', {})
                
                # Recreate participant info to get condition identifier
                participant_info = ParticipantInfo(
                    participant_id=participant_data.get('participant_id', ''),
                    foot_width=participant_data.get('foot_width'),
                    foot_length=participant_data.get('foot_length'),
                    movement_direction=participant_data.get('movement_direction'),
                    eye_condition=participant_data.get('eye_condition'),
                    surface_condition=participant_data.get('surface_condition'),
                    normalize=participant_data.get('normalize', False)
                )
                
                condition_id = dashboard.multi_condition_analyzer.create_condition_identifier(participant_info)
                
                # Remove from analyzer
                if hasattr(dashboard.multi_condition_analyzer, 'accumulated_data'):
                    dashboard.multi_condition_analyzer.accumulated_data.pop(condition_id, None)
            
            # Update UI
            updated_management_ui = dashboard.ui.create_multi_condition_management(updated_conditions)
            
            print(f"✅ Condition deleted. {len(updated_conditions)} conditions remaining.")
            
            return updated_conditions, updated_management_ui
        
        return no_update, no_update
    
    @dashboard.app.callback(
        [Output('participant-id', 'value'),
         Output('foot-width', 'value'),
         Output('foot-length', 'value'),
         Output('movement-direction', 'value'),
         Output('eye-condition', 'value'),
         Output('surface-condition', 'value'),
         Output('test-repetition', 'value'),
         Output('test-description', 'value'),
         Output('normalization-option', 'value'),
         Output('editing-condition-index', 'data'),
         Output('confirm-edit-btn', 'style'),
         Output('notification-area', 'children'),
         Output('scroll-trigger', 'data')],
        [Input({'type': 'edit-condition-btn', 'index': ALL}, 'n_clicks')],
        [State('saved-conditions', 'data')],
        prevent_initial_call=True
    )
    def edit_condition(n_clicks_list, saved_conditions):
        """Load a condition's data into the form for editing."""
        if not n_clicks_list or not any(n_clicks_list) or not saved_conditions:
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update
        
        # Find which button was clicked
        ctx = callback_context
        if not ctx.triggered:
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update
        
        # Get the index of the clicked button
        button_id = ctx.triggered[0]['prop_id']
        import json
        button_data = json.loads(button_id.split('.')[0])
        edit_index = button_data['index']
        
        # Load the condition data
        if 0 <= edit_index < len(saved_conditions):
            condition = saved_conditions[edit_index]
            participant_data = condition.get('participant_data', {})
            
            # Create notification
            notification = html.Div([
                html.Div([
                    html.H4("✏️ Mode Édition", style={'color': '#f39c12', 'margin-bottom': '5px'}),
                    html.P(f"Condition {edit_index + 1} chargée pour modification", style={'margin': '0', 'fontSize': '14px'}),
                    html.P("Modifiez les valeurs ci-dessous et cliquez sur 'Sauvegarder' pour mettre à jour", 
                           style={'margin': '5px 0 0 0', 'fontSize': '12px', 'fontStyle': 'italic', 'color': '#666'})
                ], className='notification info')
            ], style={
                'position': 'fixed',
                'top': '20px',
                'right': '20px',
                'zIndex': '9999',
                'maxWidth': '350px',
                'padding': '15px',
                'backgroundColor': '#fff3cd',
                'border': '1px solid #f39c12',
                'borderRadius': '5px',
                'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'
            })
            
            print(f"✏️ Loading condition {edit_index + 1} for editing")
            
            # Edit button style for editing mode
            edit_btn_style = {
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
                'display': 'block'  # Show edit button during editing
            }
            
            # Scroll trigger
            scroll_trigger = {'timestamp': datetime.datetime.now().timestamp()}
            
            return (
                participant_data.get('participant_id', ''),
                participant_data.get('foot_width', None),
                participant_data.get('foot_length', None),
                participant_data.get('movement_direction', None),
                participant_data.get('eye_condition', None),
                participant_data.get('surface_condition', None),
                participant_data.get('test_repetition', None),
                participant_data.get('description', None),
                participant_data.get('normalize', False),
                edit_index,  # Store the index being edited
                edit_btn_style,    # Show edit button in form
                notification,
                scroll_trigger     # Trigger scroll to top
            )
        
        return no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update, no_update
    
    # Clear notification after a delay
    dashboard.app.clientside_callback(
        """
        function(children) {
            if (children && children.length > 0) {
                setTimeout(function() {
                    // Clear the notification area
                    window.dash_clientside.set_props('notification-area', {children: []});
                }, 5000); // Clear after 5 seconds
            }
            return window.dash_clientside.no_update;
        }
        """,
        Output('dummy-output', 'children', allow_duplicate=True),
        [Input('notification-area', 'children')],
        prevent_initial_call=True
    )
    
    @dashboard.app.callback(
        Output('reset-confirm-dialog', 'displayed'),
        [Input('reset-all-btn', 'n_clicks')],
        prevent_initial_call=True
    )
    def show_reset_confirmation(n_clicks):
        """Show confirmation dialog when reset button is clicked."""
        if n_clicks:
            return True
        return False
    
    # Use clientside callback to reload the page completely
    dashboard.app.clientside_callback(
        """
        function(submit_n_clicks) {
            if (submit_n_clicks) {
                // Reload the entire page
                window.location.reload();
                return true;
            }
            return window.dash_clientside.no_update;
        }
        """,
        Output('dummy-output', 'children', allow_duplicate=True),
        [Input('reset-confirm-dialog', 'submit_n_clicks')],
        prevent_initial_call=True
    )
    
    @dashboard.app.callback(
        [Output('normalization-lock', 'data', allow_duplicate=True),
         Output('normalization-option', 'options', allow_duplicate=True)],
        [Input('saved-conditions', 'data')],
        [State('normalization-lock', 'data')],
        prevent_initial_call=True
    )
    def manage_normalization_lock(saved_conditions, current_lock):
        """Lock normalization option based on first saved condition."""
        if not saved_conditions:
            # No saved conditions, unlock normalization
            options = [
                {'label': '📏 Normaliser par la taille du pied (recommandé pour comparaisons)', 'value': True},
                {'label': '📊 Valeurs brutes en mm/cm (pour analyse individuelle)', 'value': False}
            ]
            return None, options
        
        if current_lock is None:
            # First condition saved, lock to this normalization mode
            first_condition = saved_conditions[0]
            participant_data = first_condition.get('participant_data', {})
            normalize_mode = participant_data.get('normalize', True)
            
            # Create locked options (only show the selected mode)
            if normalize_mode:
                locked_options = [
                    {'label': '📏 Normaliser par la taille du pied (recommandé pour comparaisons) - VERROUILLÉ', 'value': True}
                ]
            else:
                locked_options = [
                    {'label': '📊 Valeurs brutes en mm/cm (pour analyse individuelle) - VERROUILLÉ', 'value': False}
                ]
            
            return normalize_mode, locked_options
        
        # Already locked, maintain current state
        return no_update, no_update