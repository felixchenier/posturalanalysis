#!/usr/bin/env python3
"""
Test script for Excel dashboard functionality.
This script demonstrates how to use the dashboard with Excel files.
"""

import pandas as pd
import numpy as np
import os
from io_handler import DataLoader

def create_sample_excel_data():
    """
    Create a sample Excel file with postural data for testing.
    """
    # Create sample time series data
    sampling_rate = 100  # Hz
    duration = 10  # seconds
    time = np.arange(0, duration, 1/sampling_rate)
    
    # Create sample COP data (Center of Pressure)
    # AP (Anterior-Posterior) component
    cop_ap = 5 * np.sin(2 * np.pi * 0.5 * time) + 2 * np.sin(2 * np.pi * 2 * time) + np.random.normal(0, 0.5, len(time))
    
    # ML (Medio-Lateral) component  
    cop_ml = 3 * np.cos(2 * np.pi * 0.3 * time) + 1.5 * np.sin(2 * np.pi * 1.5 * time) + np.random.normal(0, 0.3, len(time))
    
    # Create DataFrame
    data = pd.DataFrame({
        'Time': time,
        'COP AP': cop_ap,
        'COP ML': cop_ml,
        'Force': 750 + 50 * np.sin(2 * np.pi * 0.1 * time) + np.random.normal(0, 10, len(time))
    })
    
    # Save to Excel file
    output_path = "data/raw/sample_postural_data.xlsx"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    data.to_excel(output_path, index=False)
    print(f"✅ Fichier Excel de test créé: {output_path}")
    
    return output_path

def test_data_loader():
    """
    Test the DataLoader with the sample Excel file.
    """
    # Create sample data
    excel_file = create_sample_excel_data()
    
    try:
        # Initialize DataLoader
        loader = DataLoader(excel_file, config_path="config/settings.yaml")
        
        # Load data
        df = loader.load_data()
        print(f"📊 Données chargées: {df.shape}")
        print(f"📊 Colonnes: {list(df.columns)}")
        
        # Get data info
        info = loader.get_data_info()
        print(f"📋 Informations sur les données:")
        print(f"   - Forme: {info['shape']}")
        print(f"   - Période: {info['time_range']['min']:.2f}s - {info['time_range']['max']:.2f}s")
        print(f"   - Durée: {info['time_range']['duration']:.2f}s")
        
        # Apply filter
        cop_columns = [col for col in ['COP AP', 'COP ML'] if col in df.columns]
        if cop_columns:
            filtered_df = loader.apply_filter(cop_columns)
            print(f"✅ Filtrage appliqué sur: {cop_columns}")
        
        return df
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        return None

def run_dashboard():
    """
    Instructions for running the dashboard.
    """
    print("\n" + "="*60)
    print("🚀 INSTRUCTIONS POUR LANCER LE DASHBOARD")
    print("="*60)
    print("1. Assurez-vous d'avoir installé les dépendances:")
    print("   pip install dash pandas openpyxl plotly scipy pyyaml")
    print("\n2. Lancez le dashboard:")
    print("   python src/main_dash.py")
    print("\n3. Ouvrez votre navigateur et allez à:")
    print("   http://127.0.0.1:8050")
    print("\n4. Téléchargez le fichier Excel de test créé:")
    print("   data/raw/sample_postural_data.xlsx")
    print("\n5. Glissez-déposez le fichier dans le dashboard")
    print("="*60)

if __name__ == "__main__":
    print("🧪 Test du système de chargement Excel")
    print("-" * 40)
    
    # Test data loader
    df = test_data_loader()
    
    if df is not None:
        print("\n✅ Test réussi! Le système peut charger des fichiers Excel.")
        print(f"📊 Aperçu des données:")
        print(df.head())
        
        # Show instructions
        run_dashboard()
    else:
        print("\n❌ Test échoué. Vérifiez les erreurs ci-dessus.") 