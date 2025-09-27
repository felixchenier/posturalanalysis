## Postural Features: Definitions, Formulas, and Purpose

This document describes the computed Center of Pressure (CoP) features, preprocessing, and segment definitions used by the dashboard.

### Inputs
- Signals: `COP AP` (mm), `COP ML` (mm)
- Time: `Time` (s)
- Segments (ordered):
  1) Start → BS_Start (QuietStanding_1)
  2) BS_Start → BS_Peak (BackShift)
  3) BS_Peak → Phase1_start (Leaning)
  4) Phase1_start → Phase1_End (Phase1)
  5) Phase1_End → Phase2_End (Phase2)
  6) Phase2_End → fin_BS_Peak (Fin_BackShift)
  7) fin_BS_Peak → fin_leaning_End (Fin_Leaning)
  8) fin_leaning_End → End (Fin_QuietStanding)

### Preprocessing & Robustness
- Optional low‑pass filter: 2nd‑order Butterworth, cutoff 10 Hz, applied if cutoff < Nyquist.
- Robustness guards:
  - Drop rows with NaN in [Time, COP_AP, COP_ML]
  - Require at least 2 samples per segment
  - Duration D > 0 for rate‑based metrics
  - Replace non‑positive Δt with NaN for velocity; use nanmax/nansum

Notation: for a segment with N samples, time `t[i]`, AP `y_AP[i]`, ML `y_ML[i]` (i = 0..N−1)
- Duration: D = t[N−1] − t[0]
- Δt[i] = t[i+1] − t[i]
- Δy_AP[i] = y_AP[i+1] − y_AP[i]; Δy_ML[i] = y_ML[i+1] − y_ML[i]

### Features (per segment)

#### **Time Domain Features**
- Duration [s]
  - Definition: time span of the segment
  - Formula: D = t[N−1] − t[0]
  - Purpose: phase length

#### **Amplitude Domain Features**
- Mean_AP, Mean_ML [mm]
  - Definition: arithmetic mean of CoP in each axis
  - Formula: mean(y_AP), mean(y_ML)
  - Purpose: spatial bias

- SD_AP, SD_ML [mm]
  - Definition: standard deviation of CoP
  - Formula: std(y_AP), std(y_ML)
  - Purpose: sway variability

- Amplitude_AP, Amplitude_ML [mm]
  - Definition: signal range
  - Formula: max(y) − min(y)
  - Purpose: extent of sway

- MaxAbs_AP, MaxAbs_ML [mm]
  - Definition: maximum absolute excursion within the segment
  - Formula: max(|y_AP|), max(|y_ML|)
  - Purpose: sanity‑check for bounds/outliers

- yo_AP, yo_ML [mm]
  - Definition: first sample value
  - Formula: y[0]
  - Purpose: initial state

- yff_AP, yff_ML [mm]
  - Definition: last sample value
  - Formula: y[N−1]
  - Purpose: final state

#### **Trend Analysis Features**
- Slope_AP, Slope_ML [mm/s]
  - Definition: coarse trend rate
  - Formula: (y[N−1] − y[0]) / D (if D>0 else 0)
  - Purpose: drift/trend across the phase

#### **Velocity Domain Features**
- MaxVelocity_AP, MaxVelocity_ML [mm/s]
  - Definition: maximum instantaneous absolute velocity
  - Formula: max_i(|Δy[i]/Δt[i]|) with Δt[i]>0
  - Purpose: peak dynamics

- PathLength_2D [mm]
  - Definition: cumulative 2D path of CoP
  - Formula: Σ_i sqrt(Δy_AP[i]^2 + Δy_ML[i]^2)
  - Purpose: total sway activity

- MeanVelocity_2D [mm/s]
  - Definition: average 2D sway speed
  - Formula: PathLength_2D / D (if D>0 else 0)
  - Purpose: overall activity rate

#### **Quiet Standing Features**
- QuietStanding_Mean_AP, QuietStanding_Mean_ML [mm]
  - Definition: mean about which zero‑crossings are counted
  - Formula: mean(y_AP), mean(y_ML)
  - Purpose: reference level

- QuietStanding_Frequency_AP, QuietStanding_Frequency_ML [Hz]
  - Definition: oscillation frequency estimate around the mean
  - Formula: zero‑crossings(signal − mean) count / (2·D)
  - Purpose: sway rhythm in quiet stance

#### **Robust Dispersion Metrics**
- MAD_AP, MAD_ML [mm]
  - Definition: median absolute deviation
  - Formula: median(|y − median(y)|)
  - Purpose: robust spread

- RobustSD_AP, RobustSD_ML [mm]
  - Definition: robust SD estimate derived from MAD
  - Formula: 1.4826 × MAD
  - Purpose: outlier‑resistant variability

- IQR_AP, IQR_ML [mm]
  - Definition: interquartile range (75th - 25th percentile)
  - Formula: percentile(y, 75) - percentile(y, 25)
  - Purpose: robust measure of variability, less sensitive to outliers

- Range95_AP, Range95_ML [mm]
  - Definition: 95% range (97.5th - 2.5th percentile)
  - Formula: percentile(y, 97.5) - percentile(y, 2.5)
  - Purpose: robust range excluding extreme outliers

#### **Area-Related Features**
- SwayArea_Ellipse [mm²]
  - Definition: covariance‑ellipse area approximation
  - Formula: π × SD_AP × SD_ML
  - Purpose: approximate sway footprint

- SwayArea_Ellipse95 [mm²]
  - Definition: 95% confidence ellipse area in 2D
  - Formula: 5.991 × π × SD_AP × SD_ML (χ² factor)
  - Purpose: broad sway footprint

### Real Maximum (across Phase1 and Phase2)
- Definition: larger of Phase1 and Phase2 MaxAbs, per axis
- Formulas:
  - RealMaximum_AP = max(MaxAbs_AP_Phase1, MaxAbs_AP_Phase2)
  - RealMaximum_ML = max(MaxAbs_ML_Phase1, MaxAbs_ML_Phase2)
- Purpose: peak excursion during main action phases

### Feature Normalization
When normalization is enabled (`normalized=True`):
- **AP features**: Divided by foot length (default: 25.0 cm)
- **ML features**: Divided by foot width (default: 10.0 cm)
- **Non-spatial features**: Unchanged
- **Purpose**: Standardize measurements across different foot sizes

### Clinical Interpretation

#### **Stability Indicators**
- **Lower values** of SD, Amplitude, PathLength, SwayArea indicate **better stability**
- **Higher values** indicate **less stability** or **more active postural control**

#### **Movement Quality**
- **Lower frequencies** suggest **smooth, controlled** postural adjustments
- **Higher frequencies** suggest **rapid, reactive** adjustments
- **Lower velocities** suggest **gentle, controlled** movements
- **Higher velocities** suggest **rapid, potentially unstable** movements

#### **Postural Bias**
- **Non-zero means** indicate **directional postural bias**
- **Non-zero slopes** indicate **systematic postural drift**
- **Asymmetric AP/ML values** indicate **directional postural asymmetry**

### Units
- Time: seconds (s)
- CoP: millimeters (mm)
- Velocity: mm/s
- Frequency: Hz
- Area: mm²

### Notes
- If input CoP units are centimeters, convert to millimeters (×10) for consistency.
- Filtering is only applied if the cutoff is valid relative to Nyquist.
- Robust guards prevent division by zero and reduce sensitivity to spikes.
- Features are computed for each phase segment, enabling phase-by-phase comparison.
- All features include robust error handling for numerical stability.



