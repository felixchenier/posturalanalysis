
import pytest
import pandas as pd
from src.io_handler import DataLoader

def test_load_data(tmp_path):
    # Create a small sample .txt file
    file = tmp_path / "sample.COP.txt"
    file.write_text("Time\tCOP AP\tCOP ML\n0\t0.1\t0.2\n0.1\t0.15\t0.25")

    loader = DataLoader(str(file))
    df = loader.load_data()
    assert isinstance(df, pd.DataFrame)
    assert "COP AP" in df.columns
    assert len(df) == 2

def test_apply_filter(tmp_path):
    file = tmp_path / "sample.COP.txt"
    # file.write_text("Time\tCOP AP\tCOP ML\n0\t0.1\t0.2\n0.1\t0.15\t0.25\n0.2\t0.2\t0.3")
    file.write_text("Time\tCOP AP\tCOP ML\n" +
                "\n".join([f"{i*0.1}\t{0.1+i*0.01}\t{0.2+i*0.01}" for i in range(15)]))

    loader = DataLoader(str(file))
    loader.load_data()
    df_filtered = loader.apply_filter(columns=["COP AP", "COP ML"])
    assert not df_filtered.empty
