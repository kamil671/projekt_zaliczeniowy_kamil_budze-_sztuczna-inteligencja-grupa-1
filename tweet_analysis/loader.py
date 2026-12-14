"""Wczytywanie i walidacja danych tweetów."""

from pathlib import Path

import pandas as pd

from .config import REQUIRED_COLUMNS
from .exceptions import DataLoadError, DataValidationError


def load_tweets(path: Path) -> pd.DataFrame:
    """Wczytuje plik CSV z tweetami i sprawdza jego strukturę."""
    if not path.is_file():
        raise DataLoadError(f"Plik z danymi nie istnieje: {path}")

    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as error:
        raise DataLoadError(f"Plik z danymi jest pusty: {path}") from error
    except pd.errors.ParserError as error:
        raise DataLoadError(f"Niepoprawny format CSV: {path}") from error

    validate_columns(df)
    return df


def validate_columns(df: pd.DataFrame) -> None:
    """Zgłasza wyjątek, jeśli brakuje wymaganych kolumn."""
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise DataValidationError(f"Brak wymaganych kolumn: {', '.join(missing)}")
