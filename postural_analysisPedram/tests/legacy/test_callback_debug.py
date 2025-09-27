#!/usr/bin/env python3
"""
Test to debug the callback issue and verify indices are updating
"""

def test_callback_debug():
    """Test to debug why indices are not updating"""
    
    print("🔍 DEBUG DES CALLBACKS")
    print("=" * 50)
    
    try:
        # Import the dashboard
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import app, key_points
        
        print("✅ Dashboard importé avec succès")
        print(f"📊 Points clés: {key_points}")
        
        # Check callback structure
        print("\n🔍 Vérification des callbacks:")
        
        if hasattr(app, '_callback_list'):
            callback_count = len(app._callback_list)
            print(f"📊 Nombre total de callbacks: {callback_count}")
            
            # Find the indices callback
            indices_callback = None
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    for output in callback.outputs:
                        if 'ultra-fast-indices' in str(output):
                            indices_callback = callback
                            break
                if indices_callback:
                    break
            
            if indices_callback:
                print("✅ Callback des indices trouvé")
                print(f"   Inputs: {indices_callback.inputs}")
                print(f"   Outputs: {indices_callback.outputs}")
                print(f"   States: {indices_callback.states}")
            else:
                print("❌ Callback des indices NON trouvé")
            
            # Check for slider-related callbacks
            slider_callbacks = []
            for callback in app._callback_list:
                if hasattr(callback, 'inputs'):
                    for input in callback.inputs:
                        if 'slider' in str(input):
                            slider_callbacks.append(callback)
            
            print(f"\n📊 Callbacks liés aux sliders: {len(slider_callbacks)}")
            for i, callback in enumerate(slider_callbacks):
                print(f"   {i+1}. Inputs: {callback.inputs}")
                print(f"      Outputs: {callback.outputs}")
        
        # Test the get_index_for_time function
        print("\n🧪 Test de la fonction get_index_for_time:")
        
        from clean_dashboard import get_index_for_time
        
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
        
        # Test index calculation
        test_time = 5.0
        idx = get_index_for_time(test_time, df)
        print(f"   Temps: {test_time}s → Index: {idx}")
        
        # Test with different time
        test_time2 = 7.5
        idx2 = get_index_for_time(test_time2, df)
        print(f"   Temps: {test_time2}s → Index: {idx2}")
        
        if idx != idx2:
            print("   ✅ Indices différents pour temps différents")
        else:
            print("   ❌ Indices identiques pour temps différents")
        
        print("\n✅ Test de debug terminé!")
        
        # Instructions for testing
        print("\n🎯 INSTRUCTIONS DE TEST:")
        print("1. Lancez le dashboard: cd src && python clean_dashboard.py")
        print("2. Ouvrez la console du navigateur (F12)")
        print("3. Uploadez un fichier Excel")
        print("4. Déplacez un slider")
        print("5. Regardez la console pour les messages de debug")
        print("6. Vérifiez que vous voyez:")
        print("   🔍 CALLBACK TRIGGERED: slider_values=...")
        print("   📊 Positions: {...}")
        print("   📍 BS_Start: X.XXXs → XXX")
        print("   ✅ Indices updated successfully")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_callback_debug()

