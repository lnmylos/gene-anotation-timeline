"""
Donwloads the latest gene info files from NCBI FTP server.
"""

from ftplib import FTP
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

path = "gene/DATA/"
filename = ["gene_info.gz", "gene_history.gz", "gene2go.gz", "gene2pubmed.gz"]

ftp = FTP("ftp.ncbi.nlm.nih.gov")
ftp.login()
ftp.cwd(path)

for file in filename:

    file_path = DATA_DIR / file
    print(file_path)

    with open(file_path, "wb") as f:
        ftp.retrbinary(f"RETR {file}", f.write)

ftp.quit()
