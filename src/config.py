"""
Configuration settings for Music Lyrics Analysis.
"""

import os
from pathlib import Path


class Config:
    """Configuration class for analysis settings."""

    # Base paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "files"
    OUTPUT_DIR = BASE_DIR / "output"

    # Data files
    BILLBOARD_FILE = DATA_DIR / "billboardlyricsnow.csv"
    SONGDATA_FILE = DATA_DIR / "songdata.csv"

    # Analysis settings
    DEFAULT_TOP_N = 20  # Number of top results to return
    MIN_WORD_LENGTH = 2  # Minimum word length to consider

    # N-gram settings
    NGRAM_SIZES = [2, 3]  # Bigrams and trigrams
    MIN_NGRAM_FREQUENCY = 5  # Minimum occurrences for n-gram

    # Decade definitions
    DECADES = {
        "60s": (1964, 1969),
        "70s": (1970, 1979),
        "80s": (1980, 1989),
        "90s": (1990, 1999),
        "00s": (2000, 2009),
        "10s": (2010, 2015),
    }

    # Stopwords to exclude (common words that don't add meaning)
    CUSTOM_STOPWORDS = {
        "im", "ive", "dont", "youre", "cant", "wont", "didnt",
        "gonna", "gotta", "wanna", "cause", "ya", "yeah", "oh",
        "na", "la", "da", "em", "uh", "ah", "ooh", "hey", "baby"
    }

    @classmethod
    def ensure_output_dir(cls):
        """Create output directory if it doesn't exist."""
        cls.OUTPUT_DIR.mkdir(exist_ok=True)
        return cls.OUTPUT_DIR
