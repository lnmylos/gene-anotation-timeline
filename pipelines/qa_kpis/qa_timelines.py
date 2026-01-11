"""QA tests for the timeline dataset"""

from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data" / "processed" / "gene_timeline.csv"
OUTPUT_DIR = BASE_DIR / "data" / "qa_kpi"

duckdb.query(
    f"""
        SELECT
            tax_id,
            count(*) as nb_lines,
            count(distinct gene_id) as unique_gene_id,
            count(distinct symbol) as unique_symbols,
            count(distinct type_of_gene) as nb_type_genes,
            sum(nb_pubmed_id) AS nb_pubmed_id,
            sum(nb_merged_genes) AS nb_merged_genes,
            sum(was_discontinued) AS nb_discontinued
        FROM read_csv('{INPUT_FILE}')
        GROUP BY
            tax_id
        ORDER BY
            tax_id
    """
).write_csv(f"{OUTPUT_DIR}/timelines_counts.csv")

duckdb.query(
    f"""
        WITH deltatime AS (
            SELECT
                tax_id,
                gene_id,
                (max_yr_publication - min_yr_publication) AS publication_spam,
                nb_pubmed_id
            FROM read_csv('{INPUT_FILE}')
        ),
        stats AS (
            SELECT
                tax_id,
                sum(nb_pubmed_id) AS nb_publications,
                min(publication_spam) AS min_pub_spam,
                max(publication_spam) AS max_pub_spam,
                median(publication_spam) AS median_spam,
                avg(publication_spam) AS mean_spam,
                stddev_pop(publication_spam) AS stad_spam
            FROM deltatime
            GROUP BY
                tax_id
            ORDER BY
                tax_id
        )
        SELECT * FROM stats
    """
).write_csv(f"{OUTPUT_DIR}/timelines_publication_spams.csv")
