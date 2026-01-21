"""
Music Lyrics Analysis Package

This package provides modular tools for analyzing song lyrics,
including sentiment analysis, word frequency, and n-gram analysis.
"""

from .config import Config
from .data_loader import DataLoader
from .ngram_analyzer import NgramAnalyzer

__version__ = "1.0.0"
__all__ = ["Config", "DataLoader", "NgramAnalyzer"]
