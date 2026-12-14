"""Rozpoznawanie nazw własnych (NER) – opcjonalne, wymaga biblioteki spaCy."""

import pandas as pd

ENTITY_COLUMNS = {
    "persName": "persons",
    "placeName": "places",
    "orgName": "organizations",
}


def add_named_entities(df: pd.DataFrame, model_name: str = "pl_core_news_sm") -> pd.DataFrame:
    """Dodaje kolumny z osobami, miejscami i organizacjami wykrytymi w tekście."""
    import spacy

    nlp = spacy.load(model_name)
    result = df.copy()
    for label, column in ENTITY_COLUMNS.items():
        result[column] = result["text"].apply(
            lambda text: [ent.text for ent in nlp(str(text)).ents if ent.label_ == label]
        )
    return result
