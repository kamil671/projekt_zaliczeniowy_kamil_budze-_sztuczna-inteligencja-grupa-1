import pytest

from tweet_analysis.exceptions import DataLoadError, DataValidationError
from tweet_analysis.loader import load_tweets


def test_loads_valid_file(tmp_path, raw_tweets):
    path = tmp_path / "tweets.csv"
    raw_tweets.to_csv(path, index=False)

    assert len(load_tweets(path)) == 3


def test_missing_file_raises(tmp_path):
    with pytest.raises(DataLoadError, match="nie istnieje"):
        load_tweets(tmp_path / "brak.csv")


def test_empty_file_raises(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("")

    with pytest.raises(DataLoadError, match="pusty"):
        load_tweets(path)


def test_missing_columns_raise(tmp_path, raw_tweets):
    path = tmp_path / "tweets.csv"
    raw_tweets.drop(columns=["text", "media"]).to_csv(path, index=False)

    with pytest.raises(DataValidationError, match="text, media"):
        load_tweets(path)
