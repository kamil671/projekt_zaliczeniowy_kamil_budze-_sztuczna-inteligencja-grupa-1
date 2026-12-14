# Code Review – moduł `tweet_analysis`

**Gałąź:** `claude/eloquent-goodall-v90kau` (gałąź funkcjonalna modułu) → `main`
**Zakres przeglądu:** commity `60c83cc`, `605172b`, `9c5e0a8`, `33bc21a` (stan przed refaktoryzacją)
**Osoba przeglądająca:** _(uzupełnić – członek zespołu)_
**Data:** _(uzupełnić)_

## Lista kontrolna

| # | Kryterium | Ocena | Komentarz |
|---|-----------|:-----:|-----------|
| 1 | Kod jest czytelny i zrozumiały. | ✅ | Krótkie funkcje, nazwy opisowe, docstringi. |
| 2 | Nazwy zmiennych, metod i klas są odpowiednie. | ✅ | Spójne nazewnictwo (`load_tweets`, `TweetAnalyzer`, `remove_stop_words`). |
| 3 | Kod nie zawiera zbędnych powtórzeń. | ⚠️ | `top_liked`/`top_retweeted` to ta sama logika (R2); spaCy analizuje każdy tekst 3 razy (R4). |
| 4 | Metody i klasy mają jasno określone odpowiedzialności. | ⚠️ | `main()` jednocześnie liczy, formatuje i zapisuje wyniki (R5). |
| 5 | Kod jest zgodny ze standardami przyjętymi w projekcie. | ⚠️ | Ścieżka wykresu wpisana na sztywno, a pozostałe ścieżki są w `Settings` (R5). |
| 6 | Dane wejściowe są poprawnie walidowane. | ⚠️ | `n` w rankingach nie jest sprawdzane (R2); `created_at` nie jest parsowane, tylko cięte jako tekst (R1); `TweetAnalyzer` nie sprawdza, czy dostał dane przetworzone (R3). |
| 7 | Wyjątki i błędy są odpowiednio obsługiwane. | ❌ | `except Exception` przy NER ukrywa każdy błąd jako „zainstaluj spaCy” (R6). |
| 8 | Brak potencjalnych luk bezpieczeństwa. | ✅ | Brak haseł/kluczy w kodzie, ścieżki z argumentów lub zmiennych środowiskowych, brak `eval`/wykonywania danych. |
| 9 | Kod jest łatwy w utrzymaniu i rozbudowie. | ✅ | Podział na moduły, testy jednostkowe (17). |
| 10 | Implementacja jest zgodna z wymaganiami funkcjonalnymi. | ✅ | Pokrywa wszystkie analizy z notatnika `zaliczenie.ipynb`. |

**Wynik: 6/10 spełnionych w pełni** (4 do poprawy). Decyzja: **zmiany wymagane** przed scaleniem.

## Zgłoszone uwagi

### R1 – Dzień tygodnia wyznaczany przez wycinanie tekstu
`transform.py`: `result["created_at"].str[:3].map(POLISH_WEEKDAYS)`
Data utworzenia konta jest parsowana funkcją `parse_twitter_dates`, a data tweeta – wycinaniem trzech
pierwszych znaków. Dwa sposoby obsługi tego samego formatu (niespójność), a błędna wartość, np.
`"wtorek 1 czerwca"`, daje po cichu `"wto"` → `NaN`, bez żadnej informacji. **Propozycja:** parsować
`created_at` tą samą funkcją i brać dzień z `dt.dayofweek`.

### R2 – Zduplikowane metody rankingowe bez walidacji `n`
`analysis.py`: `top_liked` i `top_retweeted` różnią się tylko nazwą kolumny. Dla `n <= 0`
`nlargest` zwraca pustą tabelę zamiast zgłosić błąd. **Propozycja:** jedna metoda `top_by(column, n)`
z walidacją kolumny i `n`; dotychczasowe metody jako cienkie skróty.

### R3 – Ukryta zależność kolejności wywołań w `TweetAnalyzer`
Docstring mówi „na danych po wywołaniu `add_derived_columns`”, ale nic tego nie wymusza – podanie
surowych danych kończy się `KeyError: 'dzien_tygodnia'` głęboko w metodzie. **Propozycja:** sprawdzać
w konstruktorze obecność kolumn pochodnych i zgłaszać `DataValidationError` z czytelnym komunikatem.

### R4 – Każdy tekst analizowany przez spaCy trzykrotnie
`entities.py`: pętla po etykietach wywołuje `nlp(text)` osobno dla osób, miejsc i organizacji –
potrójny koszt najdroższej operacji modułu (powtórzenie pracy). **Propozycja:** jedno przejście
`nlp.pipe(...)` i rozdzielenie encji według etykiet.

### R5 – `main()` ma zbyt wiele odpowiedzialności, ścieżka wykresu na sztywno
`__main__.py` łączy wczytanie, obliczenia, formatowanie tekstu i zapis plików; `"tweets_per_weekday.png"`
nie korzysta z `Settings` w odróżnieniu od pozostałych ścieżek. **Propozycja:** wydzielić
`build_summary()` (czysta funkcja, testowalna) oraz dodać `chart_path` do `Settings`.

### R6 – Zbyt szeroka obsługa wyjątków przy NER
`__main__.py`: `except Exception:` – błąd programisty (np. literówka w nazwie kolumny) zostałby
pokazany jako „zainstaluj model spaCy”. **Propozycja:** łapać tylko `ImportError` (brak biblioteki)
i `OSError` (brak modelu) – to jedyne przypadki, w których komunikat jest prawdziwy.

## Uwagi drobne (bez zmian)
- `Settings.from_env()` – domyślna nazwa pliku `dane1 (3).csv` zawiera spację; pozostawiono, bo tak
  nazywa się plik w repozytorium.
- `most_common_weekday` przy remisie zwraca pierwszy dzień wg kolejności alfabetycznej (zachowanie
  `pandas.Series.mode`) – akceptowalne.

## Status po refaktoryzacji

| Uwaga | Commit z poprawką | Status |
|-------|-------------------|--------|
| R1 | `abbe6a1` Refaktoryzacja R1: wyznaczaj dzień tygodnia z parsowanej daty | ✅ poprawione |
| R2, R3 | `83b5b93` Refaktoryzacja R2, R3: wspólny ranking i walidacja w TweetAnalyzer | ✅ poprawione |
| R4 | `931182a` Refaktoryzacja R4: jedno przejście spaCy na każdy tekst | ✅ poprawione |
| R5, R6 | `a236c0f` Refaktoryzacja R5, R6: podział main() i zawężenie obsługi wyjątków | ✅ poprawione |
| standard | `1ddb8f3` Ujednolić formatowanie kodu konfiguracją ruff | ✅ dodane |

Ponowny przegląd: lista kontrolna **10/10**, `ruff check` bez uwag, 27/27 testów przechodzi.
Decyzja: **zaakceptowano – można scalić z `main`.**
