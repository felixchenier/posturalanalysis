#!/usr/bin/env python3
"""
Main entry point for the Postural Analysis Dashboard.

This script initializes and runs the Object-Oriented Postural Analysis Dashboard,
providing a complete web-based interface for postural data analysis.

Usage:
    python src/main.py
    
    or
    
    python -m src.main

The dashboard will start on http://127.0.0.1:8052 by default.
Configuration can be modified in config/settings.yaml.

Author: Postural Analysis Team
Version: 2.0 (Object-Oriented)
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.app.dashboard import ObjectOrientedDashboard


def main():
    """
    Main function to initialize and run the dashboard.
    
    This function creates an instance of the ObjectOrientedDashboard
    and starts the web server. It handles any initialization errors
    and provides user-friendly error messages.
    """
    try:
        print("🚀 Initializing Postural Analysis Dashboard...")
        print("=" * 50)
        
        # Create dashboard instance
        dashboard = ObjectOrientedDashboard()
        
        print("=" * 50)
        print("✅ Dashboard initialized successfully!")
        print("🌐 Starting web server...")
        print("=" * 50)
        
        # Run the dashboard
        dashboard.run()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Please ensure all required dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
        
    except FileNotFoundError as e:
        print(f"❌ File Not Found: {e}")
        print("💡 Please ensure the project structure is correct and all files are present.")
        sys.exit(1)
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        print("💡 Please check the console output above for more details.")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

