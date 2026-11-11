import os
import urllib.request
import tarfile
import zipfile
import pandas as pd

DATA_DIR = "data"
URL_DATA_DIR = os.path.join(DATA_DIR, "urls")
EMAIL_DATA_DIR = os.path.join(DATA_DIR, "emails")

os.makedirs(URL_DATA_DIR, exist_ok=True)
os.makedirs(EMAIL_DATA_DIR, exist_ok=True)

def download_file(url, target_path):
    print(f"Pobieranie z: {url} -> {target_path}")
    headers = {'User-Agent': 'Mozilla/5.0'}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as response, open(target_path, 'wb') as out_file:
        out_file.write(response.read())
    print(f"Pobrano: {target_path}")

def download_phiusiil_dataset():

    url = "https://raw.githubusercontent.com/datasets/phishing-urls/main/data/phishing_urls.csv" 
    target_zip = os.path.join(URL_DATA_DIR, "PhiUSIIL_Phishing_URL_Dataset.csv")
    
    # Alternatywne źródło dla zbioru PhiUSIIL (UCI ML Repository / Direct Zip)
    phiusiil_url = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"
    zip_path = os.path.join(URL_DATA_DIR, "phiusiil.zip")
    
    try:
        download_file(phiusiil_url, zip_path)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(URL_DATA_DIR)
        print("Pomyślnie rozpakowano PhiUSIIL Phishing URL Dataset.")
    except Exception as e:
        print(f"Nie udało się pobrać PhiUSIIL  ({e})")

def download_email_dataset():
    # Pobieranie SpamAssassin (Ham & Spam)
    spamassassin_urls = {
        "easy_ham": "https://spamassassin.apache.org/old/publiccorpus/20030228_easy_ham.tar.bz2",
        "spam": "https://spamassassin.apache.org/old/publiccorpus/20030228_spam.tar.bz2"
    }
    
    for key, url in spamassassin_urls.items():
        tar_path = os.path.join(EMAIL_DATA_DIR, f"{key}.tar.bz2")
        try:
            if not os.path.exists(tar_path):
                download_file(url, tar_path)
            with tarfile.open(tar_path, "r:bz2") as tar:
                tar.extractall(path=EMAIL_DATA_DIR)
            print(f"Pomyślnie wypakowano spamAssassin {key}")
        except Exception as e:
            print(f"Błąd podczas pobierania/wypakowywania {key}: {e}")

    # Nazario Phishing Corpus (zbiór mbox/eml)
    nazario_url = "https://raw.githubusercontent.com/monkeycalendar/Phishing-Dataset/master/PhishingCorpus.csv"
    nazario_target = os.path.join(EMAIL_DATA_DIR, "nazario_phishing.csv")
    try:
        download_file(nazario_url, nazario_target)
        print("Pomyślnie pobrano.")
    except Exception as e:
        print(f"Błąd pobierania Nazario Corpus: {e}")

if __name__ == "__main__":
    download_phiusiil_dataset()
    download_email_dataset()