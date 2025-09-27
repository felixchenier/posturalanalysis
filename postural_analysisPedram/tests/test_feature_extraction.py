import pandas as pd
from src.feature_extraction import FeatureExtractor

def test_compute_features():
    df = pd.DataFrame({
        "Time": [0, 0.5, 1.0],
        "COP AP": [0.1, 0.2, 0.3],
        "COP ML": [0.2, 0.3, 0.4]
    })
    extractor = FeatureExtractor(normalized=False)
    features = extractor.compute_features(df, "Time", "COP AP", "COP ML")
    assert isinstance(features, dict)
    assert "Duration" in features
