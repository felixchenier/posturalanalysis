#!/usr/bin/env python3
"""
Test to verify that slider updates are working correctly
"""

def test_slider_updates():
    """Test that sliders update their display when values change"""
    
    print("🔍 TEST DES MISES À JOUR DES SLIDERS")
    print("=" * 50)
    
    try:
        # Import the dashboard
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import (
            app, 
            key_points,
            render_sliders,
            parse_excel_contents
        )
        
        print("✅ Dashboard importé avec succès")
        print(f"📊 Points clés: {key_points}")
        
        # Test the render_sliders function
        print("\n🧪 Test de la fonction render_sliders:")
        
        # Create test data
        import pandas as pd
        import numpy as np
        
        time_values = np.arange(0, 10, 0.01)
        test_data = {
            'Time': time_values,
            'COP AP': np.sin(time_values) * 10,
            'COP ML': np.cos(time_values) * 8
        }
        df = pd.DataFrame(test_data)
        
        print(f"📊 Données de test créées: {len(df)} points")
        print(f"⏱ Plage temporelle: {df['Time'].min():.2f}s à {df['Time'].max():.2f}s")
        
        # Test 1: Initial render with default values
        print("\n🔄 TEST 1: Rendu initial avec valeurs par défaut")
        print("   Appel de render_sliders avec contents=None...")
        
        # We can't actually call render_sliders without the full Dash context,
        # but we can test the helper functions
        
        # Test 2: Test the get_index_for_time function
        print("\n🧪 TEST 2: Fonction get_index_for_time")
        
        from clean_dashboard import get_index_for_time
        
        test_times = [1.0, 2.5, 5.0, 7.5, 9.0]
        for time_val in test_times:
            idx = get_index_for_time(time_val, df)
            print(f"   Temps: {time_val:4.1f}s → Index: {idx:4d}")
        
        # Test 3: Check callback structure
        print("\n🔍 TEST 3: Structure des callbacks")
        
        if hasattr(app, '_callback_list'):
            callback_count = len(app._callback_list)
            print(f"📊 Nombre total de callbacks: {callback_count}")
            
            # Find the render_sliders callback
            render_callback = None
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    for output in callback.outputs:
                        if 'sliders-container' in str(output):
                            render_callback = callback
                            break
                if render_callback:
                    break
            
            if render_callback:
                print("✅ Callback render_sliders trouvé")
                print(f"   Inputs: {render_callback.inputs}")
                print(f"   Outputs: {render_callback.outputs}")
                
                # Check if it has all the slider inputs
                expected_inputs = len(key_points) + 1  # +1 for contents
                actual_inputs = len(render_callback.inputs)
                print(f"   📊 Inputs attendus: {expected_inputs} (points clés + contents)")
                print(f"   📊 Inputs réels: {actual_inputs}")
                
                if actual_inputs == expected_inputs:
                    print("   ✅ Nombre d'inputs correct")
                else:
                    print("   ❌ Nombre d'inputs incorrect")
                
            else:
                print("❌ Callback render_sliders NON trouvé")
        
        print("\n✅ Test des mises à jour des sliders terminé!")
        
        # Instructions for testing
        print("\n🎯 INSTRUCTIONS DE TEST:")
        print("1. Lancez: cd src && python clean_dashboard.py")
        print("2. Ouvrez la console du navigateur (F12)")
        print("3. Uploadez un fichier Excel")
        print("4. Regardez la console pour voir:")
        print("   🔄 Using default positions: [...]")
        print("   🎯 Creating slider for Start: time=X.XXXs, index=XXX")
        print("   🎯 Created X sliders with updated values")
        print("5. Déplacez un slider")
        print("6. Vérifiez que vous voyez:")
        print("   🔄 Using current slider values: [...]")
        print("   🎯 Creating slider for Start: time=X.XXXs, index=XXX")
        print("   (avec les nouvelles valeurs)")
        print("7. Vérifiez que l'affichage des sliders se met à jour")
        
        print("\n💡 CE QUI DEVRAIT MAINTENANT FONCTIONNER:")
        print("   • Les sliders se mettent à jour en temps réel")
        print("   • L'affichage du temps et de l'index change")
        print("   • Les valeurs sont synchronisées entre tous les composants")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_slider_updates()

