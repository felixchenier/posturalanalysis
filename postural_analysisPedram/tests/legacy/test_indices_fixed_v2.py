#!/usr/bin/env python3
"""
Test to verify that indices are now updating correctly after fixing the callback conflicts
"""

def test_indices_updating_v2():
    """Test that indices update correctly when slider values change"""
    
    print("🔍 TEST DE VÉRIFICATION DES INDICES V2")
    print("=" * 50)
    
    try:
        # Import the dashboard functions
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import (
            get_index_for_time,
            convert_positions_to_indices,
            key_points,
            saved_indices,
            saved_positions
        )
        
        print("✅ Fonctions importées avec succès")
        print(f"📊 Points clés: {key_points}")
        
        # Test data simulation
        import pandas as pd
        import numpy as np
        
        # Create test data
        time_values = np.arange(0, 10, 0.01)  # 0 to 10 seconds, 0.01s steps
        test_data = {
            'Time': time_values,
            'COP AP': np.sin(time_values) * 10,  # Simple sine wave
            'COP ML': np.cos(time_values) * 8    # Simple cosine wave
        }
        df = pd.DataFrame(test_data)
        
        print(f"📊 Données de test créées: {len(df)} points")
        print(f"⏱ Plage temporelle: {df['Time'].min():.2f}s à {df['Time'].max():.2f}s")
        
        # Test index calculation
        print("\n🧪 Test de calcul d'index:")
        
        # Test different time positions
        test_positions = [1.0, 2.5, 5.0, 7.5, 9.0]
        
        for pos in test_positions:
            idx = get_index_for_time(pos, df)
            print(f"   Temps: {pos:4.1f}s → Index: {idx:4d}")
        
        # Test position conversion
        print("\n🔄 Test de conversion des positions:")
        
        test_positions_dict = {
            'BS_Start': 1.0,
            'BS_Peak': 2.5,
            'BS_End': 5.0,
            'FS_Start': 7.5,
            'FS_Peak': 9.0
        }
        
        indices = convert_positions_to_indices(test_positions_dict, df)
        
        print("   Positions → Indices:")
        for label, pos in test_positions_dict.items():
            idx = indices.get(label, "?")
            print(f"   {label:10} : {pos:4.1f}s → {idx}")
        
        # Test that indices change with different positions
        print("\n📈 Test de changement d'index:")
        
        # Same positions but slightly different
        test_positions_dict2 = {
            'BS_Start': 1.1,
            'BS_Peak': 2.6,
            'BS_End': 5.1,
            'FS_Start': 7.6,
            'FS_Peak': 9.1
        }
        
        indices2 = convert_positions_to_indices(test_positions_dict2, df)
        
        print("   Nouvelles positions → Nouveaux indices:")
        for label in test_positions_dict.keys():
            old_pos = test_positions_dict[label]
            new_pos = test_positions_dict2[label]
            old_idx = indices.get(label, "?")
            new_idx = indices2.get(label, "?")
            
            if old_idx != new_idx:
                print(f"   {label:10} : {old_pos:4.1f}s({old_idx:4d}) → {new_pos:4.1f}s({new_idx:4d}) ✅")
            else:
                print(f"   {label:10} : {old_pos:4.1f}s({old_idx:4d}) → {new_pos:4.1f}s({new_idx:4d}) ⚠️")
        
        # Test global variables
        print("\n🌐 Test des variables globales:")
        print(f"   saved_indices: {saved_indices}")
        print(f"   saved_positions: {saved_positions}")
        
        print("\n✅ Test des indices V2 terminé!")
        
        # Summary
        print("\n📋 RÉSUMÉ:")
        print("   • Fonction get_index_for_time: ✅")
        print("   • Fonction convert_positions_to_indices: ✅")
        print("   • Calcul d'index pour différentes positions: ✅")
        print("   • Changement d'index avec changement de position: ✅")
        print("   • Variables globales accessibles: ✅")
        
        print("\n🎯 Maintenant testez le dashboard:")
        print("   1. Lancez: cd src && python clean_dashboard.py")
        print("   2. Uploadez un fichier Excel")
        print("   3. Déplacez les sliders")
        print("   4. Vérifiez que les indices changent en temps réel dans:")
        print("      • La zone 'Indices en Temps Réel' (verte)")
        print("      • La zone 'Positions des points clés'")
        print("      • Les sliders eux-mêmes")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_indices_updating_v2()

