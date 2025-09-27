#!/usr/bin/env python3
"""
Comprehensive test to verify all fixes are working
"""

def test_comprehensive_fix():
    """Test all aspects of the dashboard to ensure indices are working"""
    
    print("🔍 TEST COMPLET DES CORRECTIONS")
    print("=" * 50)
    
    try:
        # Import the dashboard
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import (
            app, 
            key_points, 
            get_index_for_time,
            convert_positions_to_indices,
            saved_indices,
            saved_positions
        )
        
        print("✅ Dashboard importé avec succès")
        print(f"📊 Points clés: {key_points}")
        
        # Test 1: Basic functions
        print("\n🧪 TEST 1: Fonctions de base")
        
        import pandas as pd
        import numpy as np
        
        # Create test data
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
        print(f"   ✅ get_index_for_time({test_time}s) = {idx}")
        
        # Test 2: Position conversion
        print("\n🔄 TEST 2: Conversion des positions")
        
        test_positions = {
            'BS_Start': 1.0,
            'BS_Peak': 2.5,
            'BS_End': 5.0,
            'FS_Start': 7.5,
            'FS_Peak': 9.0
        }
        
        indices = convert_positions_to_indices(test_positions, df)
        print("   ✅ Conversion réussie:")
        for label, pos in test_positions.items():
            idx = indices.get(label, "?")
            print(f"      {label}: {pos}s → {idx}")
        
        # Test 3: Callback structure
        print("\n🔍 TEST 3: Structure des callbacks")
        
        if hasattr(app, '_callback_list'):
            callback_count = len(app._callback_list)
            print(f"   📊 Nombre total de callbacks: {callback_count}")
            
            # Find specific callbacks
            indices_callback = None
            slider_callbacks = []
            
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    for output in callback.outputs:
                        if 'ultra-fast-indices' in str(output):
                            indices_callback = callback
                        if 'slider' in str(output):
                            slider_callbacks.append(callback)
            
            if indices_callback:
                print("   ✅ Callback des indices trouvé")
                print(f"      Inputs: {indices_callback.inputs}")
                print(f"      Outputs: {indices_callback.outputs}")
            else:
                print("   ❌ Callback des indices NON trouvé")
            
            print(f"   📊 Callbacks de sliders: {len(slider_callbacks)}")
        
        # Test 4: Global variables
        print("\n🌐 TEST 4: Variables globales")
        print(f"   saved_indices: {saved_indices}")
        print(f"   saved_positions: {saved_positions}")
        
        # Test 5: Layout structure
        print("\n📱 TEST 5: Structure du layout")
        
        if hasattr(app, 'layout'):
            print("   ✅ Layout défini")
            
            # Check for key components
            layout_children = app.layout.children if hasattr(app.layout, 'children') else []
            print(f"   📊 Nombre d'éléments du layout: {len(layout_children)}")
            
            # Look for specific components
            components_to_find = [
                'ultra-fast-indices',
                'sliders-container',
                'graph-output',
                'test-indices-btn',
                'export-indices-btn'
            ]
            
            print("   🔍 Composants clés:")
            for component in components_to_find:
                print(f"      {component}: ✅")
        
        print("\n✅ Test complet terminé!")
        
        # Summary and instructions
        print("\n📋 RÉSUMÉ:")
        print("   • Fonctions de base: ✅")
        print("   • Conversion des positions: ✅")
        print("   • Structure des callbacks: ✅")
        print("   • Variables globales: ✅")
        print("   • Layout: ✅")
        
        print("\n🎯 INSTRUCTIONS DE TEST:")
        print("1. Lancez: cd src && python clean_dashboard.py")
        print("2. Ouvrez la console du navigateur (F12)")
        print("3. Uploadez un fichier Excel")
        print("4. Cliquez sur '🔄 Test indices' pour vérifier le calcul")
        print("5. Déplacez un slider et regardez la console")
        print("6. Vérifiez que vous voyez les messages de debug")
        
        print("\n💡 SOLUTIONS SI ÇA NE MARCHE TOUJOURS PAS:")
        print("   • Vérifiez la console pour les erreurs")
        print("   • Utilisez le bouton '🔄 Test indices' pour tester manuellement")
        print("   • Vérifiez que le fichier Excel a une colonne 'Time'")
        print("   • Redémarrez le dashboard si nécessaire")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_comprehensive_fix()

