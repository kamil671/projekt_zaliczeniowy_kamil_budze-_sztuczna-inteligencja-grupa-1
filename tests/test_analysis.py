import pytest

from tweet_analysis.analysis import TweetAnalyzer
from tweet_analysis.exceptions import DataValidationError
from tweet_analysis.transform import WEEKDAY_ORDER, add_derived_columns


@pytest.fixture
def analyzer(raw_tweets):
    return TweetAnalyzer(add_derived_columns(raw_tweets))


def test_top_liked(analyzer):
    assert analyzer.top_liked(2)["favorite_count"].tolist() == [50, 5]


def test_top_retweeted(analyzer):
    assert analyzer.top_retweeted(1)["retweet_count"].tolist() == [10]


def test_not_sensitive_keeps_unknown_values(analyzer):
    assert len(analyzer.not_sensitive()) == 2


def test_verified_users(analyzer):
    assert analyzer.verified_users()["tweet_url"].tolist() == ["https://twitter.com/b/2"]


def test_from_oldest_account(analyzer):
    assert analyzer.from_oldest_account()["tweet_url"].tolist() == ["https://twitter.com/b/2"]


def test_from_most_followed_user(analyzer):
    assert len(analyzer.from_most_followed_user()) == 2


def test_most_common_weekday(analyzer):
    assert analyzer.most_common_weekday() == "Środa"


def test_most_common_weekday_without_data(raw_tweets):
    raw_tweets["created_at"] = None
    analyzer = TweetAnalyzer(add_derived_columns(raw_tweets))

    with pytest.raises(DataValidationError):
        analyzer.most_common_weekday()


def test_tweets_per_weekday_fills_missing_days(analyzer):
    counts = analyzer.tweets_per_weekday(WEEKDAY_ORDER)

    assert counts.index.tolist() == WEEKDAY_ORDER
    assert counts["Środa"] == 2
    assert counts["Niedziela"] == 0


@pytest.mark.parametrize("n", [0, -1, 2.5])
def test_top_by_rejects_invalid_n(analyzer, n):
    with pytest.raises(ValueError):
        analyzer.top_by("favorite_count", n)


def test_top_by_rejects_unknown_column(analyzer):
    with pytest.raises(ValueError, match="text"):
        analyzer.top_by("text")


def test_analyzer_requires_derived_columns(raw_tweets):
    with pytest.raises(DataValidationError, match="add_derived_columns"):
        TweetAnalyzer(raw_tweets)
