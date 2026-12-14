"""Uruchomienie: python -m tweet_analysis [plik_wejściowy]"""

import sys
from pathlib import Path

import pandas as pd

from .analysis import TweetAnalyzer
from .config import Settings
from .entities import add_named_entities, load_spacy_pipeline
from .exceptions import TweetAnalysisError
from .loader import load_tweets
from .report import plot_tweets_per_weekday, save_processed
from .transform import WEEKDAY_ORDER, add_derived_columns, extract_urls


def build_summary(tweets: pd.DataFrame) -> str:
    """Zwraca tekstowe podsumowanie analizy przygotowanych danych."""
    analyzer = TweetAnalyzer(tweets)
    lines = [
        f"Liczba tweetów: {len(tweets)}",
        f"Linki w treści tweetów: {len(extract_urls(tweets['text']))}",
        f"Linki do obrazów: {len(analyzer.image_links())}",
        f"Tweety zweryfikowanych użytkowników: {len(analyzer.verified_users())}",
        f"Tweety niewrażliwe: {len(analyzer.not_sensitive())}",
        f"Najczęstszy dzień publikacji: {analyzer.most_common_weekday()}",
        "Top 5 wg polubień:",
        analyzer.top_liked()[["tweet_url", "favorite_count"]].to_string(index=False),
        "Top 5 wg retweetów:",
        analyzer.top_retweeted()[["tweet_url", "retweet_count"]].to_string(index=False),
    ]
    return "\n".join(lines)


def try_add_named_entities(tweets: pd.DataFrame) -> pd.DataFrame:
    """Dodaje encje, jeśli spaCy i model są dostępne; w przeciwnym razie zwraca dane bez zmian."""
    try:
        nlp = load_spacy_pipeline()
    except (ImportError, OSError):
        print("Zainstaluj spaCy i model 'pl_core_news_sm', aby uruchomić NER.", file=sys.stderr)
        return tweets
    return add_named_entities(tweets, nlp)


def main(argv: list[str]) -> int:
    settings = Settings.from_env()
    input_path = Path(argv[0]) if argv else settings.input_path

    try:
        tweets = add_derived_columns(load_tweets(input_path))
        tweets = try_add_named_entities(tweets)
        print(build_summary(tweets))
    except TweetAnalysisError as error:
        print(f"Błąd: {error}", file=sys.stderr)
        return 1

    plot_tweets_per_weekday(TweetAnalyzer(tweets).tweets_per_weekday(WEEKDAY_ORDER), settings.chart_path)
    save_processed(tweets, settings.output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
