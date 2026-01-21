#!/usr/bin/env python3
"""
CLI script to run n-gram analysis on music lyrics.

Usage:
    python run_analysis.py                  # Full analysis report
    python run_analysis.py --bigrams        # Show top bigrams only
    python run_analysis.py --trigrams       # Show top trigrams only
    python run_analysis.py --decade 80s     # Analyze specific decade
    python run_analysis.py --phrase "i love you"  # Track phrase by decade
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src import Config, DataLoader, NgramAnalyzer


def main():
    parser = argparse.ArgumentParser(
        description="Analyze n-grams in music lyrics"
    )
    parser.add_argument(
        "--bigrams", action="store_true",
        help="Show top bigrams (2-word phrases)"
    )
    parser.add_argument(
        "--trigrams", action="store_true",
        help="Show top trigrams (3-word phrases)"
    )
    parser.add_argument(
        "--decade", type=str, choices=list(Config.DECADES.keys()),
        help="Analyze specific decade (e.g., 80s)"
    )
    parser.add_argument(
        "--phrase", type=str,
        help="Track a specific phrase across decades"
    )
    parser.add_argument(
        "--top", type=int, default=20,
        help="Number of top results to show (default: 20)"
    )

    args = parser.parse_args()

    # Check if data file exists
    if not Config.BILLBOARD_FILE.exists():
        print(f"Error: Data file not found at {Config.BILLBOARD_FILE}")
        print("Please ensure the Billboard lyrics CSV is in the 'files/' directory.")
        sys.exit(1)

    print("Loading data...")
    analyzer = NgramAnalyzer()

    if args.phrase:
        # Track specific phrase
        print(f"\nTracking phrase: '{args.phrase}'")
        print("-" * 40)
        try:
            trends = analyzer.get_phrase_trends(args.phrase)
            for decade, count in trends.items():
                bar = "#" * min(count // 5, 50)
                print(f"{decade}: {count:4} {bar}")
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)

    elif args.decade:
        # Analyze specific decade
        print(f"\nTop phrases in the {args.decade}")
        print("-" * 40)

        for n in [2, 3]:
            name = "Bigrams" if n == 2 else "Trigrams"
            results = analyzer.analyze_by_decade(n=n, top_n=args.top)
            decade_results = results.get(args.decade, [])

            print(f"\n{name}:")
            for i, (phrase, count) in enumerate(decade_results, 1):
                print(f"  {i:2}. {phrase:<25} ({count:,})")

    elif args.bigrams:
        # Show bigrams only
        print("\nTop Bigrams (2-word phrases)")
        print("-" * 40)
        all_lyrics = analyzer.loader.get_all_lyrics_text()
        results = analyzer.count_ngrams(all_lyrics, n=2, top_n=args.top)
        for i, (phrase, count) in enumerate(results, 1):
            print(f"{i:3}. {phrase:<30} ({count:,})")

    elif args.trigrams:
        # Show trigrams only
        print("\nTop Trigrams (3-word phrases)")
        print("-" * 40)
        all_lyrics = analyzer.loader.get_all_lyrics_text()
        results = analyzer.count_ngrams(all_lyrics, n=3, top_n=args.top)
        for i, (phrase, count) in enumerate(results, 1):
            print(f"{i:3}. {phrase:<30} ({count:,})")

    else:
        # Full report
        print(analyzer.generate_report())

    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()
