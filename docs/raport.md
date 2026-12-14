# Raport – implementacja modułu aplikacji i Code Review

**Projekt:** Projekt zaliczeniowy – Sztuczna inteligencja, grupa 1
**Autor modułu:** Kamil Budzeń
**Repozytorium:** https://github.com/kamil671/projekt_zaliczeniowy_kamil_budze-_sztuczna-inteligencja-grupa-1

| Lp. | Element raportu | Opis |
|-----|-----------------|------|
| 1 | Nazwa modułu | `tweet_analysis` – moduł przetwarzania i analizy danych tweetów |
| 2 | Zakres funkcjonalny | wczytywanie i walidacja CSV, przekształcenia dat i tekstu, zestawienia, NER, wykres, eksport |
| 3 | Dobre praktyki | Clean Code, DRY, KISS, SOLID, walidacja, obsługa błędów, brak danych poufnych – sekcja 3 |
| 4 | Git | 10 commitów na gałęzi funkcjonalnej, Pull Request do `main` – sekcja 4 |
| 5 | Code Review | 6/10 → 10/10, sześć uwag R1–R6 – sekcja 5 i `docs/code_review.md` |
| 6 | Refaktoryzacja | 6 poprawek z porównaniem „przed / po” – sekcja 6 |
| 7 | Wnioski | sekcja 7 |
| 8 | Role i podział pracy | sekcja 8 |

---

## 1. Nazwa modułu

**`tweet_analysis` – moduł przetwarzania i analizy danych tweetów.**

Moduł zastępuje kod z notatnika `zaliczenie.ipynb`, w którym wszystkie operacje były wykonywane
w kolejnych komórkach na jednej globalnej zmiennej `df`. Przeznaczenie: wczytanie zbioru tweetów
(`dane1 (3).csv`, 5103 rekordy, 35 kolumn), przygotowanie danych i wygenerowanie zestawień oraz wykresu.

Struktura:

```
tweet_analysis/
├── __init__.py
├── __main__.py     # uruchomienie: python -m tweet_analysis [plik.csv]
├── config.py       # stałe i ścieżki (zmienne środowiskowe)
├── exceptions.py   # wyjątki modułu
├── loader.py       # wczytywanie i walidacja pliku CSV
├── transform.py    # daty, dni tygodnia, linki, stop words
├── analysis.py     # klasa TweetAnalyzer – zestawienia
├── entities.py     # rozpoznawanie nazw własnych (spaCy, opcjonalnie)
└── report.py       # wykres i zapis wyników
tests/              # 27 testów jednostkowych (pytest)
```

## 2. Zakres funkcjonalny

- **Wczytywanie danych** z kontrolą: czy plik istnieje, czy nie jest pusty, czy jest poprawnym CSV,
  czy zawiera wszystkie wymagane kolumny.
- **Przekształcenia:** polska nazwa dnia tygodnia publikacji, data i miesiąc założenia konta,
  tekst bez słów nieistotnych (stop words), lista linków w treści tweetów.
- **Zestawienia (`TweetAnalyzer`):** top N tweetów wg polubień i retweetów, tweety niewrażliwe,
  tweety zweryfikowanych użytkowników, tweety z najstarszego konta i od najczęściej obserwowanego
  użytkownika, najczęstszy dzień publikacji, liczba tweetów w dniach tygodnia, linki do tweetów i obrazów.
- **NER** – osoby, miejsca, organizacje (jeśli zainstalowano spaCy i model `pl_core_news_sm`).
- **Wyniki:** podsumowanie w konsoli, wykres `tweets_per_weekday.png`, plik `dane_przetworzone.csv`.

Przykładowe uruchomienie na danych projektu:

```
$ python -m tweet_analysis "dane1 (3).csv"
Liczba tweetów: 5103
Linki w treści tweetów: 4109
Linki do obrazów: 801
Tweety zweryfikowanych użytkowników: 191
Tweety niewrażliwe: 5078
Najczęstszy dzień publikacji: Środa
```

## 3. Dobre praktyki

### Clean Code – czytelne nazwy i małe funkcje
W notatniku występowały nazwy skrótowe i ogólne (`t`, `s`, `parts`, `get_ents`). W module każda
funkcja ma jedną, nazwaną czynność:

```python
def remove_stop_words(text: object) -> str:
    """Zamienia tekst na małe litery i usuwa polskie słowa nieistotne."""
    if not isinstance(text, str):
        return ""
    words = WORD_PATTERN.findall(text.lower())
    return " ".join(word for word in words if word not in POLISH_STOP_WORDS)
```

### DRY – jedna implementacja zamiast kopii
Wspólna funkcja parsowania dat (wcześniej format wpisany w komórce notatnika) i wspólny ranking:

```python
def parse_twitter_dates(values: pd.Series) -> pd.Series:
    return pd.to_datetime(values, format=TWITTER_DATE_FORMAT, errors="coerce", utc=True)

def top_liked(self, n: int = 5) -> pd.DataFrame:
    return self.top_by("favorite_count", n)

def top_retweeted(self, n: int = 5) -> pd.DataFrame:
    return self.top_by("retweet_count", n)
```

### KISS – prosta struktura
Brak niepotrzebnych warstw: funkcje dla przekształceń bezstanowych, jedna klasa tam, gdzie zestawienia
dzielą te same dane (`TweetAnalyzer`). Wyrażenia regularne kompilowane raz jako stałe modułu.

### SOLID
- **S (pojedyncza odpowiedzialność):** osobne moduły do wczytywania, przekształceń, analiz, NER i raportu;
  `build_summary()` tylko buduje tekst, `main()` tylko steruje przebiegiem.
- **O (otwarte/zamknięte):** nowa encja NER = nowy wpis w `ENTITY_COLUMNS`, bez zmiany logiki.
- **D (odwrócenie zależności):** `add_named_entities(df, nlp)` przyjmuje model jako parametr, dzięki
  czemu w testach używany jest `FakeNlp`, a moduł nie jest związany z konkretną biblioteką.

### Walidacja danych i obsługa błędów
Własna hierarchia wyjątków i komunikaty mówiące, co jest nie tak:

```python
def load_tweets(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise DataLoadError(f"Plik z danymi nie istnieje: {path}")
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as error:
        raise DataLoadError(f"Plik z danymi jest pusty: {path}") from error
    except pd.errors.ParserError as error:
        raise DataLoadError(f"Niepoprawny format CSV: {path}") from error
    validate_columns(df)
    return df
```

Notatnik używał gołych `except:` (np. w `get_month_num` i przy spaCy), które ukrywały każdy błąd.
Np. plik `dane1.csv` w repozytorium jest pusty – moduł zgłasza `Błąd: Plik z danymi jest pusty`
i kończy się kodem 1 zamiast wyjątkiem pandas.

### Jednolite formatowanie
`pyproject.toml` definiuje reguły `ruff` (PEP 8, sortowanie importów, bugbear, długość linii 110);
`ruff check .` i `ruff format --check .` przechodzą bez uwag.

### Brak danych poufnych w kodzie
Moduł nie korzysta z haseł ani kluczy API. Ścieżki plików pochodzą z argumentu lub zmiennych
środowiskowych (`TWEETS_INPUT`, `TWEETS_OUTPUT`, `TWEETS_CHART`), a `.gitignore` wyklucza `.env`
i pliki wynikowe.

```python
@classmethod
def from_env(cls) -> "Settings":
    return cls(
        input_path=Path(os.getenv("TWEETS_INPUT", "dane1 (3).csv")),
        output_path=Path(os.getenv("TWEETS_OUTPUT", "dane_przetworzone.csv")),
        chart_path=Path(os.getenv("TWEETS_CHART", "tweets_per_weekday.png")),
    )
```

## 4. Git

Gałąź funkcjonalna: `claude/eloquent-goodall-v90kau` → `main`
Pull Request: https://github.com/kamil671/projekt_zaliczeniowy_kamil_budze-_sztuczna-inteligencja-grupa-1/pull/1

| Commit | Opis | Etap |
|--------|------|------|
| `60c83cc` | Dodaj wczytywanie i walidację danych tweetów | I – implementacja |
| `605172b` | Dodaj przekształcenia dat, linków i tekstu tweetów | I – implementacja |
| `9c5e0a8` | Dodaj analizy tweetów, NER, wykres i uruchamianie z wiersza poleceń | I – implementacja |
| `33bc21a` | Dodaj testy jednostkowe modułu tweet_analysis | I – implementacja |
| `370da2b` | Dodaj wyniki Code Review modułu tweet_analysis | III – Code Review |
| `abbe6a1` | Refaktoryzacja R1: wyznaczaj dzień tygodnia z parsowanej daty | IV – refaktoryzacja |
| `83b5b93` | Refaktoryzacja R2, R3: wspólny ranking i walidacja w TweetAnalyzer | IV – refaktoryzacja |
| `931182a` | Refaktoryzacja R4: jedno przejście spaCy na każdy tekst | IV – refaktoryzacja |
| `a236c0f` | Refaktoryzacja R5, R6: podział main() i zawężenie obsługi wyjątków | IV – refaktoryzacja |
| `1ddb8f3` | Ujednolić formatowanie kodu konfiguracją ruff | IV – refaktoryzacja |

Komunikaty commitów mają formę „czasownik w trybie rozkazującym + co”, a treść wyjaśnia dlaczego.
Scalenie z `main` następuje po akceptacji Pull Requesta przez recenzenta.

## 5. Code Review

Pełny protokół: [`docs/code_review.md`](code_review.md).

| # | Kryterium | Przed | Po |
|---|-----------|:-----:|:--:|
| 1 | Kod czytelny i zrozumiały | ✅ | ✅ |
| 2 | Odpowiednie nazwy | ✅ | ✅ |
| 3 | Brak zbędnych powtórzeń | ⚠️ | ✅ |
| 4 | Jasne odpowiedzialności | ⚠️ | ✅ |
| 5 | Zgodność ze standardami projektu | ⚠️ | ✅ |
| 6 | Walidacja danych wejściowych | ⚠️ | ✅ |
| 7 | Obsługa wyjątków i błędów | ❌ | ✅ |
| 8 | Brak luk bezpieczeństwa | ✅ | ✅ |
| 9 | Łatwość utrzymania i rozbudowy | ✅ | ✅ |
| 10 | Zgodność z wymaganiami | ✅ | ✅ |
| | **Wynik** | **6/10** | **10/10** |

Zgłoszone uwagi:
- **R1** – dzień tygodnia wyznaczany wycinaniem tekstu zamiast parsowania daty,
- **R2** – zduplikowane `top_liked`/`top_retweeted`, brak walidacji `n`,
- **R3** – `TweetAnalyzer` nie sprawdza, czy dostał przygotowane dane,
- **R4** – spaCy analizuje każdy tekst trzy razy,
- **R5** – `main()` ma za dużo odpowiedzialności, ścieżka wykresu na sztywno,
- **R6** – `except Exception` maskuje błędy przy NER.

## 6. Refaktoryzacja

### R1 – dzień tygodnia z parsowanej daty (`abbe6a1`)

Przed:
```python
result["dzien_tygodnia"] = result["created_at"].str[:3].map(POLISH_WEEKDAYS)
```
Po:
```python
created_at = parse_twitter_dates(result["created_at"])
result["dzien_tygodnia"] = created_at.dt.dayofweek.map(dict(enumerate(WEEKDAY_ORDER)))
```
**Uzasadnienie:** jedna funkcja obsługuje oba pola z datą (DRY, spójność). Wartość typu
`"Tue – brak poprawnej daty"` dawała wcześniej „Wtorek”, teraz – brak wartości. Dodany test
`test_invalid_publication_date_gives_no_weekday` nie przechodzi na starym kodzie, a przechodzi na nowym.

### R2, R3 – wspólny ranking i walidacja w `TweetAnalyzer` (`83b5b93`)

Przed:
```python
def __init__(self, tweets: pd.DataFrame) -> None:
    self._tweets = tweets

def top_liked(self, n: int = 5) -> pd.DataFrame:
    return self._tweets.nlargest(n, "favorite_count")

def top_retweeted(self, n: int = 5) -> pd.DataFrame:
    return self._tweets.nlargest(n, "retweet_count")
```
Po:
```python
def __init__(self, tweets: pd.DataFrame) -> None:
    missing = [column for column in DERIVED_COLUMNS if column not in tweets.columns]
    if missing:
        raise DataValidationError(
            f"Brak kolumn pochodnych ({', '.join(missing)}) - "
            "przygotuj dane funkcją add_derived_columns()."
        )
    self._tweets = tweets

def top_by(self, column: str, n: int = 5) -> pd.DataFrame:
    if column not in RANKING_COLUMNS:
        raise ValueError(f"Nieobsługiwana kolumna rankingu: {column}")
    if not isinstance(n, int) or n <= 0:
        raise ValueError(f"Liczba wyników musi być dodatnią liczbą całkowitą, podano: {n!r}")
    return self._tweets.nlargest(n, column)

def top_liked(self, n: int = 5) -> pd.DataFrame:
    return self.top_by("favorite_count", n)
```
**Uzasadnienie:** logika rankingu w jednym miejscu (DRY); `n = 0` lub `-1` nie zwraca już po cichu
pustej tabeli; błędna kolejność wywołań daje czytelny komunikat zamiast `KeyError: 'dzien_tygodnia'`
(zasada „fail fast”).

### R4 – jedno przejście spaCy (`931182a`)

Przed:
```python
nlp = spacy.load(model_name)
for label, column in ENTITY_COLUMNS.items():
    result[column] = result["text"].apply(
        lambda text: [ent.text for ent in nlp(str(text)).ents if ent.label_ == label]
    )
```
Po:
```python
def add_named_entities(df: pd.DataFrame, nlp) -> pd.DataFrame:
    texts = df["text"].fillna("").astype(str)
    found = {column: [] for column in ENTITY_COLUMNS.values()}
    for doc in nlp.pipe(texts):
        entities = _group_by_label(doc.ents)
        for label, column in ENTITY_COLUMNS.items():
            found[column].append(entities.get(label, []))
    ...
```
**Uzasadnienie:** najkosztowniejsza operacja (analiza językowa) wykonywana raz zamiast trzy razy na
tekst; `nlp.pipe` przetwarza teksty wsadowo. Model wstrzykiwany jako parametr (zasada D z SOLID),
więc funkcja ma test z `FakeNlp`, który sprawdza też, że każdy tekst trafił do modelu tylko raz.

### R5, R6 – podział `main()` i zawężona obsługa wyjątków (`a236c0f`)

Przed:
```python
try:
    tweets = add_named_entities(tweets)
except Exception:
    print("Zainstaluj model spaCy 'pl_core_news_sm', aby uruchomić NER.")

analyzer = TweetAnalyzer(tweets)
print(f"Liczba tweetów: {len(tweets)}")
...  # kolejne print-y
plot_tweets_per_weekday(analyzer.tweets_per_weekday(WEEKDAY_ORDER), Path("tweets_per_weekday.png"))
```
Po:
```python
def try_add_named_entities(tweets: pd.DataFrame) -> pd.DataFrame:
    try:
        nlp = load_spacy_pipeline()
    except (ImportError, OSError):
        print("Zainstaluj spaCy i model 'pl_core_news_sm', aby uruchomić NER.", file=sys.stderr)
        return tweets
    return add_named_entities(tweets, nlp)

def main(argv: list[str]) -> int:
    ...
    print(build_summary(tweets))
    ...
    plot_tweets_per_weekday(TweetAnalyzer(tweets).tweets_per_weekday(WEEKDAY_ORDER), settings.chart_path)
```
**Uzasadnienie:** komunikat o spaCy pojawia się tylko wtedy, gdy rzeczywiście brakuje biblioteki
(`ImportError`) lub modelu (`OSError`); błędy w kodzie nie są ukrywane. `build_summary()` jest czystą
funkcją z testem, a ścieżka wykresu jest konfigurowalna jak pozostałe.

### Standard formatowania (`1ddb8f3`)
Dodano `pyproject.toml` z regułami `ruff`; lint wykrył m.in. nieposortowane importy i mutowalny
atrybut klasy w teście (`ClassVar`), które poprawiono.

## 7. Wnioski

- **Czytelność i utrzymanie:** podział notatnika na moduły o jednej odpowiedzialności sprawił, że
  każdą część da się zrozumieć, przetestować i zmienić osobno. 27 testów wykonuje się w ułamku sekundy
  i chroni przed regresją przy kolejnych zmianach.
- **Niezawodność:** walidacja wejścia i własne wyjątki zamieniły nieczytelne błędy pandas
  (np. przy pustym `dane1.csv`) na jasne komunikaty; zawężone `except` nie ukrywa już błędów.
- **Code Review** znalazł problemy, których autor nie zauważył, mimo działającego kodu i przechodzących
  testów – najcenniejsze okazały się uwagi o ukrytych założeniach (R1, R3) i o szerokim `except` (R6).
  Każda poprawka ma test, który ją potwierdza.
- **Git:** małe, opisane commity pozwalają powiązać każdą uwagę z recenzji z konkretną zmianą
  i w razie potrzeby ją cofnąć.
- **Wydajność:** usunięcie powtórzonej analizy spaCy (R4) trzykrotnie zmniejsza liczbę wywołań modelu,
  co przy ok. 5 tys. tweetów jest odczuwalne.

## 8. Role i podział pracy

> Do uzupełnienia przez zespół – imiona, role i zadania muszą odpowiadać rzeczywistemu podziałowi pracy
> (zgodnie z Jirą i harmonogramem `docs/harmonogram.xlsx`).

| Osoba | Rola w zespole | Zakres prac w tym zadaniu |
|-------|----------------|---------------------------|
| Kamil Budzeń | _(np. programista)_ | Implementacja modułu `tweet_analysis`, testy, refaktoryzacja po Code Review, raport |
| _(imię)_ | _(np. recenzent / Code Reviewer)_ | Przegląd kodu wg listy kontrolnej, akceptacja Pull Requesta |
| _(imię)_ | _(np. Scrum Master)_ | _(np. organizacja spotkań, prowadzenie Jiry)_ |
| _(imię)_ | _(rola)_ | _(zakres prac)_ |
