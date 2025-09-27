# Postural Analysis System - Feature Definitions

## Overview

The `FeatureExtractor` class computes a comprehensive set of descriptive metrics from segments of Center of Pressure (CoP) data. These features are categorized into **time-domain**, **amplitude-domain**, **velocity-domain**, and **area-related** metrics, providing a complete characterization of postural stability and movement patterns.

## Feature Categories

### 1. **Time Domain Features**

#### **Duration**
- **Definition**: Total time span of the analyzed segment
- **Calculation**: `Duration = t[N-1] - t[0]`
- **Unit**: Seconds (s)
- **Clinical Significance**: Overall time spent in each postural phase

### 2. **Amplitude Domain Features**

#### **Mean Values**
- **Mean_AP**: Mean position in Anterior-Posterior direction
- **Mean_ML**: Mean position in Medio-Lateral direction
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Average postural position, indicates postural bias

#### **Standard Deviations**
- **SD_AP**: Standard deviation in AP direction
- **SD_ML**: Standard deviation in ML direction
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Postural variability, higher values indicate less stability

#### **Amplitude Ranges**
- **Amplitude_AP**: Total range of movement in AP direction
- **Amplitude_ML**: Total range of movement in ML direction
- **Calculation**: `Amplitude = max(value) - min(value)`
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Total postural excursion, indicates movement magnitude

#### **Maximum Absolute Values**
- **MaxAbs_AP**: Maximum absolute value in AP direction
- **MaxAbs_ML**: Maximum absolute value in ML direction
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Extreme postural positions, useful for boundary verification

#### **Initial and Final Values**
- **yo_AP**: Initial position in AP direction (first sample)
- **yo_ML**: Initial position in ML direction (first sample)
- **yff_AP**: Final position in AP direction (last sample)
- **yff_ML**: Final position in ML direction (last sample)
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Starting and ending postural positions

### 3. **Slope Features**

#### **Linear Trends**
- **Slope_AP**: Linear trend in AP direction over time
- **Slope_ML**: Linear trend in ML direction over time
- **Calculation**: `Slope = (final_value - initial_value) / duration`
- **Unit**: mm/s
- **Clinical Significance**: Systematic postural drift, indicates directional bias

### 4. **Velocity Domain Features**

#### **Maximum Velocities**
- **MaxVelocity_AP**: Maximum instantaneous velocity in AP direction
- **MaxVelocity_ML**: Maximum instantaneous velocity in ML direction
- **Calculation**: `Velocity[i] = |Δy[i] / Δt[i]|`
- **Unit**: mm/s
- **Clinical Significance**: Peak movement speed, indicates rapid postural adjustments

#### **Path Length and Mean Velocity**
- **PathLength_2D**: Total 2D path length traveled by CoP
- **MeanVelocity_2D**: Average 2D movement speed
- **Calculation**: 
  - `PathLength = Σ√(Δy_AP² + Δy_ML²)`
  - `MeanVelocity = PathLength / Duration`
- **Unit**: mm (PathLength), mm/s (MeanVelocity)
- **Clinical Significance**: Overall movement efficiency, higher values indicate more active postural control

### 5. **Quiet Standing Features**

#### **Frequency Analysis**
- **QuietStanding_Mean_AP**: Mean position during quiet standing in AP direction
- **QuietStanding_Mean_ML**: Mean position during quiet standing in ML direction
- **QuietStanding_Frequency_AP**: Zero-crossing frequency in AP direction
- **QuietStanding_Frequency_ML**: Zero-crossing frequency in ML direction
- **Calculation**: `Frequency = (number_of_zero_crossings) / (2 × duration)`
- **Unit**: Hz (frequency), mm (mean)
- **Clinical Significance**: Postural oscillation frequency, indicates postural control strategy

### 6. **Robust Dispersion Metrics**

#### **Percentile-Based Ranges**
- **IQR_AP**: Interquartile range in AP direction (75th - 25th percentile)
- **IQR_ML**: Interquartile range in ML direction (75th - 25th percentile)
- **Range95_AP**: 95% range in AP direction (97.5th - 2.5th percentile)
- **Range95_ML**: 95% range in ML direction (97.5th - 2.5th percentile)
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Robust measures of postural variability, less sensitive to outliers

#### **Median Absolute Deviation**
- **MAD_AP**: Median Absolute Deviation in AP direction
- **MAD_ML**: Median Absolute Deviation in ML direction
- **RobustSD_AP**: Robust standard deviation in AP direction
- **RobustSD_ML**: Robust standard deviation in ML direction
- **Calculation**: 
  - `MAD = median(|values - median(values)|)`
  - `RobustSD = 1.4826 × MAD`
- **Unit**: Millimeters (mm)
- **Clinical Significance**: Robust measures of dispersion, resistant to extreme values

### 7. **Area-Related Features**

#### **Sway Area Approximations**
- **SwayArea_Ellipse**: Approximate sway area using standard deviations
- **SwayArea_Ellipse95**: 95% confidence ellipse area
- **Calculation**: 
  - `SwayArea = π × SD_AP × SD_ML`
  - `SwayArea95 = 5.991 × π × SD_AP × SD_ML`
- **Unit**: mm²
- **Clinical Significance**: Overall postural stability area, larger areas indicate less stability

## Mathematical Notation

For a segment with N samples:
- **Time**: `t[i]` where i = 0..N-1
- **AP signal**: `y_AP[i]` where i = 0..N-1  
- **ML signal**: `y_ML[i]` where i = 0..N-1
- **Duration**: `D = t[N-1] - t[0]`
- **Time differences**: `Δt[i] = t[i+1] - t[i]`
- **Signal differences**: `Δy_AP[i] = y_AP[i+1] - y_AP[i]`, `Δy_ML[i] = y_ML[i+1] - y_ML[i]`

## Feature Normalization

When `normalized=True`, spatial features are normalized by foot dimensions:
- **AP features**: Divided by foot length (default: 25.0 cm)
- **ML features**: Divided by foot width (default: 10.0 cm)
- **Non-spatial features**: Unchanged

## Clinical Interpretation

### **Stability Indicators**
- **Lower values** of SD, Amplitude, PathLength, SwayArea indicate **better stability**
- **Higher values** indicate **less stability** or **more active postural control**

### **Movement Quality**
- **Lower frequencies** suggest **smooth, controlled** postural adjustments
- **Higher frequencies** suggest **rapid, reactive** adjustments
- **Lower velocities** suggest **gentle, controlled** movements
- **Higher velocities** suggest **rapid, potentially unstable** movements

### **Postural Bias**
- **Non-zero means** indicate **directional postural bias**
- **Non-zero slopes** indicate **systematic postural drift**
- **Asymmetric AP/ML values** indicate **directional postural asymmetry**

## Usage in Analysis

These features are computed for each **postural phase** defined by your key points:
1. **Quite_standing** (Start → BS_Start)
2. **BS** (BS_Start → BS_Peak)
3. **Leaning** (BS_Peak → Phase1_start)
4. **Phase1** (Phase1_start → Phase1_End)
5. **Phase2** (Phase1_End → Phase2_End)
6. **fin_BS** (Phase2_End → fin_BS_Peak)
7. **fin_leaning** (fin_BS_Peak → fin_leaning_End)
8. **fin_Quite_standing** (fin_leaning_End → End)

Each phase provides a complete set of features, enabling **phase-by-phase comparison** and **longitudinal analysis** of postural control strategies.

---

**💡 Clinical Application**: These features enable objective assessment of postural stability, identification of postural control strategies, and monitoring of rehabilitation progress in clinical settings.




