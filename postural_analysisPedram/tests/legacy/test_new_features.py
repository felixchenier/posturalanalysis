"""
Test file for the new features extracted from the previous ktk-based software.
This file demonstrates how the new features work and what they calculate.
"""

import pandas as pd
import numpy as np
from feature_extraction import FeatureExtractor

def create_sample_data():
    """Create sample CoP data for testing"""
    # Create time series (5 seconds at 100 Hz)
    time = np.arange(0, 5, 0.01)  # 0 to 5 seconds, 0.01s intervals
    
    # Create sample AP and ML signals
    # AP: sine wave with some noise
    ap_signal = 2 * np.sin(2 * np.pi * 0.5 * time) + 0.5 * np.random.randn(len(time))
    
    # ML: cosine wave with some noise  
    ml_signal = 1.5 * np.cos(2 * np.pi * 0.3 * time) + 0.3 * np.random.randn(len(time))
    
    # Create DataFrame
    df = pd.DataFrame({
        'Time': time,
        'COP AP': ap_signal,
        'COP ML': ml_signal
    })
    
    return df

def test_features():
    """Test the new features"""
    print("🧪 Testing new features from previous software...")
    
    # Create sample data
    df = create_sample_data()
    print(f"📊 Sample data created: {len(df)} points, {df['Time'].max():.2f}s duration")
    
    # Test without normalization
    print("\n🔧 Testing WITHOUT normalization:")
    extractor_raw = FeatureExtractor(normalized=False)
    features_raw = extractor_raw.compute_features(df, 'Time', 'COP AP', 'COP ML')
    
    print("\n📋 Raw features (non-normalized):")
    for key, value in features_raw.items():
        if isinstance(value, (int, float)):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
    
    # Test with normalization
    print("\n🔧 Testing WITH normalization:")
    extractor_norm = FeatureExtractor(normalized=True, foot_length=25.0, foot_width=10.0)
    features_norm = extractor_norm.compute_features(df, 'Time', 'COP AP', 'COP ML')
    
    print("\n📋 Normalized features:")
    for key, value in features_norm.items():
        if isinstance(value, (int, float)):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
    
    # Compare some key features
    print("\n📊 Comparison of key features:")
    comparison_keys = ['Moyenne_AP', 'Écart_Type_AP', 'Amplitude_AP', 'Vitesse_Moyenne_AP']
    
    for key in comparison_keys:
        if key in features_raw and key in features_norm:
            raw_val = features_raw[key]
            norm_val = features_norm[key]
            if isinstance(raw_val, (int, float)) and isinstance(norm_val, (int, float)):
                ratio = norm_val / raw_val if raw_val != 0 else 0
                print(f"  {key}:")
                print(f"    Raw: {raw_val:.4f}")
                print(f"    Normalized: {norm_val:.4f}")
                print(f"    Ratio: {ratio:.4f}")
    
    return features_raw, features_norm

if __name__ == "__main__":
    print("🚀 Starting feature test...")
    raw_features, norm_features = test_features()
    print("\n✅ Feature test completed!")
