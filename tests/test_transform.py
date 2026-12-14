import pandas as pd

from tweet_analysis.transform import add_derived_columns, extract_urls, remove_stop_words


def test_remove_stop_words_lowercases_and_filters():
    assert remove_stop_words("Nie w domu i NA dworze") == "domu dworze"


def test_remove_stop_words_handles_missing_text():
    assert remove_stop_words(None) == ""


def test_extract_urls_skips_missing_values():
    texts = pd.Series(["zobacz https://a.pl i http://b.pl", None])

    assert extract_urls(texts) == ["https://a.pl", "http://b.pl"]


def test_add_derived_columns(raw_tweets):
    result = add_derived_columns(raw_tweets)

    assert result["dzien_tygodnia"].tolist() == ["Poniedziałek", "Środa", "Środa"]
    assert result["user_created_at_month"].iloc[0] == 10
    assert pd.isna(result["user_created_at_dt"].iloc[2])
    assert "dzien_tygodnia" not in raw_tweets.columns


def test_invalid_publication_date_gives_no_weekday(raw_tweets):
    raw_tweets.loc[0, "created_at"] = "Tue - brak poprawnej daty"

    assert pd.isna(add_derived_columns(raw_tweets)["dzien_tygodnia"].iloc[0])
