"""Share of genes never published, by gene type"""

import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
PROCESSED = BASE_DIR / "data" / "processed"
ANALYSIS = BASE_DIR / "data" / "analysis"

con = duckdb.connect()

con.execute(f"""
    CREATE TABLE gene_info AS
    SELECT gene_id, type_of_gene
    FROM read_csv_auto('{PROCESSED}/selected_gene_info.csv')
    WHERE tax_id = 9606
""")

con.execute(f"""
    CREATE TABLE gene2pubmed AS
    SELECT gene_id, pubmed_id
    FROM read_csv_auto('{PROCESSED}/selected_gene2pubmed.csv')
    WHERE tax_id = 9606
""")

result = con.sql("""
    WITH published AS (
        SELECT DISTINCT gene_id FROM gene2pubmed
    )
    SELECT
        gi.type_of_gene,
        COUNT(*) AS total_genes,
        COUNT(*) FILTER (WHERE p.gene_id IS NULL) AS never_published,
        ROUND(
            100.0 * COUNT(*) FILTER (WHERE p.gene_id IS NULL) / COUNT(*),
            2
        ) AS pct_never_published
    FROM gene_info gi
    LEFT JOIN published p
        ON gi.gene_id = p.gene_id
    GROUP BY gi.type_of_gene
    ORDER BY pct_never_published DESC
""").df()

out_path = ANALYSIS / "never_published_by_type.csv"
result.to_csv(out_path, index=False)
print(f"Done — {len(result)} gene types written to {out_path}")
print(result.to_string(index=False))
