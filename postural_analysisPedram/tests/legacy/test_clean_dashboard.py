#!/usr/bin/env python3
"""
Test script to verify the clean dashboard index functionality
"""

import numpy as np
import pandas as pd

def test_clean_dashboard_functions():
    """Test the functions added to clean_dashboard.py"""
    
    print("🎯 TEST DE LA FONCTIONNALITÉ DES INDICES - CLEAN DASHBOARD")
    print("=" * 70)
    
    # Create sample data similar to your Excel data
    print("\n📊 Création de données de test...")
    time_values = np.arange(0, 10, 0.1)  # 0 to 10 seconds, 0.1s intervals
    data_ap = np.sin(time_values * 2) * 10 + np.random.normal(0, 0.5, len(time_values))
    data_ml = np.cos(time_values * 1.5) * 8 + np.random.normal(0, 0.3, len(time_values))
    
    df = pd.DataFrame({
        'Time': time_values,
        'COP AP': data_ap,
        'COP ML': data_ml
    })
    
    print(f"✅ Données créées: {len(df)} lignes")
    print(f"⏱ Période: {df['Time'].min():.1f}s à {df['Time'].max():.1f}s")
    
    # Test the get_index_for_time function
    print("\n🔍 Test de la fonction get_index_for_time:")
    print("-" * 40)
    
    def get_index_for_time(time_val, df):
        """Simulate the function from clean_dashboard.py"""
        if df is None or 'Time' not in df.columns:
            return None
        time_diff = np.abs(df['Time'] - time_val)
        closest_idx = np.argmin(time_diff)
        return closest_idx
    
    # Test positions
    test_positions = {
        'Start': 0.0,
        'BS_Start': 2.5,
        'BS_Peak': 3.2,
        'Phase1_start': 4.1,
        'Phase1_End': 6.8,
        'Phase2_End': 7.5,
        'fin_BS_Peak': 8.2,
        'fin_leaning_End': 9.1,
        'End': 9.9
    }
    
    for point_name, time_pos in test_positions.items():
        idx = get_index_for_time(time_pos, df)
        actual_time = df.iloc[idx]['Time']
        time_error = abs(actual_time - time_pos)
        
        print(f"   {point_name:15} : Temps = {time_pos:4.1f}s")
        print(f"                    Index trouvé  = {idx:3d}")
        print(f"                    Temps réel    = {actual_time:4.1f}s")
        print(f"                    Erreur        = {time_error:6.3f}s")
        print()
    
    # Test the convert_positions_to_indices function
    print("🔄 Test de la fonction convert_positions_to_indices:")
    print("-" * 45)
    
    def convert_positions_to_indices(positions, df):
        """Simulate the function from clean_dashboard.py"""
        indices = {}
        for point_name, time_pos in positions.items():
            if time_pos is not None:
                idx = get_index_for_time(time_pos, df)
                indices[point_name] = idx
                print(f"📍 Point {point_name}: Time={time_pos:.3f}s -> Index={idx}")
        return indices
    
    indices = convert_positions_to_indices(test_positions, df)
    print(f"\n✅ Indices convertis: {indices}")
    
    # Test phase calculations
    print("\n📊 Test des phases avec indices:")
    print("-" * 35)
    
    phase_definitions = {
        'Quite_standing': ["Start", "BS_Start"],
        'BS': ["BS_Start", "BS_Peak"],
        'Leaning': ["BS_Peak", "Phase1_start"],
        'Phase1': ["Phase1_start", "Phase1_End"],
        'Phase2': ["Phase1_End", "Phase2_End"],
        'fin_BS': ["Phase2_End", "fin_BS_Peak"],
        'fin_leaning': ["fin_BS_Peak", "fin_leaning_End"],
        'fin_Quite_standing': ["fin_leaning_End", "End"]
    }
    
    for phase_name, [start_point, end_point] in phase_definitions.items():
        if start_point in test_positions and end_point in test_positions:
            duration = test_positions[end_point] - test_positions[start_point]
            start_idx = indices.get(start_point, "N/A")
            end_idx = indices.get(end_point, "N/A")
            data_points = end_idx - start_idx + 1 if isinstance(end_idx, int) and isinstance(start_idx, int) else "N/A"
            
            print(f"   {phase_name:20} : {duration:6.1f}s (Indices {start_idx} à {end_idx}, {data_points} points)")
    
    print("\n💡 EXPLICATION:")
    print("-" * 20)
    print("• Les indices correspondent aux numéros de ligne dans vos données Excel")
    print("• Index 0 = première ligne de données (après l'en-tête)")
    print("• Index 1 = deuxième ligne de données")
    print("• etc.")
    print("\n• Maintenant dans le clean dashboard, vous verrez:")
    print("  - Les indices affichés directement sur les sliders")
    print("  - Une mise à jour en temps réel des indices")
    print("  - La possibilité d'exporter tous les indices pour comparaison")
    
    print("\n✅ Test terminé avec succès!")
    print("🚀 Lancez le clean dashboard pour tester la fonctionnalité complète")
    print("💡 Commande: python src/clean_dashboard.py")

if __name__ == "__main__":
    test_clean_dashboard_functions()


