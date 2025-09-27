"""
Test file to demonstrate the new Excel structure with abbreviated column names.
This shows how the export will look with the new format.
"""

import pandas as pd
from datetime import datetime

def create_sample_excel_structure():
    """Create a sample Excel structure to show the new format"""
    
    print("🧪 Testing new Excel structure...")
    
    # Sample data structure
    sample_calculations = {
        'avant_ouvert': {
            'participant_id': 'P001',
            'movement_direction': 'avant',
            'eye_state': 'ouvert',
            'features_by_phase': {
                'Phase1': {
                    'Moyenne_AP': 1.5,
                    'Écart_Type_AP': 0.8,
                    'Amplitude_AP': 2.1,
                    'Vitesse_Moyenne_AP': 0.5
                }
            }
        },
        'avant_ferme': {
            'participant_id': 'P001',
            'movement_direction': 'avant',
            'eye_state': 'ferme',
            'features_by_phase': {
                'Phase1': {
                    'Moyenne_AP': 1.8,
                    'Écart_Type_AP': 1.2,
                    'Amplitude_AP': 2.5,
                    'Vitesse_Moyenne_AP': 0.7
                }
            }
        },
        'droite_ouvert': {
            'participant_id': 'P001',
            'movement_direction': 'droite',
            'eye_state': 'ouvert',
            'features_by_phase': {
                'Phase1': {
                    'Moyenne_AP': 0.5,
                    'Écart_Type_AP': 0.3,
                    'Amplitude_AP': 1.2,
                    'Vitesse_Moyenne_AP': 0.2
                }
            }
        }
    }
    
    # Test abbreviated naming
    direction_abbr = {
        'avant': 'av',
        'arriere': 'arr', 
        'gauche': 'g',
        'droite': 'd'
    }
    
    eye_abbr = {
        'ouvert': 'yo',
        'ferme': 'yff'
    }
    
    print("\n📋 Abbreviated column names:")
    for state_key, state_calc in sample_calculations.items():
        direction = state_calc['movement_direction']
        eye_state = state_calc['eye_state']
        
        abbreviated = f"{direction_abbr.get(direction, direction)}_{eye_abbr.get(eye_state, eye_state)}"
        print(f"  {direction}_{eye_state} → {abbreviated}")
    
    # Test feature table structure
    print("\n📊 New structure: One sheet per phase with tables side by side")
    first_calc = list(sample_calculations.values())[0]
    all_phases = list(first_calc['features_by_phase'].keys())
    
    for phase_name in all_phases:
        first_features = first_calc['features_by_phase'][phase_name]
        all_feature_names = [key for key in first_features.keys() if key not in ['Phase', 'Start_Time', 'End_Time', 'Duration']]
        
        print(f"\n  📋 Sheet: {phase_name}")
        print(f"    Structure (tables side by side):")
        
        # Show the exact Excel structure
        current_col = 0
        for feature_idx, feature_name in enumerate(all_feature_names):
            if feature_idx > 0:
                current_col += 1
                print(f"      [1 column spacing]")
            
            print(f"      Column {current_col}: {feature_name} (merged across {len(state_columns)} columns)")
            print(f"      Row 1: Participant | av_yo | av_yff | arr_yo | arr_yff | g_yo | g_yff | d_yo | d_yff")
            print(f"      Row 2: P001 | [value] | [value] | [value] | [value] | [value] | [value] | [value] | [value]")
            
            # Move to next table position
            current_col += len(state_columns) + 1
        
        print(f"    📏 Total columns: {current_col}")
        print(f"    📊 Total features: {len(all_feature_names)}")
        print(f"    🔄 Tables arranged horizontally with 1 column spacing")
        print(f"    📐 Table borders added for better readability")
    
    print("\n✅ Excel structure test completed!")

if __name__ == "__main__":
    print("🚀 Starting Excel structure test...")
    create_sample_excel_structure()
    print("\n🎉 All tests completed successfully!")
