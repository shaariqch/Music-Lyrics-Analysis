"""
Data loading and preprocessing utilities for lyrics analysis.
"""

import pandas as pd
import re
from typing import Optional
from pathlib import Path

from .config import Config


class DataLoader:
    """Handles loading and preprocessing of lyrics data."""

    def __init__(self, filepath: Optional[Path] = None):
        """
        Initialize the data loader.

        Args:
            filepath: Path to the CSV file. Defaults to Billboard dataset.
        """
        self.filepath = filepath or Config.BILLBOARD_FILE
        self._data = None

    def load(self) -> pd.DataFrame:
        """
        Load the lyrics dataset.

        Returns:
            DataFrame with columns: artist, song, year, lyrics
        """
        if self._data is not None:
            return self._data

        self._data = pd.read_csv(self.filepath, encoding="utf-8")

        # Standardize column names
        self._data.columns = [col.lower().strip() for col in self._data.columns]

        # Handle missing lyrics
        self._data["lyrics"] = self._data["lyrics"].fillna("")

        return self._data

    def get_lyrics_by_decade(self, decade: str) -> pd.DataFrame:
        """
        Get songs from a specific decade.

        Args:
            decade: Decade string (e.g., "70s", "80s")

        Returns:
            DataFrame filtered to the specified decade
        """
        data = self.load()
        start_year, end_year = Config.DECADES[decade]
        mask = (data["year"] >= start_year) & (data["year"] <= end_year)
        return data[mask]

    def get_all_lyrics_text(self, data: Optional[pd.DataFrame] = None) -> str:
        """
        Combine all lyrics into a single text string.

        Args:
            data: Optional DataFrame subset. Uses full dataset if not provided.

        Returns:
            Combined lyrics text
        """
        if data is None:
            data = self.load()
        return " ".join(data["lyrics"].astype(str).tolist())

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean and normalize text for analysis.

        Args:
            text: Raw text string

        Returns:
            Cleaned text (lowercase, alphanumeric only)
        """
        # Convert to lowercase
        text = text.lower()
        # Remove special characters but keep spaces
        text = re.sub(r"[^a-z\s]", "", text)
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()
        return text

    @staticmethod
    def tokenize(text: str, min_length: int = 2) -> list:
        """
        Tokenize text into words.

        Args:
            text: Cleaned text string
            min_length: Minimum word length to include

        Returns:
            List of word tokens
        """
        words = text.split()
        return [w for w in words if len(w) >= min_length]
