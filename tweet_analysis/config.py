"""Konfiguracja modułu - stałe i ścieżki.

Ścieżki można nadpisać zmiennymi środowiskowymi, dzięki czemu w kodzie
nie są zapisane żadne lokalne ani poufne dane.
"""

import os
from dataclasses import dataclass
from pathlib import Path

TWITTER_DATE_FORMAT = "%a %b %d %H:%M:%S +0000 %Y"

REQUIRED_COLUMNS = (
    "created_at",
    "text",
    "tweet_url",
    "media",
    "favorite_count",
    "retweet_count",
    "possibly_sensitive",
    "user_created_at",
    "user_followers_count",
    "user_verified",
)


@dataclass(frozen=True)
class Settings:
    input_path: Path
    output_path: Path
    chart_path: Path

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            input_path=Path(os.getenv("TWEETS_INPUT", "dane1 (3).csv")),
            output_path=Path(os.getenv("TWEETS_OUTPUT", "dane_przetworzone.csv")),
            chart_path=Path(os.getenv("TWEETS_CHART", "tweets_per_weekday.png")),
        )
