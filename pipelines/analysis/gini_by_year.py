"""Compute Gini + top-10 share per year"""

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

result = con.sql("""
    WITH papers AS (
    SELECT
        pm.year,
        g.gene_id,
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
        gi.type_of_gene
),
ranked AS (
    SELECT
        year,
        type_of_gene,
        gene_id,
        n_papers,
        ROW_NUMBER() OVER (PARTITION BY year, type_of_gene ORDER BY n_papers ASC) AS row_num,
        RANK() OVER (PARTITION BY year, type_of_gene ORDER BY n_papers DESC) AS rnk,
        COUNT(*) OVER (PARTITION BY year, type_of_gene) AS n
    FROM papers
)
SELECT
    year,
    type_of_gene,
    ROUND(
        (2.0 * SUM(row_num * n_papers) - (n + 1) * SUM(n_papers))
        / (n * SUM(n_papers)),
        4
    ) AS gini,
    ROUND(
        100.0 * SUM(CASE WHEN rnk <= 10 THEN n_papers ELSE 0 END)
        / SUM(n_papers),
        2
    ) AS top10_share,
    SUM(n_papers) AS total_papers,
    COUNT(DISTINCT gene_id) AS total_genes
FROM ranked
GROUP BY year, type_of_gene, n
ORDER BY year, type_of_gene
""").df()

out_path = ANALYSIS / "gini_by_year.csv"
result.to_csv(out_path, index=False)
print(f"Done — {len(result)} years written to {out_path}")
print(result.tail(10).to_string(index=False))
