"""
N-gram analysis for discovering common phrases in lyrics.

N-grams are contiguous sequences of n words. This module finds the most
common bigrams (2 words), trigrams (3 words), and other n-grams in lyrics.
"""

from collections import Counter
from typing import List, Tuple, Dict, Optional
import pandas as pd

try:
    from nltk.corpus import stopwords
    from nltk.util import ngrams as nltk_ngrams
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

from .config import Config
from .data_loader import DataLoader


class NgramAnalyzer:
    """Analyzes n-gram frequencies in song lyrics."""

    def __init__(self, data_loader: Optional[DataLoader] = None):
        """
        Initialize the n-gram analyzer.

        Args:
            data_loader: DataLoader instance. Creates new one if not provided.
        """
        self.loader = data_loader or DataLoader()
        self._stopwords = self._get_stopwords()

    def _get_stopwords(self) -> set:
        """Get combined stopwords set."""
        stop = Config.CUSTOM_STOPWORDS.copy()
        if NLTK_AVAILABLE:
            try:
                stop.update(stopwords.words("english"))
            except LookupError:
                pass  # NLTK data not downloaded
        return stop

    def extract_ngrams(
        self,
        text: str,
        n: int = 2,
        remove_stopwords: bool = True
    ) -> List[Tuple[str, ...]]:
        """
        Extract n-grams from text.

        Args:
            text: Input text
            n: Size of n-grams (2 for bigrams, 3 for trigrams)
            remove_stopwords: Whether to filter out stopword-only n-grams

        Returns:
            List of n-gram tuples
        """
        # Clean and tokenize
        cleaned = DataLoader.clean_text(text)
        tokens = DataLoader.tokenize(cleaned, min_length=Config.MIN_WORD_LENGTH)

        if len(tokens) < n:
            return []

        # Generate n-grams
        if NLTK_AVAILABLE:
            grams = list(nltk_ngrams(tokens, n))
        else:
            # Fallback implementation
            grams = [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]

        if remove_stopwords:
            # Keep n-grams where at least one word is not a stopword
            grams = [
                g for g in grams
                if any(word not in self._stopwords for word in g)
            ]

        return grams

    def count_ngrams(
        self,
        text: str,
        n: int = 2,
        top_n: int = None,
        min_frequency: int = None
    ) -> List[Tuple[str, int]]:
        """
        Count n-gram frequencies in text.

        Args:
            text: Input text
            n: Size of n-grams
            top_n: Return only top N results
            min_frequency: Minimum count to include

        Returns:
            List of (n-gram string, count) tuples sorted by frequency
        """
        top_n = top_n or Config.DEFAULT_TOP_N
        min_frequency = min_frequency or Config.MIN_NGRAM_FREQUENCY

        ngrams = self.extract_ngrams(text, n)
        counts = Counter(ngrams)

        # Filter by minimum frequency
        filtered = [
            (gram, count) for gram, count in counts.most_common()
            if count >= min_frequency
        ]

        # Format n-grams as strings and return top N
        results = [
            (" ".join(gram), count)
            for gram, count in filtered[:top_n]
        ]

        return results

    def analyze_by_decade(
        self,
        n: int = 2,
        top_n: int = 10
    ) -> Dict[str, List[Tuple[str, int]]]:
        """
        Find most common n-grams for each decade.

        Args:
            n: Size of n-grams
            top_n: Number of top n-grams per decade

        Returns:
            Dictionary mapping decade to list of (n-gram, count) tuples
        """
        results = {}

        for decade in Config.DECADES:
            decade_data = self.loader.get_lyrics_by_decade(decade)
            lyrics_text = self.loader.get_all_lyrics_text(decade_data)
            results[decade] = self.count_ngrams(
                lyrics_text,
                n=n,
                top_n=top_n,
                min_frequency=2  # Lower threshold for decade subsets
            )

        return results

    def analyze_full_dataset(
        self,
        ngram_sizes: List[int] = None,
        top_n: int = None
    ) -> Dict[int, List[Tuple[str, int]]]:
        """
        Analyze n-grams across the entire dataset.

        Args:
            ngram_sizes: List of n-gram sizes to analyze
            top_n: Number of top results per size

        Returns:
            Dictionary mapping n-gram size to list of (n-gram, count) tuples
        """
        ngram_sizes = ngram_sizes or Config.NGRAM_SIZES
        top_n = top_n or Config.DEFAULT_TOP_N

        all_lyrics = self.loader.get_all_lyrics_text()
        results = {}

        for n in ngram_sizes:
            results[n] = self.count_ngrams(all_lyrics, n=n, top_n=top_n)

        return results

    def get_phrase_trends(
        self,
        phrase: str,
        n: int = None
    ) -> Dict[str, int]:
        """
        Track how often a specific phrase appears in each decade.

        Args:
            phrase: The phrase to search for (e.g., "i love you")
            n: N-gram size (auto-detected if not provided)

        Returns:
            Dictionary mapping decade to count
        """
        phrase = phrase.lower().strip()
        phrase_words = tuple(phrase.split())
        n = n or len(phrase_words)

        if len(phrase_words) != n:
            raise ValueError(f"Phrase has {len(phrase_words)} words but n={n}")

        results = {}

        for decade in Config.DECADES:
            decade_data = self.loader.get_lyrics_by_decade(decade)
            lyrics_text = self.loader.get_all_lyrics_text(decade_data)
            ngrams = self.extract_ngrams(lyrics_text, n, remove_stopwords=False)
            results[decade] = ngrams.count(phrase_words)

        return results

    def format_results(
        self,
        results: List[Tuple[str, int]],
        title: str = "N-gram Analysis"
    ) -> str:
        """
        Format n-gram results as a readable string.

        Args:
            results: List of (n-gram, count) tuples
            title: Title for the output

        Returns:
            Formatted string
        """
        lines = [f"\n{title}", "=" * len(title)]

        for i, (ngram, count) in enumerate(results, 1):
            lines.append(f"{i:3}. {ngram:<30} ({count:,} occurrences)")

        return "\n".join(lines)

    def generate_report(self) -> str:
        """
        Generate a comprehensive n-gram analysis report.

        Returns:
            Formatted report string
        """
        sections = []

        # Overall analysis
        sections.append("MUSIC LYRICS N-GRAM ANALYSIS REPORT")
        sections.append("=" * 40)

        overall = self.analyze_full_dataset()

        for n, results in overall.items():
            name = "Bigrams" if n == 2 else "Trigrams" if n == 3 else f"{n}-grams"
            sections.append(self.format_results(results, f"Top {name} (All Years)"))

        # By decade
        sections.append("\n\nTOP BIGRAMS BY DECADE")
        sections.append("-" * 30)

        by_decade = self.analyze_by_decade(n=2, top_n=5)
        for decade, results in by_decade.items():
            if results:
                phrases = ", ".join(f'"{r[0]}"' for r in results[:3])
                sections.append(f"{decade}: {phrases}")

        # Track iconic phrase
        sections.append("\n\n'I LOVE YOU' USAGE BY DECADE")
        sections.append("-" * 30)

        try:
            love_trends = self.get_phrase_trends("i love you")
            for decade, count in love_trends.items():
                bar = "#" * (count // 10)
                sections.append(f"{decade}: {count:4} {bar}")
        except Exception:
            sections.append("(Could not analyze phrase trends)")

        return "\n".join(sections)
