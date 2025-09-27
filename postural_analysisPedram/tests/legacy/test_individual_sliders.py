#!/usr/bin/env python3
"""
Test to verify the individual slider callback approach
"""

def test_individual_sliders():
    """Test that individual slider callbacks are working"""
    
    print("🔍 TEST DES SLIDERS INDIVIDUELS")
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
            
            # Find the individual slider callback
            individual_callback = None
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    for output in callback.outputs:
                        if 'ultra-fast-indices' in str(output):
                            individual_callback = callback
                            break
                if individual_callback:
                    break
            
            if individual_callback:
                print("✅ Callback des sliders individuels trouvé")
                print(f"   Inputs: {individual_callback.inputs}")
                print(f"   Outputs: {individual_callback.outputs}")
                
                # Check if it has the right number of inputs
                expected_inputs = len(key_points)
                actual_inputs = len(individual_callback.inputs)
                print(f"   📊 Inputs attendus: {expected_inputs} (nombre de points clés)")
                print(f"   📊 Inputs réels: {actual_inputs}")
                
                if actual_inputs == expected_inputs:
                    print("   ✅ Nombre d'inputs correct")
                else:
                    print("   ❌ Nombre d'inputs incorrect")
                
            else:
                print("❌ Callback des sliders individuels NON trouvé")
            
            # Show all callbacks for debugging
            print(f"\n📋 Tous les callbacks:")
            for i, callback in enumerate(app._callback_list):
                if hasattr(callback, 'outputs'):
                    print(f"   {i+1}. Outputs: {callback.outputs}")
                    if hasattr(callback, 'inputs'):
                        print(f"      Inputs: {callback.inputs}")
        
        # Test basic functionality
        print("\n🧪 Test de fonctionnalité de base...")
        
        from clean_dashboard import (
            get_index_for_time,
            convert_positions_to_indices
        )
        
        print("✅ Fonctions d'index disponibles")
        
        print("\n✅ Test des sliders individuels terminé!")
        
        # Instructions for testing
        print("\n🎯 INSTRUCTIONS DE TEST:")
        print("1. Lancez: cd src && python clean_dashboard.py")
        print("2. Ouvrez la console du navigateur (F12)")
        print("3. Uploadez un fichier Excel")
        print("4. Déplacez n'importe quel slider")
        print("5. Vérifiez que vous voyez dans la console:")
        print("   🔍 INDIVIDUAL SLIDER CALLBACK:")
        print("   Start: X.XXX")
        print("   BS_Start: X.XXX")
        print("   BS_Peak: X.XXX")
        print("   etc...")
        print("6. Vérifiez que la zone 'Test Individuel - Sliders' se met à jour")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_individual_sliders()

