import pandas as pd
import pytest


@pytest.fixture
def raw_tweets() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "created_at": [
                "Mon Jun 07 10:00:00 +0000 2021",
                "Wed Jun 02 11:00:00 +0000 2021",
                "Wed Jun 02 12:00:00 +0000 2021",
            ],
            "text": ["Ala ma kota https://t.co/abc", "Nie w domu i na dworze", None],
            "tweet_url": ["https://twitter.com/a/1", "https://twitter.com/b/2", "https://twitter.com/c/3"],
            "media": ["https://twitter.com/a/1/photo/1", None, None],
            "favorite_count": [5, 50, 1],
            "retweet_count": [10, 0, 3],
            "possibly_sensitive": [False, None, True],
            "user_created_at": [
                "Thu Oct 13 11:53:32 +0000 2016",
                "Sat Jan 01 00:00:00 +0000 2011",
                "zła data",
            ],
            "user_followers_count": [100, 2000, 2000],
            "user_verified": [False, True, False],
        }
    )
