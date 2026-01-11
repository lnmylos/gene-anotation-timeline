"""Preparation of the timeline file"""

from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
GENE_INFO = BASE_DIR / "data" / "processed" / "selected_gene_info.csv"
GENE_HISTORY = BASE_DIR / "data" / "processed" / "selected_gene_history.csv"
GENE_TO_PUBMED = BASE_DIR / "data" / "processed" / "selected_gene2pubmed.csv"
ENRICH_PUBMED = BASE_DIR / "data" / "processed" / "gene2pubmed_metadata.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "gene_timeline.csv"

df = duckdb.query(
    f"""
    WITH gene_info AS (
        SELECT 
            tax_id,
            CAST(gene_id AS VARCHAR) AS gene_id,
            symbol,
            type_of_gene,
            date_part('year', modification_date::date) as yr_last_modification
        FROM read_csv('{GENE_INFO}')
    ),

    gene_merge_counts AS (
    SELECT
        tax_id,
        CAST(gene_id AS VARCHAR) AS gene_id,
        COUNT(*) AS nb_merged_genes,
        MIN(date_part('year', discontinue_date)) AS min_yr_discontinued,
        MAX(date_part('year', discontinue_date)) AS max_yr_discontinued
    FROM read_csv('{GENE_HISTORY}')
    GROUP BY 
        tax_id, 
        gene_id
    ),

    discontinued_flags AS (
    SELECT
        tax_id,
        CAST(discontinued_gene_id AS VARCHAR) AS gene_id,
        1 AS was_discontinued
    FROM read_csv('{GENE_HISTORY}')
    ),

    gene_pubmed AS (
        SELECT
            gp.tax_id,
            CAST(gp.gene_id AS VARCHAR) AS gene_id,
            gp.pubmed_id,
            CAST(SUBSTR(pm.pubdate, 1, 4) AS INTEGER) AS yr_publication
        FROM read_csv('{GENE_TO_PUBMED}') gp
        LEFT JOIN read_csv('{ENRICH_PUBMED}') pm 
            ON gp.pubmed_id = pm.pubmed_id
    ),

    agregated_pubmed AS (
        SELECT
            tax_id,
            gene_id,
            COUNT(pubmed_id) AS nb_pubmed_id,
            MIN(yr_publication) AS min_yr_publication,
            MAX(yr_publication) AS max_yr_publication
        FROM gene_pubmed
        GROUP BY
            tax_id,
            gene_id
    )
    SELECT
        gi.tax_id,
        gi.gene_id,
        gi.symbol,
        gi.type_of_gene,
        gi.yr_last_modification,
        COALESCE(df.was_discontinued, 0) AS was_discontinued,
        mc.min_yr_discontinued,
        mc.max_yr_discontinued,
        mc.nb_merged_genes,
        pm.nb_pubmed_id,
        pm.min_yr_publication,
        pm.max_yr_publication
    FROM gene_info gi
    LEFT JOIN gene_merge_counts mc ON 
        gi.tax_id = mc.tax_id 
        AND gi.gene_id = mc.gene_id
    LEFT JOIN discontinued_flags df ON
        gi.tax_id = df.tax_id 
        AND gi.gene_id = df.gene_id
    LEFT JOIN agregated_pubmed pm ON 
        gi.tax_id = pm.tax_id 
        AND gi.gene_id = pm.gene_id
"""
).write_csv(f"{OUTPUT_FILE}")
