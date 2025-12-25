"""Scripts to create the QA of files"""

from pathlib import Path
import os
import duckdb
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
INPUT_DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DATA_DIR = BASE_DIR / "data" / "qa_kpi"

file_list_raw = os.listdir(RAW_DATA_DIR)
file_list_selected = os.listdir(f"{INPUT_DATA_DIR}")

## Size and unicity

sizes = []
for file in file_list_raw:

    file_name = file.split(".")[0]
    print(file_name)

    # Raw data
    raw_nb_lines = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(*) 
            FROM read_csv('{RAW_DATA_DIR}/{file_name}.gz', HEADER=True, delim='\t')
        """
    ).fetchone()[0]

    raw_unique_gene_id = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(DISTINCT "GeneID")
            FROM read_csv('{RAW_DATA_DIR}/{file_name}.gz', HEADER=True, delim='\t')
        """
    ).fetchone()[0]

    # Selected data
    selected_nb_lines = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(*) 
            FROM read_csv('{INPUT_DATA_DIR}/selected_{file_name}.csv')
        """
    ).fetchone()[0]

    selected_unique_gene_id = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(DISTINCT gene_id)
            FROM read_csv('{INPUT_DATA_DIR}/selected_{file_name}.csv')
        """
    ).fetchone()[0]

    sizes.append(
        {
            "file": file_name,
            "raw_nb_lines": raw_nb_lines,
            "selected_nb_lines": selected_nb_lines,
            "raw_unique_gene_id": raw_unique_gene_id,
            "selected_unique_gene_id": selected_unique_gene_id,
        }
    )

df = pd.DataFrame(sizes)
df.to_csv(f"{OUTPUT_DATA_DIR}/sizes.csv")
print(df)
