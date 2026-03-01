"""Shared utilities for the Technology Radar Streamlit app."""
import pandas as pd
from pathlib import Path

BASE = Path(__file__).parent

def load_documents():
    """Load documents.csv."""
    path = BASE / "documents.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()

def load_technology_scores():
    """Load technology_scores.csv."""
    path = BASE / "technology_scores.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()
