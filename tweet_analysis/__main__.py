"""Uruchomienie: python -m tweet_analysis [plik_wejściowy]"""

import sys
from pathlib import Path

from .analysis import TweetAnalyzer
from .config import Settings
from .entities import add_named_entities, load_spacy_pipeline
from .exceptions import TweetAnalysisError
from .loader import load_tweets
from .report import plot_tweets_per_weekday, save_processed
from .transform import WEEKDAY_ORDER, add_derived_columns, extract_urls


def main(argv: list[str]) -> int:
    settings = Settings.from_env()
    input_path = Path(argv[0]) if argv else settings.input_path

    try:
        tweets = add_derived_columns(load_tweets(input_path))
    except TweetAnalysisError as error:
        print(f"Błąd: {error}", file=sys.stderr)
        return 1

    try:
        tweets = add_named_entities(tweets, load_spacy_pipeline())
    except Exception:
        print("Zainstaluj model spaCy 'pl_core_news_sm', aby uruchomić NER.")

    analyzer = TweetAnalyzer(tweets)
    print(f"Liczba tweetów: {len(tweets)}")
    print(f"Linki w treści tweetów: {len(extract_urls(tweets['text']))}")
    print(f"Linki do obrazów: {len(analyzer.image_links())}")
    print(f"Tweety zweryfikowanych użytkowników: {len(analyzer.verified_users())}")
    print(f"Tweety niewrażliwe: {len(analyzer.not_sensitive())}")
    print(f"Najczęstszy dzień publikacji: {analyzer.most_common_weekday()}")
    print("Top 5 wg polubień:")
    print(analyzer.top_liked()[["tweet_url", "favorite_count"]].to_string(index=False))
    print("Top 5 wg retweetów:")
    print(analyzer.top_retweeted()[["tweet_url", "retweet_count"]].to_string(index=False))

    plot_tweets_per_weekday(analyzer.tweets_per_weekday(WEEKDAY_ORDER), Path("tweets_per_weekday.png"))
    save_processed(tweets, settings.output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
