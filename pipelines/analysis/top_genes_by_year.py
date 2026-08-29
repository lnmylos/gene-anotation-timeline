"""Top 20 most-published genes per year, and genes never published"""

import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED = BASE_DIR / "data" / "processed"
ANALYSIS = BASE_DIR / "data" / "analysis"

con = duckdb.connect()

con.execute(f"""
    CREATE TABLE gene_info AS
    SELECT
        gene_id,
        symbol,
        type_of_gene
    FROM read_csv_auto('{PROCESSED}/selected_gene_info.csv')
    WHERE tax_id = 9606
""")

con.execute(f"""
    CREATE TABLE gene2pubmed AS
    SELECT
        gene_id,
        pubmed_id
    FROM read_csv_auto('{PROCESSED}/selected_gene2pubmed.csv')
    WHERE tax_id = 9606
""")

con.execute(f"""
    CREATE TABLE pubmed_meta AS
    SELECT
        pubmed_id,
        CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) AS year
    FROM read_csv_auto('{PROCESSED}/gene2pubmed_metadata.csv')
    WHERE LENGTH(pubdate) >= 4
""")

top_genes = con.sql("""
    WITH papers AS (
        SELECT
            pm.year,
            g.gene_id,
            gi.symbol,
            gi.type_of_gene,
            COUNT(DISTINCT g.pubmed_id) AS n_papers
        FROM gene2pubmed g
        JOIN pubmed_meta pm
            ON g.pubmed_id = pm.pubmed_id
        JOIN gene_info gi
            ON g.gene_id = gi.gene_id
        WHERE pm.year BETWEEN 1966 AND 2023
        GROUP BY
            pm.year,
            g.gene_id,
            gi.symbol,
            gi.type_of_gene
    ),
    year_totals AS (
        SELECT year, SUM(n_papers) AS total_papers_year
        FROM papers
        GROUP BY year
    ),
    ranked AS (
        SELECT
            p.year,
            p.gene_id,
            p.symbol,
            p.type_of_gene,
            p.n_papers,
            ROUND(100.0 * p.n_papers / yt.total_papers_year, 2) AS pct_of_year_total,
            RANK() OVER (PARTITION BY p.year ORDER BY p.n_papers DESC) AS rnk
        FROM papers p
        JOIN year_totals yt
            ON p.year = yt.year
    )
    SELECT
        year,
        gene_id,
        symbol,
        type_of_gene,
        n_papers,
        pct_of_year_total
    FROM ranked
    WHERE rnk <= 20
    ORDER BY
        year,
        rnk
""").df()

never_published = con.sql("""
    SELECT
        gi.gene_id,
        gi.symbol,
        gi.type_of_gene
    FROM gene_info gi
    LEFT JOIN (SELECT DISTINCT gene_id FROM gene2pubmed) g2p
        ON gi.gene_id = g2p.gene_id
    WHERE g2p.gene_id IS NULL
    ORDER BY gi.symbol
""").df()

top_genes_path = ANALYSIS / "top_genes_by_year.csv"
never_published_path = ANALYSIS / "never_published_genes.csv"

top_genes.to_csv(top_genes_path, index=False)
never_published.to_csv(never_published_path, index=False)

print("Done")
