#!/usr/bin/env python3
"""
Simple test script to verify dashboard components work correctly.
"""

import sys
import os

# Add src to path
sys.path.append('src')

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Test des imports...")
    
    try:
        import dash
        print("✅ dash imported")
    except ImportError as e:
        print(f"❌ dash import failed: {e}")
        return False
    
    try:
        from io_handler import DataLoader
        print("✅ io_handler imported")
    except ImportError as e:
        print(f"❌ io_handler import failed: {e}")
        return False
    
    try:
        from point_detector import KeyPointDetector
        print("✅ point_detector imported")
    except ImportError as e:
        print(f"⚠️ point_detector import failed: {e}")
        print("   (This is optional, dashboard will still work)")
    
    try:
        import pandas as pd
        import plotly.graph_objs as go
        print("✅ pandas and plotly imported")
    except ImportError as e:
        print(f"❌ pandas/plotly import failed: {e}")
        return False
    
    return True

def test_data_loader():
    """Test the data loader functionality"""
    print("\n🧪 Test du DataLoader...")
    
    try:
        from io_handler import DataLoader
        import pandas as pd
        import numpy as np
        
        # Create test data
        time = np.arange(0, 10, 0.01)
        cop_ap = 5 * np.sin(2 * np.pi * 0.5 * time) + np.random.normal(0, 0.5, len(time))
        cop_ml = 3 * np.cos(2 * np.pi * 0.3 * time) + np.random.normal(0, 0.3, len(time))
        
        data = pd.DataFrame({
            'Time': time,
            'COP AP': cop_ap,
            'COP ML': cop_ml
        })
        
        # Save test file
        test_file = "data/raw/test_data.xlsx"
        os.makedirs(os.path.dirname(test_file), exist_ok=True)
        data.to_excel(test_file, index=False)
        
        # Test DataLoader
        loader = DataLoader(test_file, config_path="config/settings.yaml")
        df = loader.load_data()
        
        print(f"✅ DataLoader test successful")
        print(f"📊 Loaded data shape: {df.shape}")
        print(f"📊 Columns: {list(df.columns)}")
        
        return True
        
    except Exception as e:
        print(f"❌ DataLoader test failed: {e}")
        return False

def test_dashboard_components():
    """Test dashboard component creation"""
    print("\n🧪 Test des composants du dashboard...")
    
    try:
        import dash
        from dash import dcc, html
        
        # Test basic components
        app = dash.Dash(__name__)
        
        # Test layout creation
        layout = html.Div([
            html.H2("Test Dashboard"),
            dcc.Upload(id='upload-data'),
            dcc.Graph(id='graph-output')
        ])
        
        print("✅ Dashboard components created successfully")
        return True
        
    except Exception as e:
        print(f"❌ Dashboard component test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Test du système de dashboard")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_data_loader,
        test_dashboard_components
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"📊 Résultats: {passed}/{total} tests réussis")
    
    if passed == total:
        print("✅ Tous les tests sont passés! Le dashboard devrait fonctionner.")
        print("\n🎯 Pour lancer le dashboard:")
        print("   python run_dashboard.py")
        print("   Puis ouvrez: http://127.0.0.1:8050")
    else:
        print("❌ Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")

if __name__ == "__main__":
    main() 