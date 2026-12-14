"""Wyjątki specyficzne dla modułu analizy tweetów."""


class TweetAnalysisError(Exception):
    """Bazowy wyjątek modułu."""


class DataLoadError(TweetAnalysisError):
    """Nie udało się wczytać pliku z danymi."""


class DataValidationError(TweetAnalysisError):
    """Dane wejściowe nie spełniają wymagań modułu."""
