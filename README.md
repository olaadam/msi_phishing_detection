# Wykrywanie phishingu

## Pobieranie danych

Skrypt `download_data.py` pobiera z Kaggle:

- **URL-e:** [Phishing Site URLs](https://www.kaggle.com/datasets/taruntiwarihp/phishing-site-urls) do `data/urls/phishing_site_urls/`.
- **E-maile:** [Phishing Email](https://www.kaggle.com/datasets/subhajournal/phishingemails) do `data/emails/phishingemails/`.

Do pobrania potrzebne są dane API Kaggle. Wygeneruj token API w ustawieniach konta Kaggle i zapisz plik `kaggle.json` w katalogu `~/.kaggle/` (na Windows: `%USERPROFILE%\.kaggle\kaggle.json`) albo ustaw zmienne środowiskowe `KAGGLE_USERNAME` i `KAGGLE_KEY`.

Wymagany jest Python 3.10 lub nowszy. Skrypt korzysta wyłącznie ze standardowej biblioteki Pythona.

```bash
python download_data.py
```

Aby pobrać tylko jeden zbiór:

```bash
python download_data.py --urls
python download_data.py --emails
```

Pobrane archiwa ZIP i ich zawartość są zapisywane w odpowiednich katalogach `data/`. Istniejące niepuste archiwum jest pomijane, a pliki są ponownie rozpakowywane przy kolejnym uruchomieniu. Przy problemach z pobieraniem skrypt wyświetli błąd i zwróci kod zakończenia `1`.

Źródła: [Phishing Site URLs](https://www.kaggle.com/datasets/taruntiwarihp/phishing-site-urls) i [Phishing Email](https://www.kaggle.com/datasets/subhajournal/phishingemails). Sprawdź warunki licencji źródeł przed dalszym rozpowszechnianiem danych.
