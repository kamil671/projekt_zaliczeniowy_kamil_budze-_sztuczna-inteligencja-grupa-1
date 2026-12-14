from types import SimpleNamespace
from typing import ClassVar

import pandas as pd

from tweet_analysis.entities import add_named_entities


class FakeNlp:
    """Zastępuje model spaCy: rozpoznaje encje na podstawie słownika."""

    KNOWN: ClassVar[dict[str, str]] = {"Trzaskowski": "persName", "Warszawa": "placeName", "Sejm": "orgName"}

    def __init__(self):
        self.processed = []

    def pipe(self, texts):
        for text in texts:
            self.processed.append(text)
            ents = [SimpleNamespace(text=w, label_=self.KNOWN[w]) for w in text.split() if w in self.KNOWN]
            yield SimpleNamespace(ents=ents)


def test_entities_are_grouped_and_each_text_processed_once():
    nlp = FakeNlp()
    df = pd.DataFrame({"text": ["Trzaskowski Warszawa", "Sejm", None]})

    result = add_named_entities(df, nlp)

    assert result["persons"].tolist() == [["Trzaskowski"], [], []]
    assert result["places"].tolist() == [["Warszawa"], [], []]
    assert result["organizations"].tolist() == [[], ["Sejm"], []]
    assert nlp.processed == ["Trzaskowski Warszawa", "Sejm", ""]
