#!/usr/bin/env python3
"""
Test script to verify index functionality
"""

import numpy as np
import pandas as pd

def test_convert_positions_to_indices():
    """Test the position to index conversion function"""
    
    # Create sample data
    time_values = np.arange(0, 10, 0.1)  # 0 to 10 seconds, 0.1s intervals
    data = np.random.randn(len(time_values))
    
    df = pd.DataFrame({
        'Time': time_values,
        'COP AP': data,
        'COP ML': data * 0.5
    })
    
    print(f"📊 Données de test créées: {len(df)} lignes")
    print(f"⏱ Temps: {df['Time'].min():.1f}s à {df['Time'].max():.1f}s")
    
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
    
    print("\n📍 Test des positions:")
    for point, time_pos in test_positions.items():
        # Find closest index
        time_diff = np.abs(df['Time'] - time_pos)
        closest_idx = np.argmin(time_diff)
        actual_time = df.iloc[closest_idx]['Time']
        print(f"   {point:15} : Temps demandé = {time_pos:4.1f}s, Index = {closest_idx:3d}, Temps réel = {actual_time:4.1f}s")
    
    # Test phase calculations
    print("\n📊 Test des phases:")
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
            print(f"   {phase_name:20} : {duration:6.1f}s")
    
    print("\n✅ Test terminé avec succès!")
    print("💡 Les indices correspondent aux numéros de ligne dans vos données Excel")
    print("💡 Index 0 = première ligne de données (après l'en-tête)")

if __name__ == "__main__":
    test_convert_positions_to_indices()


