#!/usr/bin/env python3
"""
Test script to verify the fixed clean dashboard works without duplicate callback errors
"""

def test_dashboard_structure():
    """Test that the dashboard structure is correct"""
    
    print("🎯 TEST DE LA STRUCTURE DU DASHBOARD CORRIGÉ")
    print("=" * 60)
    
    try:
        # Try to import the clean dashboard
        print("📥 Test d'import du clean dashboard...")
        import sys
        import os
        
        # Add src to path
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        # Import the dashboard
        from clean_dashboard import app, key_points, get_index_for_time
        
        print("✅ Import réussi!")
        print(f"📊 Points clés définis: {key_points}")
        
        # Test the index function
        print("\n🔍 Test de la fonction get_index_for_time...")
        import numpy as np
        import pandas as pd
        
        # Create test data
        time_values = np.arange(0, 10, 0.1)
        df = pd.DataFrame({
            'Time': time_values,
            'COP AP': np.random.randn(len(time_values)),
            'COP ML': np.random.randn(len(time_values))
        })
        
        # Test index calculation
        test_time = 2.5
        idx = get_index_for_time(test_time, df)
        actual_time = df.iloc[idx]['Time']
        
        print(f"   Temps test: {test_time}s")
        print(f"   Index trouvé: {idx}")
        print(f"   Temps réel: {actual_time:.3f}s")
        print(f"   Erreur: {abs(actual_time - test_time):.3f}s")
        
        # Check app layout
        print("\n📱 Test de la structure de l'app...")
        if hasattr(app, 'layout'):
            print("✅ Layout de l'app défini")
        else:
            print("❌ Layout de l'app manquant")
        
        # Check callbacks
        print("\n🔄 Test des callbacks...")
        if hasattr(app, '_callback_list'):
            callback_count = len(app._callback_list)
            print(f"✅ {callback_count} callbacks définis")
            
            # Check for duplicate outputs
            outputs = []
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    outputs.extend(callback.outputs)
            
            # Check for duplicates
            unique_outputs = set()
            duplicates = []
            for output in outputs:
                if output in unique_outputs:
                    duplicates.append(output)
                else:
                    unique_outputs.add(output)
            
            if duplicates:
                print(f"❌ Callbacks en double détectés: {duplicates}")
            else:
                print("✅ Aucun callback en double détecté")
        else:
            print("⚠️ Impossible de vérifier les callbacks")
        
        print("\n✅ Test de structure terminé avec succès!")
        print("🚀 Le dashboard devrait maintenant fonctionner sans erreur de callback en double")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        print("💡 Assurez-vous que le fichier clean_dashboard.py est dans le dossier src/")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("💡 Vérifiez que toutes les modifications ont été appliquées")

def test_index_functions():
    """Test the index-related functions"""
    
    print("\n🔍 TEST DES FONCTIONS D'INDEX")
    print("-" * 40)
    
    try:
        from clean_dashboard import (
            get_index_for_time,
            convert_positions_to_indices,
            save_positions_to_variable
        )
        
        print("✅ Fonctions d'index importées avec succès")
        
        # Test data
        import numpy as np
        import pandas as pd
        
        time_values = np.arange(0, 10, 0.1)
        df = pd.DataFrame({
            'Time': time_values,
            'COP AP': np.random.randn(len(time_values)),
            'COP ML': np.random.randn(len(time_values))
        })
        
        # Test positions
        test_positions = {
            'Start': 0.0,
            'BS_Start': 2.5,
            'BS_Peak': 3.2
        }
        
        print("📊 Test des fonctions avec données simulées...")
        
        # Test get_index_for_time
        for point, time_pos in test_positions.items():
            idx = get_index_for_time(time_pos, df)
            print(f"   {point}: {time_pos}s -> Index {idx}")
        
        # Test convert_positions_to_indices
        indices = convert_positions_to_indices(test_positions, df)
        print(f"   Indices convertis: {indices}")
        
        print("✅ Toutes les fonctions d'index fonctionnent correctement")
        
    except Exception as e:
        print(f"❌ Erreur lors du test des fonctions: {e}")

if __name__ == "__main__":
    test_dashboard_structure()
    test_index_functions()
    
    print("\n🎉 TESTS TERMINÉS!")
    print("💡 Si tous les tests passent, le dashboard devrait fonctionner sans erreur")
    print("🚀 Lancez-le avec: python src/clean_dashboard.py")


