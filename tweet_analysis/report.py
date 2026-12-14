"""Prezentacja i zapis wyników analizy."""

from pathlib import Path

import pandas as pd


def plot_tweets_per_weekday(counts: pd.Series, output_path: Path) -> None:
    """Zapisuje wykres słupkowy liczby tweetów w poszczególnych dniach tygodnia."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 6))
    counts.plot(kind="bar", color="skyblue", ax=ax)
    ax.set_title("Liczba tweetów na dzień tygodnia")
    ax.set_xlabel("Dzień tygodnia")
    ax.set_ylabel("Liczba tweetów")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def save_processed(df: pd.DataFrame, output_path: Path) -> None:
    df.to_csv(output_path, index=False)
