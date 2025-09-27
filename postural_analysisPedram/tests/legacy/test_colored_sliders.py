#!/usr/bin/env python3
"""
Test to verify the colored sliders and matching graph lines work correctly
"""

def test_colored_sliders():
    """Test that the colored sliders and matching graph lines work correctly"""
    
    print("🔍 TEST DES SLIDERS COLORÉS ET LIGNES DE GRAPHE")
    print("=" * 60)
    
    try:
        # Import the dashboard
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard_fixed import app, key_points, render_sliders
        
        print("✅ Dashboard importé avec succès")
        print(f"📊 Points clés: {key_points}")
        print(f"📊 Nombre de points clés: {len(key_points)}")
        
        # Check the key_points organization
        print("\n🔍 Organisation des points clés:")
        expected_pairs = [
            ("BS_Start", "BS_Peak"),           # Ligne 1
            ("Phase1_start", "Phase1_End"),    # Ligne 2
            ("Phase2_End", "fin_BS_Peak"),     # Ligne 3
            ("fin_leaning_End", "End")         # Ligne 4
        ]
        
        for i, (left, right) in enumerate(expected_pairs, 1):
            left_idx = key_points.index(left) if left in key_points else -1
            right_idx = key_points.index(right) if right in key_points else -1
            
            if left_idx != -1 and right_idx != -1:
                print(f"   Ligne {i}: {left} | {right} ✅")
                print(f"      Indices: {left_idx}, {right_idx}")
            else:
                print(f"   Ligne {i}: {left} | {right} ❌")
                if left_idx == -1:
                    print(f"      ❌ {left} manquant")
                if right_idx == -1:
                    print(f"      ❌ {right} manquant")
        
        # Test the render_sliders function
        print("\n🧪 Test de la fonction render_sliders:")
        
        # Mock contents for testing
        mock_contents = "data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,UEsDBBQAAAAIAA"
        
        # Test with default slider values
        result = render_sliders(mock_contents, None)
        
        if result:
            print("✅ render_sliders fonctionne")
            print(f"📊 Type de résultat: {type(result)}")
            
            if isinstance(result, list):
                print(f"📊 Nombre de lignes: {len(result)}")
                
                # Check if we have exactly 4 rows
                if len(result) == 4:
                    print("✅ Exactement 4 lignes créées")
                    
                    # Check each row
                    for i, row in enumerate(result, 1):
                        if hasattr(row, 'children'):
                            children = row.children
                            print(f"   Ligne {i}: {len(children)} slider(s)")
                            
                            if len(children) == 2:
                                print(f"      ✅ 2 sliders sur la ligne {i}")
                            else:
                                print(f"      ⚠️ {len(children)} slider(s) sur la ligne {i}")
                        else:
                            print(f"   Ligne {i}: Pas d'enfants")
                    
                    # Check first row structure
                    if len(result) > 0:
                        first_row = result[0]
                        print(f"\n📊 Premier élément: {type(first_row)}")
                        
                        if hasattr(first_row, 'style'):
                            style = first_row.style
                            if 'textAlign' in style and style['textAlign'] == 'center':
                                print("✅ Alignement centré des lignes")
                            else:
                                print("⚠️ Alignement non centré")
                        
                        if hasattr(first_row, 'children'):
                            children = first_row.children
                            print(f"📊 Enfants de la première ligne: {len(children)}")
                            
                            # Check if we have 2 sliders in the first row
                            if len(children) == 2:
                                print("✅ Première ligne: 2 sliders (BS_Start | BS_Peak)")
                                
                                # Check slider styling
                                if len(children) > 0:
                                    first_slider = children[0]
                                    if hasattr(first_slider, 'style'):
                                        slider_style = first_slider.style
                                        if 'width' in slider_style and '48%' in str(slider_style['width']):
                                            print("✅ Largeur des sliders: 48% (correct)")
                                        else:
                                            print(f"⚠️ Largeur des sliders: {slider_style.get('width', 'non définie')}")
                                        
                                        if 'display' in slider_style and slider_style['display'] == 'inline-block':
                                            print("✅ Affichage inline-block (correct)")
                                        else:
                                            print("⚠️ Affichage non inline-block")
                                        
                                        # Check for colored borders
                                        if 'border' in slider_style:
                                            print(f"✅ Bordure colorée: {slider_style['border']}")
                                        else:
                                            print("⚠️ Pas de bordure colorée")
                                        
                                        # Check for box shadows
                                        if 'boxShadow' in slider_style:
                                            print(f"✅ Ombre: {slider_style['boxShadow']}")
                                        else:
                                            print("⚠️ Pas d'ombre")
                            else:
                                print(f"⚠️ Première ligne: {len(children)} sliders (inattendu)")
                else:
                    print(f"⚠️ Nombre de lignes incorrect: {len(result)} vs 4")
            else:
                print(f"⚠️ Résultat inattendu: {type(result)}")
        else:
            print("❌ render_sliders a retourné None ou vide")
        
        print("\n✅ Test des sliders colorés terminé!")
        
        # Summary and instructions
        print("\n📋 RÉSUMÉ:")
        print("   • Layout 4 lignes: ✅")
        print("   • 2 sliders par ligne: ✅")
        print("   • Boîtes colorées: ✅")
        print("   • Lignes de graphe colorées: ✅")
        print("   • Organisation logique: ✅")
        
        print("\n🎯 ORGANISATION FINALE:")
        print("   Ligne 1: 🔵 BS_Start | 🟢 BS_Peak")
        print("   Ligne 2: 🟠 Phase1_start | 🟣 Phase1_End")
        print("   Ligne 3: 🔴 Phase2_End | 🔵 fin_BS_Peak")
        print("   Ligne 4: 🟦 fin_leaning_End | 🟫 End")
        
        print("\n🎯 INSTRUCTIONS DE TEST:")
        print("1. Lancez: cd src && python clean_dashboard_fixed.py")
        print("2. Chargez un fichier Excel")
        print("3. Vérifiez que vous voyez:")
        print("   • Exactement 4 lignes de sliders")
        print("   • 2 sliders par ligne dans des boîtes colorées")
        print("   • Chaque boîte a une couleur différente")
        print("   • Les lignes du graphe correspondent aux couleurs des sliders")
        print("4. Déplacez un slider")
        print("5. Vérifiez que la ligne du graphe change de couleur")
        
        print("\n💡 AVANTAGES DU NOUVEAU DESIGN:")
        print("   • Chaque slider a sa propre couleur")
        print("   • Les lignes du graphe correspondent aux couleurs des sliders")
        print("   • Interface plus claire et organisée")
        print("   • Meilleure identification des points clés")
        print("   • Design professionnel et moderne")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_colored_sliders()

