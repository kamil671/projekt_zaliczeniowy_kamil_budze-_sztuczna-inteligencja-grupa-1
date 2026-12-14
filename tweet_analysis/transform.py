"""Przekształcenia danych: daty, dni tygodnia, linki i czyszczenie tekstu."""

import re

import pandas as pd

from .config import TWITTER_DATE_FORMAT

# Kolejność zgodna z pandas.Series.dt.dayofweek (0 = poniedziałek).
WEEKDAY_ORDER = ["Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek", "Sobota", "Niedziela"]

POLISH_STOP_WORDS = frozenset(
    {"a", "i", "o", "w", "z", "na", "że", "się", "do", "tak", "nie", "za", "ale", "po", "dla"}
)

URL_PATTERN = re.compile(r"https?://\S+")
WORD_PATTERN = re.compile(r"\b\w+\b")


def parse_twitter_dates(values: pd.Series) -> pd.Series:
    """Zamienia daty w formacie API Twittera na datetime (błędne -> NaT)."""
    return pd.to_datetime(values, format=TWITTER_DATE_FORMAT, errors="coerce", utc=True)


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Zwraca kopię danych z kolumnami wyliczonymi na potrzeby analiz."""
    result = df.copy()
    created_at = parse_twitter_dates(result["created_at"])
    result["dzien_tygodnia"] = created_at.dt.dayofweek.map(dict(enumerate(WEEKDAY_ORDER)))
    result["user_created_at_dt"] = parse_twitter_dates(result["user_created_at"])
    result["user_created_at_month"] = result["user_created_at_dt"].dt.month
    result["text_without_stopwords"] = result["text"].apply(remove_stop_words)
    return result


def extract_urls(texts: pd.Series) -> list[str]:
    """Zwraca wszystkie linki znalezione w podanych tekstach."""
    urls = []
    for text in texts.dropna():
        urls.extend(URL_PATTERN.findall(str(text)))
    return urls


def remove_stop_words(text: object) -> str:
    """Zamienia tekst na małe litery i usuwa polskie słowa nieistotne."""
    if not isinstance(text, str):
        return ""
    words = WORD_PATTERN.findall(text.lower())
    return " ".join(word for word in words if word not in POLISH_STOP_WORDS)
