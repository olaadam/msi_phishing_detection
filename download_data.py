import argparse
import base64
import http.client
import json
import os
import shutil
import stat
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
URL_DATA_DIR = ROOT_DIR / "data" / "urls" / "phishing_site_urls"
EMAIL_DATA_DIR = ROOT_DIR / "data" / "emails" / "phishingemails"
CHUNK_SIZE = 1024 * 1024
TIMEOUT_SECONDS = 60
KAGGLE_API = "https://www.kaggle.com/api/v1/datasets/download"
KAGGLE_DATASETS = {
    "urls": "taruntiwarihp/phishing-site-urls",
    "emails": "subhajournal/phishingemails",
}


def kaggle_credentials() -> tuple[str, str]:
    username = os.environ.get("KAGGLE_USERNAME")
    key = os.environ.get("KAGGLE_KEY")
    if username and key:
        return username, key

    credentials_path = Path.home() / ".kaggle" / "kaggle.json"
    if credentials_path.is_file():
        try:
            credentials = json.loads(credentials_path.read_text(encoding="utf-8"))
            username = credentials.get("username")
            key = credentials.get("key")
        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError(f"Nie można odczytać {credentials_path}: {error}") from error
        if username and key:
            return username, key
    raise RuntimeError(
        "Brak danych logowania Kaggle. Ustaw KAGGLE_USERNAME i KAGGLE_KEY "
        "albo zapisz klucz API w ~/.kaggle/kaggle.json."
    )


def download_file(url: str, target_path: Path, headers: dict[str, str] | None = None) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    if target_path.is_file() and target_path.stat().st_size > 0:
        print(f"Już istnieje, pomijam: {target_path}")
        return

    partial_path = target_path.with_name(target_path.name + ".part")
    request_headers = {"User-Agent": "phishing-detection-project/1.0"}
    request_headers.update(headers or {})
    request = urllib.request.Request(url, headers=request_headers)
    print(f"Pobieranie: {url}")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            with partial_path.open("wb") as output:
                shutil.copyfileobj(response, output, length=CHUNK_SIZE)
        if partial_path.stat().st_size == 0:
            raise OSError(f"Pobrany plik jest pusty: {url}")
        os.replace(partial_path, target_path)
    except Exception:
        partial_path.unlink(missing_ok=True)
        raise
    print(f"Zapisano: {target_path}")


def _validate_extraction_path(destination: Path, member_name: str) -> Path:
    destination_path = destination.resolve()
    target_path = (destination / member_name).resolve()
    try:
        target_path.relative_to(destination_path)
    except ValueError as error:
        raise ValueError(f"Niebezpieczna ścieżka w archiwum: {member_name}") from error
    return target_path


def extract_zip(archive_path: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            _validate_extraction_path(destination, info.filename)
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise ValueError(f"Dowiązanie symboliczne w archiwum ZIP: {info.filename}")
        archive.extractall(destination)


def download_dataset(kind: str) -> None:
    dataset = KAGGLE_DATASETS[kind]
    destination = URL_DATA_DIR if kind == "urls" else EMAIL_DATA_DIR
    archive_path = destination / "dataset.zip"
    username, key = kaggle_credentials()
    token = base64.b64encode(f"{username}:{key}".encode("utf-8")).decode("ascii")
    url = f"{KAGGLE_API}/{dataset}"
    download_file(url, archive_path, {"Authorization": f"Basic {token}"})
    extract_zip(archive_path, destination)
    print(f"Rozpakowano zbiór Kaggle {dataset} do: {destination}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pobiera zbiory URL i e-maili z Kaggle."
    )
    parser.add_argument("--urls", action="store_true", help="Pobierz tylko zbiór URL.")
    parser.add_argument("--emails", action="store_true", help="Pobierz tylko zbiór e-maili.")
    args = parser.parse_args()

    kinds = []
    if args.urls or not (args.urls or args.emails):
        kinds.append("urls")
    if args.emails or not (args.urls or args.emails):
        kinds.append("emails")

    errors = []
    for kind in kinds:
        try:
            download_dataset(kind)
        except (
            OSError,
            http.client.HTTPException,
            RuntimeError,
            ValueError,
            zipfile.BadZipFile,
            urllib.error.URLError,
        ) as error:
            errors.append(f"{KAGGLE_DATASETS[kind]}: {error}")

    if errors:
        print("Pobieranie zakończone z błędami:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Pobieranie danych zakończone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
