"""Zapytania analityczne na przygotowanych danych tweetów."""

import pandas as pd

from .exceptions import DataValidationError


class TweetAnalyzer:
    """Udostępnia zestawienia na danych po wywołaniu add_derived_columns."""

    def __init__(self, tweets: pd.DataFrame) -> None:
        self._tweets = tweets

    def top_liked(self, n: int = 5) -> pd.DataFrame:
        return self._tweets.nlargest(n, "favorite_count")

    def top_retweeted(self, n: int = 5) -> pd.DataFrame:
        return self._tweets.nlargest(n, "retweet_count")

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
