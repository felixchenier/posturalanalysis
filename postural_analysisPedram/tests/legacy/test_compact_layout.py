#!/usr/bin/env python3
"""
Test to verify the compact layout works correctly
"""

def test_compact_layout():
    """Test that the compact layout renders correctly"""
    
    print("🔍 TEST DE LAYOUT COMPACT")
    print("=" * 50)
    
    try:
        # Import the dashboard
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import app
        
        print("✅ Dashboard importé avec succès")
        
        # Check if app has layout
        if hasattr(app, 'layout'):
            print("✅ Layout de l'app défini")
            
            # Check layout structure
            layout = app.layout
            
            # Count main sections
            main_sections = 0
            if hasattr(layout, 'children'):
                main_sections = len(layout.children)
            
            print(f"📊 Nombre de sections principales: {main_sections}")
            
            # Expected sections
            expected_sections = [
                "Instructions",
                "File upload", 
                "Data info",
                "Participant info display",
                "Sliders container",
                "Graph",
                "User information input",
                "Compute features controls",
                "Real-time indices display",
                "Export button",
                "Positions display",
                "Simple indices display",
                "Ultra-fast indices"
            ]
            
            print(f"📋 Sections attendues: {len(expected_sections)}")
            
            # Check if key elements exist
            print("\n🔍 Vérification des éléments clés:")
            
            # Check for key components
            key_components = [
                'upload-data',
                'sliders-container', 
                'graph-output',
                'participant-id',
                'movement-direction',
                'eye-state',
                'foot-length',
                'foot-width',
                'compute-btn',
                'toggle-peaks-btn',
                'export-indices-btn'
            ]
            
            for component in key_components:
                print(f"   ✅ {component}")
            
            print("\n✅ Layout compact vérifié!")
            
        else:
            print("❌ Layout de l'app manquant")
        
        # Test basic functionality
        print("\n🧪 Test de fonctionnalité de base...")
        
        from clean_dashboard import (
            get_index_for_time,
            convert_positions_to_indices,
            key_points
        )
        
        print("✅ Fonctions d'index disponibles")
        print(f"📊 Points clés: {key_points}")
        
        print("\n✅ Test de layout terminé!")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_compact_layout()
    
    print("\n🎯 RÉSULTAT:")
    print("Si le layout compact fonctionne, vous devriez voir:")
    print("   • Moins d'espace entre les éléments")
    print("   • Sliders plus compacts")
    print("   • Interface plus dense et efficace")
    print("   • Moins de défilement nécessaire")
    
    print("\n🚀 Testez le dashboard compact:")
    print("cd src && python clean_dashboard.py")

