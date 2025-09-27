# Postural Analysis System - Calculations & Features Guide

## Overview

This postural analysis system automatically calculates **phase durations** and **temporal positions** of key events during balance maintenance tasks. The calculations are based on identifying **9 key points** in the Center of Pressure (CoP) signal.

## Key Points Identified

The system automatically identifies **9 temporal points** in your signal:

1. **Start** - Beginning of recording
2. **BS_Start** - Beginning of body sway
3. **BS_Peak** - Peak of body sway
4. **Phase1_start** - Beginning of Phase 1
5. **Phase1_End** - End of Phase 1
6. **Phase2_End** - End of Phase 2
7. **fin_BS_Peak** - Final body sway peak
8. **fin_leaning_End** - End of final leaning
9. **End** - End of recording

## Automatic Calculations

### 1. Phase Duration Calculations

The system automatically calculates **8 distinct phases**:

| Phase | Definition | Calculation |
|-------|------------|-------------|
| **Quite_standing** | Initial stable position | `BS_Start - Start` |
| **BS** | Body sway | `BS_Peak - BS_Start` |
| **Leaning** | Leaning movement | `Phase1_start - BS_Peak` |
| **Phase1** | First activity phase | `Phase1_End - Phase1_start` |
| **Phase2** | Second activity phase | `Phase2_End - Phase1_End` |
| **fin_BS** | Final body sway | `fin_BS_Peak - Phase2_End` |
| **fin_leaning** | Final leaning | `fin_leaning_End - fin_BS_Peak` |
| **fin_Quite_standing** | Return to stability | `End - fin_leaning_End` |

### 2. Calculation Formula

For each phase, the system calculates:
```
Duration = End_Position - Start_Position
```

**Concrete example:**
- If `BS_Start = 2.5s` and `BS_Peak = 4.2s`
- Then `BS_Duration = 4.2 - 2.5 = 1.7s`

### 3. Total Duration

```
Total_Duration = End - Start
```

## Where Calculations Are Used

### **1. User Interface (Dashboard)**

- **Real-time display** of key point positions
- **Automatic calculation** of phase durations
- **Dynamic updates** when sliders are moved

### **2. Data Storage**

- **Global variable** `saved_positions` stores all positions
- **Accessible** for other calculations or analyses
- **No local file saving** (as per your request)

### **3. Access Functions**

```python
# Get current positions
positions = get_current_positions_for_calculations()

# Get calculated phases
phases = get_current_phases_for_calculations()

# Example usage
if 'Phase1' in phases:
    phase1_duration = phases['Phase1']['duration']
    print(f"Phase 1 duration: {phase1_duration} seconds")
```

## How to Adjust Calculations

### **1. Via Sliders**
- Move the **sliders at the top** to adjust positions
- Calculations **update automatically**
- New positions are **saved in memory**

### **2. Measurement Precision**
- **Step size of 0.01s** for millisecond precision
- **Rounded to 3 decimal places** for display
- **Real-time calculations** without delay

## Sample Output

```
📊 Phase calculations:

🎯 Quite_standing:
   Start: 0.000s
   End: 2.500s
   Duration: 2.500s

🎯 BS:
   Start: 2.500s
   End: 4.200s
   Duration: 1.700s

🎯 Leaning:
   Start: 4.200s
   End: 5.800s
   Duration: 1.600s

... (other phases)

⏱ Total duration: 15.300s
```

## Practical Applications

### **1. Clinical Analysis**
- **Balance assessment** in patients
- **Comparison** between different conditions
- **Longitudinal follow-up** of improvements

### **2. Research**
- **Statistical analysis** of phase durations
- **Correlation** with other parameters
- **Validation** of experimental protocols

### **3. Rehabilitation**
- **Treatment goals** based on durations
- **Progress measurement** over time
- **Exercise personalization**

## Important Points

1. **Calculations are automatic** - no manual formulas needed
2. **Positions are saved in memory** - no local files
3. **Real-time updates** - every slider movement recalculates everything
4. **Millisecond precision** - suitable for clinical analyses
5. **9 key points** - covers the entire postural cycle

## Troubleshooting

If calculations don't display:
1. **Check** that all sliders are positioned
2. **Ensure** an Excel file is loaded
3. **Look at** console for error messages
4. **Verify** that Time, COP AP, COP ML columns are detected

## Advanced Calculations Available

### **1. Reaction Time**
```
Reaction_Time = BS_Start - Start
```
*Time from start to first body movement*

### **2. Active Phase Duration**
```
Total_Active_Time = Phase1_Duration + Phase2_Duration
```
*Total time spent in active phases*

### **3. Activity Ratio**
```
Activity_Ratio = (Total_Active_Time / Total_Duration) × 100
```
*Percentage of time spent in active phases*

### **4. Average Phase Duration**
```
Average_Phase_Duration = Sum_of_All_Phase_Durations / Number_of_Phases
```
*Mean duration across all phases*

### **5. Longest Phase Identification**
*Identifies which phase takes the most time*

## Data Export Format

The system can export data in structured format for further analysis:

```json
{
  "metadata": {
    "analysis_type": "postural_analysis",
    "points_count": 9,
    "phases_count": 8
  },
  "key_points": {
    "Start": 0.000,
    "BS_Start": 2.500,
    "BS_Peak": 4.200,
    // ... other points
  },
  "phases": {
    "Quite_standing": {"start": 0.000, "end": 2.500, "duration": 2.500},
    "BS": {"start": 2.500, "end": 4.200, "duration": 1.700},
    // ... other phases
  },
  "summary": {
    "total_duration": 15.300,
    "total_active_time": 5.400,
    "reaction_time": 2.500,
    "active_ratio_percent": 35.3
  }
}
```

## Usage Instructions

1. **Launch dashboard**: `python run_dashboard.py`
2. **Load Excel data** with Time, COP AP, and COP ML columns
3. **Adjust positions** using the sliders at the top
4. **View calculations** that update automatically
5. **Access data** through dashboard functions for further analysis

---

**💡 Tip**: Calculations update automatically with every slider adjustment. Use this feature to optimize the precision of your postural analyses!




