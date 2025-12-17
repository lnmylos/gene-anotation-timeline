"""Selecting appropiated columns from gene info files."""

from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DATA_DIR = BASE_DIR / "data" / "processed"

## Gene Info
df = duckdb.query(
    f"""
    SELECT 
        "#tax_id" as tax_id,
        "GeneID" as gene_id, 
        "Symbol" as symbol, 
        "description", 
        "type_of_gene", 
        strptime("modification_date"::VARCHAR, '%Y%m%d') as modification_date
    FROM read_csv('{INPUT_DATA_DIR}/gene_info.gz', HEADER=True, delim='\t')
    WHERE "#tax_id" in ('9606', '559292', '511145')
"""
).write_csv(f"{OUTPUT_DATA_DIR}/selected_gene_info.csv")

## Gene History
df = duckdb.query(
    f"""
    SELECT 
        "#tax_id" as tax_id, 
        "GeneID" as gene_id, 
        "Discontinued_GeneID" as discontinued_gene_id, 
        "Discontinued_Symbol" as discontinued_symbol,
        strptime("Discontinue_Date"::varchar, '%Y%m%d') as discontinue_date
    FROM read_csv('{INPUT_DATA_DIR}/gene_history.gz', HEADER=True, delim='\t')
    WHERE "#tax_id" in ('9606', '559292', '511145')
"""
).write_csv(f"{OUTPUT_DATA_DIR}/selected_gene_history.csv")

## Gene2Go
df = duckdb.query(
    f"""
    SELECT 
        "#tax_id" as tax_id, 
        "GeneID" as gene_id, 
        "GO_ID" as go_id, 
        "Evidence" as evidence, 
        "Qualifier" as qualifier, 
        "GO_term" as go_term, 
        "Category" as category
    FROM read_csv('{INPUT_DATA_DIR}/gene2go.gz', HEADER=True, delim='\t')
    WHERE "#tax_id" in ('9606', '559292', '511145')
"""
).write_csv(f"{OUTPUT_DATA_DIR}/selected_gene2go.csv")

## Gene2pubmed
df = duckdb.query(
    f"""
    SELECT 
        "#tax_id" as tax_id, 
        "GeneID" as gene_id, 
        "PubMed_ID" as pubmed_id
    FROM read_csv('{INPUT_DATA_DIR}/gene2pubmed.gz', HEADER=True, delim='\t')
    WHERE "#tax_id" in ('9606', '559292', '511145')
"""
).write_csv(f"{OUTPUT_DATA_DIR}/selected_gene2pubmed.csv")
