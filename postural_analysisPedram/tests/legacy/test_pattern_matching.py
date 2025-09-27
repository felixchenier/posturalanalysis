#!/usr/bin/env python3
"""
Test to verify the pattern matching approach works correctly
"""

def test_pattern_matching():
    """Test that pattern matching callbacks are working"""
    
    print("🔍 TEST DU PATTERN MATCHING")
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
            
            # Find the pattern matching callbacks
            pattern_callbacks = []
            for callback in app._callback_list:
                if hasattr(callback, 'inputs'):
                    for input in callback.inputs:
                        if 'slider' in str(input) and 'ALL' in str(input):
                            pattern_callbacks.append(callback)
            
            print(f"📊 Callbacks avec pattern matching: {len(pattern_callbacks)}")
            
            for i, callback in enumerate(pattern_callbacks):
                print(f"   {i+1}. Inputs: {callback.inputs}")
                print(f"      Outputs: {callback.outputs}")
            
            # Find specific callbacks
            render_callback = None
            test_callback = None
            
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    for output in callback.outputs:
                        if 'sliders-container' in str(output):
                            render_callback = callback
                        elif 'ultra-fast-indices' in str(output):
                            test_callback = callback
            
            if render_callback:
                print("\n✅ Callback render_sliders trouvé")
                print(f"   Inputs: {render_callback.inputs}")
                print(f"   Outputs: {render_callback.outputs}")
                
                # Check if it has the right pattern
                has_slider_pattern = any('slider' in str(input) and 'ALL' in str(input) for input in render_callback.inputs)
                if has_slider_pattern:
                    print("   ✅ Pattern matching des sliders correct")
                else:
                    print("   ❌ Pattern matching des sliders manquant")
            
            if test_callback:
                print("\n✅ Callback test des sliders trouvé")
                print(f"   Inputs: {test_callback.inputs}")
                print(f"   Outputs: {test_callback.outputs}")
                
                # Check if it has the right pattern
                has_slider_pattern = any('slider' in str(input) and 'ALL' in str(input) for input in test_callback.inputs)
                if has_slider_pattern:
                    print("   ✅ Pattern matching des sliders correct")
                else:
                    print("   ❌ Pattern matching des sliders manquant")
        
        # Test basic functionality
        print("\n🧪 Test de fonctionnalité de base...")
        
        from clean_dashboard import (
            get_index_for_time,
            convert_positions_to_indices
        )
        
        print("✅ Fonctions d'index disponibles")
        
        print("\n✅ Test du pattern matching terminé!")
        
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
        print("8. Vérifiez que la zone 'Test Pattern Matching - Sliders' se met à jour")
        
        print("\n💡 CE QUI DEVRAIT MAINTENANT FONCTIONNER:")
        print("   • Plus d'erreur 'nonexistent object'")
        print("   • Les sliders se mettent à jour en temps réel")
        print("   • L'affichage du temps et de l'index change")
        print("   • Pattern matching fonctionne correctement")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_pattern_matching()

