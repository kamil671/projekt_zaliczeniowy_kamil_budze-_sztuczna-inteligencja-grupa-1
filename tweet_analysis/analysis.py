"""Zapytania analityczne na przygotowanych danych tweetów."""

import pandas as pd

from .exceptions import DataValidationError


DERIVED_COLUMNS = ("dzien_tygodnia", "user_created_at_dt")
RANKING_COLUMNS = ("favorite_count", "retweet_count")


class TweetAnalyzer:
    """Udostępnia zestawienia na danych przygotowanych przez add_derived_columns."""

    def __init__(self, tweets: pd.DataFrame) -> None:
        missing = [column for column in DERIVED_COLUMNS if column not in tweets.columns]
        if missing:
            raise DataValidationError(
                f"Brak kolumn pochodnych ({', '.join(missing)}) – "
                "przygotuj dane funkcją add_derived_columns()."
            )
        self._tweets = tweets

    def top_by(self, column: str, n: int = 5) -> pd.DataFrame:
        """Zwraca n tweetów z największą wartością w podanej kolumnie."""
        if column not in RANKING_COLUMNS:
            raise ValueError(f"Nieobsługiwana kolumna rankingu: {column}")
        if not isinstance(n, int) or n <= 0:
            raise ValueError(f"Liczba wyników musi być dodatnią liczbą całkowitą, podano: {n!r}")
        return self._tweets.nlargest(n, column)

    def top_liked(self, n: int = 5) -> pd.DataFrame:
        return self.top_by("favorite_count", n)

    def top_retweeted(self, n: int = 5) -> pd.DataFrame:
        return self.top_by("retweet_count", n)

    def not_sensitive(self) -> pd.DataFrame:
        return self._tweets[self._tweets["possibly_sensitive"] != True]  # noqa: E712

    def verified_users(self) -> pd.DataFrame:
        return self._tweets[self._tweets["user_verified"] == True]  # noqa: E712

    def from_oldest_account(self) -> pd.DataFrame:
        dates = self._tweets["user_created_at_dt"]
        return self._tweets[dates == dates.min()]

    def from_most_followed_user(self) -> pd.DataFrame:
        followers = self._tweets["user_followers_count"]
        return self._tweets[followers == followers.max()]

    def most_common_weekday(self) -> str:
        weekdays = self._tweets["dzien_tygodnia"].dropna()
        if weekdays.empty:
            raise DataValidationError("Brak dat publikacji – nie można wyznaczyć dnia.")
        return weekdays.mode()[0]

    def tweets_per_weekday(self, order: list[str]) -> pd.Series:
        counts = self._tweets["dzien_tygodnia"].value_counts()
        return counts.reindex(order, fill_value=0)

    def image_links(self) -> list[str]:
        return self._tweets["media"].dropna().tolist()

    def tweet_links(self) -> list[str]:
        return self._tweets["tweet_url"].dropna().tolist()
