import pandas as pd
from src.phase_segmentation import PhaseSegmenter

def test_extract_phase_data():
    df = pd.DataFrame({
        "Time": [0, 0.5, 1.0, 1.5, 2.0],
        "COP AP": [0.1, 0.15, 0.2, 0.25, 0.3]
    })
    events = {"Start": 0, "Mid": 1, "End": 2}
    phases = {"TestPhase": ["Start", "End"]}

    segmenter = PhaseSegmenter(events, phases)
    phase_df = segmenter.extract_phase_data(df, "TestPhase")
    assert isinstance(phase_df, pd.DataFrame)
    assert not phase_df.empty
