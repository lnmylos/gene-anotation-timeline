"""Number of cumulative the publictions by the time"""

from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_INPUT_METADATA = BASE_DIR / "data" / "processed" / "gene2pubmed_metadata.csv"
DATA_INPUT_PUBMED = BASE_DIR / "data" / "processed" / "selected_gene2pubmed.csv"
OUTPUT_FOLDER = BASE_DIR / "data" / "analysis"

duckdb.query(f"""
    WITH publications AS (
        SELECT
            tax_id,
            pubmed_id
        FROM read_csv('{DATA_INPUT_PUBMED}')
    ),
    metadata AS (
        SELECT
            pubmed_id,
            pubdate
        FROM read_csv('{DATA_INPUT_METADATA}')
    ),
    joined AS (
        SELECT
            pub.tax_id,
            pub.pubmed_id,
            met.pubdate
        FROM publications pub
        LEFT JOIN metadata met
        ON pub.pubmed_id = met.pubmed_id
    ),
    data AS (
        SELECT
            tax_id,
            CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) AS year,
            COUNT(*) AS count
        FROM joined
        WHERE pubdate IS NOT NULL
        GROUP BY
            tax_id,
            CAST(SUBSTR(pubdate, 1, 4) AS INTEGER)
    )
    SELECT
        tax_id,
        year,
        SUM(count) OVER (
            PARTITION BY tax_id
            ORDER BY year ASC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_publications
    FROM data
    ORDER BY
        tax_id,
        year
""").write_csv(f"{OUTPUT_FOLDER}/cumulative_publications_by_taxon.csv")
