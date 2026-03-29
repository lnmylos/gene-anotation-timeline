"""Aggregate molecular function class trends by publication year."""

import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED = BASE_DIR / "data" / "processed"

con = duckdb.connect()

# --- 1. Load tables ---
con.execute(
    f"""
    CREATE TABLE gene2pubmed AS
    SELECT gene_id, pubmed_id
    FROM read_csv_auto('{PROCESSED}/selected_gene2pubmed.csv')
"""
)

con.execute(
    f"""
    CREATE TABLE pubmed_meta AS
    SELECT
        pubmed_id,
        CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) AS year
    FROM read_csv_auto('{PROCESSED}/gene2pubmed_metadata.csv')
    WHERE LENGTH(pubdate) >= 4
"""
)

con.execute(
    f"""
    CREATE TABLE gene2go AS
    SELECT DISTINCT gene_id, go_id
    FROM read_csv_auto('{PROCESSED}/selected_gene2go.csv')
    WHERE category = 'Function'
"""
)

# Fix go_hierarchy: drop broken parent_1 rows,
# then keep only the deepest parent per child (= level-1 MF class)
con.execute(
    f"""
    CREATE TABLE mf_class AS
    SELECT DISTINCT ON (child)
        child   AS go_id,
        go_id   AS mf_class_id,
        go_term AS mf_class
    FROM read_csv_auto('{PROCESSED}/go_hierarchy.csv')
    WHERE parent_level NOT IN ('child', 'parent_1')
    ORDER BY child, parent_level DESC
"""
)

# --- 2. Join: gene → pubmed → year → go → mf_class ---
con.execute(
    """
    CREATE TABLE joined AS
    SELECT
        g2p.gene_id,
        g2p.pubmed_id,
        pm.year,
        g2g.go_id,
        mc.mf_class_id,
        mc.mf_class
    FROM gene2pubmed g2p
    JOIN pubmed_meta   pm  ON g2p.pubmed_id = pm.pubmed_id
    JOIN gene2go       g2g ON g2p.gene_id   = g2g.gene_id
    JOIN mf_class      mc  ON g2g.go_id     = mc.go_id
    WHERE pm.year BETWEEN 1950 AND 2025
"""
)

# --- 3. Aggregate ---
final = con.sql(
    """
    SELECT
        mf_class,
        mf_class_id,
        year,
        COUNT(DISTINCT gene_id)  AS n_genes,
        COUNT(DISTINCT pubmed_id) AS n_papers,
        ROUND(
            100.0 * COUNT(DISTINCT pubmed_id)
            / SUM(COUNT(DISTINCT pubmed_id)) OVER (PARTITION BY year),
            2
        ) AS pct_of_year
    FROM joined
    GROUP BY mf_class, mf_class_id, year
    ORDER BY year, n_papers DESC
"""
)

final.write_csv(str(PROCESSED / "mf_class_by_year.csv"))
print("Done — saved to mf_class_by_year.csv")
# print(f"Rows: {con.execute('SELECT COUNT(*) FROM mf_class_by_year').fetchone()[0]}")
