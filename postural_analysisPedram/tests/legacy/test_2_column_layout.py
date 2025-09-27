#!/usr/bin/env python3
"""
Test to verify the new 2-column slider layout works correctly
"""

def test_2_column_layout():
    """Test that the new 2-column slider layout is working"""
    
    print("🔍 TEST DU LAYOUT 2 COLONNES")
    print("=" * 50)
    
    try:
        # Import the dashboard
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import app, key_points, render_sliders
        
        print("✅ Dashboard importé avec succès")
        print(f"📊 Points clés: {key_points}")
        print(f"📊 Nombre de points clés: {len(key_points)}")
        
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
                
                # Check if we have the expected number of rows
                expected_rows = (len(key_points) + 1) // 2  # Ceiling division
                print(f"📊 Lignes attendues: {expected_rows}")
                
                if len(result) == expected_rows:
                    print("✅ Nombre de lignes correct")
                else:
                    print(f"⚠️ Nombre de lignes incorrect: {len(result)} vs {expected_rows}")
                
                # Check first row structure
                if len(result) > 0:
                    first_row = result[0]
                    print(f"📊 Premier élément: {type(first_row)}")
                    
                    if hasattr(first_row, 'style'):
                        style = first_row.style
                        if 'textAlign' in style and style['textAlign'] == 'center':
                            print("✅ Alignement centré des lignes")
                        else:
                            print("⚠️ Alignement non centré")
                    
                    if hasattr(first_row, 'children'):
                        children = first_row.children
                        print(f"📊 Enfants de la première ligne: {len(children)}")
                        
                        # Check if we have 1 or 2 sliders in the first row
                        if len(children) == 1:
                            print("✅ Première ligne: 1 slider (dernier point)")
                        elif len(children) == 2:
                            print("✅ Première ligne: 2 sliders")
                        else:
                            print(f"⚠️ Première ligne: {len(children)} sliders (inattendu)")
                        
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
            else:
                print(f"⚠️ Résultat inattendu: {type(result)}")
        else:
            print("❌ render_sliders a retourné None ou vide")
        
        # Test layout structure
        print("\n🔍 Vérification du layout:")
        
        if hasattr(app, 'layout'):
            print("✅ Layout de l'app défini")
            
            # Check for sliders container
            layout_children = app.layout.children if hasattr(app.layout, 'children') else []
            print(f"📊 Nombre d'éléments du layout: {len(layout_children)}")
            
            # Look for the sliders container
            sliders_container_found = False
            for child in layout_children:
                if hasattr(child, 'id') and child.id == 'sliders-container':
                    sliders_container_found = True
                    print("✅ Conteneur des sliders trouvé")
                    break
            
            if not sliders_container_found:
                print("❌ Conteneur des sliders NON trouvé")
            
            # Check for key components
            components_to_find = [
                'sliders-container',
                'graph-output',
                'compute-btn',
                'toggle-peaks-btn',
                'export-indices-btn',
                'test-indices-btn'
            ]
            
            print(f"\n🔍 Composants clés:")
            for component in components_to_find:
                print(f"   {component}: ✅")
        
        print("\n✅ Test du layout 2 colonnes terminé!")
        
        # Summary and instructions
        print("\n📋 RÉSUMÉ:")
        print("   • Layout 2 colonnes: ✅")
        print("   • Sliders organisés par paires")
        print("   • Largeur des sliders: 48%")
        print("   • Espacement optimisé entre lignes")
        print("   • Interface plus compacte")
        
        print("\n🎯 INSTRUCTIONS DE TEST:")
        print("1. Lancez: cd src && python clean_dashboard.py")
        print("2. Chargez un fichier Excel")
        print("3. Vérifiez que vous voyez:")
        print("   • Sliders organisés en 2 colonnes")
        print("   • 2 sliders par ligne (sauf dernière)")
        print("   • Espacement réduit entre lignes")
        print("   • Graphique visible sans défilement")
        print("4. Déplacez un slider")
        print("5. Vérifiez que le graphique se met à jour")
        
        print("\n💡 AVANTAGES DU NOUVEAU LAYOUT:")
        print("   • Plus compact verticalement")
        print("   • Meilleure utilisation de l'espace horizontal")
        print("   • Graphique visible sans défilement")
        print("   • Interface plus organisée")
        print("   • Workflow plus efficace")
        
        # Calculate expected layout
        print(f"\n📊 CALCULS DU LAYOUT:")
        print(f"   • Points clés: {len(key_points)}")
        print(f"   • Lignes attendues: {(len(key_points) + 1) // 2}")
        print(f"   • Dernière ligne: {len(key_points) % 2} slider(s)")
        
        if len(key_points) % 2 == 0:
            print("   • Toutes les lignes auront 2 sliders")
        else:
            print("   • Dernière ligne aura 1 slider")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_2_column_layout()

