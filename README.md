# Projekt zaliczeniowy – analiza tweetów

Moduł `tweet_analysis` przetwarza dane tweetów z pliku CSV (dawniej: notatnik `zaliczenie.ipynb`).

## Instalacja

```bash
pip install -r requirements.txt
```

Opcjonalnie, do rozpoznawania nazw własnych:

```bash
pip install spacy && python -m spacy download pl_core_news_sm
```

## Uruchomienie

```bash
python -m tweet_analysis "dane1 (3).csv"
```

Ścieżki można ustawić zmiennymi środowiskowymi: `TWEETS_INPUT`, `TWEETS_OUTPUT`, `TWEETS_CHART`.

## Testy i formatowanie

```bash
python -m pytest
```

```bash
ruff check . && ruff format --check .
```

Dokumentacja: [raport](docs/raport.md), [Code Review](docs/code_review.md).
