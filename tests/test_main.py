from tweet_analysis.__main__ import build_summary, main
from tweet_analysis.transform import add_derived_columns


def test_build_summary_contains_key_figures(raw_tweets):
    summary = build_summary(add_derived_columns(raw_tweets))

    assert "Liczba tweetów: 3" in summary
    assert "Najczęstszy dzień publikacji: Środa" in summary


def test_main_writes_outputs(tmp_path, monkeypatch, raw_tweets):
    input_path = tmp_path / "tweets.csv"
    raw_tweets.to_csv(input_path, index=False)
    monkeypatch.setenv("TWEETS_OUTPUT", str(tmp_path / "out.csv"))
    monkeypatch.setenv("TWEETS_CHART", str(tmp_path / "chart.png"))

    assert main([str(input_path)]) == 0
    assert (tmp_path / "out.csv").is_file()
    assert (tmp_path / "chart.png").is_file()


def test_main_reports_missing_file(tmp_path, capsys):
    assert main([str(tmp_path / "brak.csv")]) == 1
    assert "nie istnieje" in capsys.readouterr().err
