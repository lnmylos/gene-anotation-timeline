"""Donwload the latest GO ontology graph"""

from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

url = "http://purl.obolibrary.org/obo/go.obo"
response = requests.get(url)
with open(f"{DATA_DIR}/go.obo", "w") as f:
    f.write(response.text)
