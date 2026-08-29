"""Publication spam"""

from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_INPUT = BASE_DIR / "data" / "processed" / "gene_timeline.csv"
OUTPUT_FOLDER = BASE_DIR / "data" / "analysis"

duckdb.query(f"""
        select
            tax_id,
            gene_id,
            symbol,
            type_of_gene,
            nb_pubmed_id,
            min_yr_publication,
            max_yr_publication,
            (max_yr_publication - min_yr_publication) as diff_years
        from
            read_csv('{DATA_INPUT}')
        order by
            tax_id,
            (max_yr_publication - min_yr_publication) desc
    """).write_csv(f"{OUTPUT_FOLDER}/years_of_publication.csv")

duckdb.query(f"""
        select
            tax_id,
            gene_id,
            symbol,
            type_of_gene,
            nb_pubmed_id,
            min_yr_publication,
            max_yr_publication,
            (max_yr_publication - min_yr_publication) as diff_years
        from
            read_csv('{DATA_INPUT}')
        where type_of_gene = 'protein-coding'
        order by
            tax_id,
            (max_yr_publication - min_yr_publication) desc
    """).write_csv(f"{OUTPUT_FOLDER}/years_of_publication_protein_coding.csv")
