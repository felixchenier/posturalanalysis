#!/usr/bin/env python3
"""
Test to verify no duplicate callback outputs in the dashboard
"""

def test_callback_duplicates():
    """Test that there are no duplicate callback outputs"""
    
    print("🔍 TEST DE VÉRIFICATION DES CALLBACKS")
    print("=" * 50)
    
    try:
        # Try to import the dashboard
        print("📥 Import du dashboard...")
        import sys
        import os
        
        # Add src to path
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from clean_dashboard import app
        
        print("✅ Dashboard importé avec succès")
        
        # Check for duplicate outputs
        print("\n🔍 Vérification des callbacks...")
        
        if hasattr(app, '_callback_list'):
            callback_count = len(app._callback_list)
            print(f"📊 Nombre total de callbacks: {callback_count}")
            
            # Collect all outputs
            outputs = []
            for callback in app._callback_list:
                if hasattr(callback, 'outputs'):
                    outputs.extend(callback.outputs)
            
            print(f"📊 Nombre total de sorties: {len(outputs)}")
            
            # Check for duplicates
            unique_outputs = set()
            duplicates = []
            
            for output in outputs:
                if output in unique_outputs:
                    duplicates.append(output)
                else:
                    unique_outputs.add(output)
            
            if duplicates:
                print(f"❌ CALLBACKS EN DOUBLE DÉTECTÉS:")
                for dup in duplicates:
                    print(f"   - {dup}")
                print("\n💡 SOLUTIONS:")
                print("   • Supprimer les callbacks en double")
                print("   • Consolider les fonctionnalités")
                print("   • Utiliser des IDs uniques")
            else:
                print("✅ AUCUN CALLBACK EN DOUBLE DÉTECTÉ")
                print("🎉 Le dashboard devrait fonctionner sans erreur!")
            
            # Show all outputs
            print(f"\n📋 Toutes les sorties:")
            for i, output in enumerate(outputs):
                print(f"   {i+1}. {output}")
                
        else:
            print("⚠️ Impossible de vérifier les callbacks")
        
        # Test basic functionality
        print("\n🧪 Test de fonctionnalité de base...")
        
        # Check if key functions exist
        from clean_dashboard import (
            get_index_for_time,
            convert_positions_to_indices,
            save_positions_to_variable
        )
        
        print("✅ Fonctions d'index disponibles")
        
        # Check if app has layout
        if hasattr(app, 'layout'):
            print("✅ Layout de l'app défini")
        else:
            print("❌ Layout de l'app manquant")
        
        print("\n✅ Test de vérification terminé!")
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        print("💡 Assurez-vous que le fichier clean_dashboard.py est dans le dossier src/")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("💡 Vérifiez que toutes les modifications ont été appliquées")

if __name__ == "__main__":
    test_callback_duplicates()
    
    print("\n🎯 RÉSULTAT:")
    print("Si aucun callback en double n'est détecté, le dashboard devrait fonctionner!")
    print("Lancez-le avec: python src/clean_dashboard.py")

