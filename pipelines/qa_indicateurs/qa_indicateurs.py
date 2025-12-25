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
    print(f"{RAW_DATA_DIR}/{file_name}.gz")
    df_raw = duckdb.query(
        f"""
        SELECT 
            * 
        FROM 
            read_csv('{RAW_DATA_DIR}/{file_name}.gz', HEADER=True, delim='\t')
        """
    ).to_df()

    raw_nb_lines = int(len(df_raw))
    raw_unique_gene_id = int(df_raw["GeneID"].nunique())

    del df_raw

    print(f"{INPUT_DATA_DIR}/selected_{file_name}.csv")
    df_selected = duckdb.query(
        f"""
        SELECT
            *
        FROM
            read_csv('{INPUT_DATA_DIR}/selected_{file_name}.csv')
        """
    ).to_df()

    selected_nb_lines = int(len(df_selected))
    selected_unique_gene_id = int(df_selected["gene_id"].nunique())

    del df_selected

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
del df
