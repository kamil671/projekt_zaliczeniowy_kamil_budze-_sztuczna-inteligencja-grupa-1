"""Rozpoznawanie nazw własnych (NER) - opcjonalne, wymaga biblioteki spaCy."""

from collections.abc import Callable, Iterable

import pandas as pd

ENTITY_COLUMNS = {
    "persName": "persons",
    "placeName": "places",
    "orgName": "organizations",
}


def load_spacy_pipeline(model_name: str = "pl_core_news_sm") -> Callable:
    """Wczytuje model spaCy; zgłasza ImportError (brak biblioteki) lub OSError (brak modelu)."""
    import spacy

    return spacy.load(model_name)


def add_named_entities(df: pd.DataFrame, nlp) -> pd.DataFrame:
    """Dodaje kolumny z osobami, miejscami i organizacjami wykrytymi w tekście.

    Każdy tekst jest analizowany przez model tylko raz (nlp.pipe).
    """
    texts = df["text"].fillna("").astype(str)
    found = {column: [] for column in ENTITY_COLUMNS.values()}

    for doc in nlp.pipe(texts):
        entities = _group_by_label(doc.ents)
        for label, column in ENTITY_COLUMNS.items():
            found[column].append(entities.get(label, []))

    result = df.copy()
    for column, values in found.items():
        result[column] = values
    return result


def _group_by_label(entities: Iterable) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for entity in entities:
        grouped.setdefault(entity.label_, []).append(entity.text)
    return grouped
