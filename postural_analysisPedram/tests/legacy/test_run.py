#!/usr/bin/env python3
"""Simple test runner for the dashboard."""

import sys
import os

# Add project to path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

def test_imports():
    """Test all imports."""
    print("🧪 Testing imports...")
    
    try:
        from src.core.config import DashboardConfig
        print("✅ DashboardConfig imported")
        
        from src.data.models import ParticipantInfo
        from src.data.manager import DataManager
        print("✅ Data classes imported")
        
        from src.analysis.phase_manager import PhaseLineManager
        from src.analysis.feature_calculator import FeatureCalculator
        from src.analysis.multi_condition import MultiConditionAnalyzer
        print("✅ Analysis classes imported")
        
        from src.export.excel_exporter import AdvancedExcelExporter
        print("✅ Export classes imported")
        
        from src.ui.dashboard_ui import DashboardUI
        print("✅ UI classes imported")
        
        from src.app.dashboard import ObjectOrientedDashboard
        print("✅ Main dashboard imported")
        
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_dashboard_creation():
    """Test dashboard creation."""
    print("\n🏗️ Testing dashboard creation...")
    
    try:
        from src.app.dashboard import ObjectOrientedDashboard
        
        # Create dashboard
        dashboard = ObjectOrientedDashboard()
        print("✅ Dashboard created successfully")
        
        # Check components
        print(f"   📊 Config: {dashboard.config}")
        print(f"   📁 Data Manager: {dashboard.data_manager}")
        print(f"   📍 Phase Manager: {dashboard.phase_manager}")
        print(f"   🧮 Feature Calculator: {dashboard.feature_calculator}")
        print(f"   📤 Excel Exporter: {dashboard.excel_exporter}")
        print(f"   🎨 UI: {dashboard.ui}")
        print(f"   🌐 App: {dashboard.app}")
        
        return True
        
    except Exception as e:
        print(f"❌ Dashboard creation error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_dependencies():
    """Check required dependencies."""
    print("\n📦 Checking dependencies...")
    
    dependencies = [
        'dash', 'plotly', 'pandas', 'numpy', 'yaml', 'openpyxl'
    ]
    
    missing = []
    for dep in dependencies:
        try:
            if dep == 'yaml':
                import yaml
            else:
                __import__(dep)
            print(f"✅ {dep} available")
        except ImportError:
            print(f"❌ {dep} missing")
            missing.append(dep)
    
    if missing:
        print(f"\n⚠️ Missing dependencies: {', '.join(missing)}")
        print("Install with: pip install " + " ".join(missing))
        return False
    
    return True

def main():
    """Main test function."""
    print("🚀 Postural Analysis Dashboard - Test Runner")
    print("=" * 50)
    
    # Check dependencies
    deps_ok = check_dependencies()
    if not deps_ok:
        return
    
    # Test imports
    imports_ok = test_imports()
    if not imports_ok:
        return
    
    # Test dashboard creation
    dashboard_ok = test_dashboard_creation()
    if not dashboard_ok:
        return
    
    print("\n" + "=" * 50)
    print("✅ All tests passed!")
    print("🎯 Dashboard is ready to run!")
    print("\nTo start the dashboard:")
    print("  python src/main.py")
    print("  or")
    print("  python test_run.py --run")
    
    # Check if user wants to run
    if len(sys.argv) > 1 and sys.argv[1] == '--run':
        print("\n🚀 Starting dashboard...")
        try:
            from src.app.dashboard import ObjectOrientedDashboard
            dashboard = ObjectOrientedDashboard()
            dashboard.run()
        except KeyboardInterrupt:
            print("\n👋 Dashboard stopped by user")
        except Exception as e:
            print(f"\n❌ Error running dashboard: {e}")

if __name__ == "__main__":
    main()

