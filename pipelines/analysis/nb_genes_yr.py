"""Number cumulative of genes being published by time"""

from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_INPUT_METADATA = BASE_DIR / "data" / "processed" / "gene2pubmed_metadata.csv"
DATA_INPUT_PUBMED = BASE_DIR / "data" / "processed" / "selected_gene2pubmed.csv"
DATA_INPUT_INFO = BASE_DIR / "data" / "processed" / "selected_gene_info.csv"
DATA_INPUT_CUMULATIVE = (
    BASE_DIR / "data" / "analysis" / "cumulative_publications_by_taxon.csv"
)
OUTPUT_FOLDER = BASE_DIR / "data" / "analysis"

con = duckdb.connect()

con.execute(f"""
    CREATE TABLE gene2pubmed AS
    SELECT gene_id, pubmed_id
    FROM read_csv_auto('{DATA_INPUT_PUBMED}')
""")

con.execute(f"""
    CREATE TABLE pubmed_meta AS
    SELECT
        pubmed_id,
        CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) AS year
    FROM read_csv_auto('{DATA_INPUT_METADATA}')
    WHERE LENGTH(pubdate) >= 4
""")

con.execute(f"""
    CREATE TABLE gene_info AS
    SELECT
        tax_id,
        gene_id,
        type_of_gene
    FROM read_csv_auto('{DATA_INPUT_INFO}')
    WHERE tax_id = '9606'
    """)

con.execute(f"""
    CREATE TABLE cumulative_papers AS
    SELECT
        tax_id,
        year,
        cumulative_publications
    FROM read_csv_auto('{DATA_INPUT_CUMULATIVE}')
    WHERE tax_id = '9606'
    """)

con.execute("""
    CREATE TABLE joined AS
    SELECT
        gi.tax_id,
        gi.gene_id,
        gi.type_of_gene,
        gp.pubmed_id,
        pm.year
    FROM gene_info gi
    LEFT JOIN gene2pubmed gp ON gi.gene_id = gp.gene_id
    LEFT JOIN pubmed_meta pm ON gp.pubmed_id = pm.pubmed_id
    WHERE gi.tax_id = '9606'
    ORDER BY pm.year, gi.type_of_gene
    """)

# First time genes get published by type
con.execute("""
    CREATE TABLE first_pub AS
    SELECT
            tax_id,
            gene_id,
            type_of_gene,
            MIN(year) AS first_year
        FROM joined
        WHERE tax_id = '9606' AND year is not null
        GROUP BY tax_id, gene_id, type_of_gene
        ORDER BY type_of_gene, first_year
    """)
con.sql("SELECT * FROM first_pub").write_csv(str(OUTPUT_FOLDER / "first_time_yr.csv"))


# Newly published genes per year (all gene types)
con.execute("""
        CREATE TABLE new_genes_per_year AS
        SELECT
            tax_id,
            first_year AS year,
            COUNT(DISTINCT gene_id) AS new_genes
        FROM first_pub
        WHERE tax_id = '9606' and first_year is not null
        GROUP BY tax_id, first_year
        ORDER BY first_year
        """)
con.sql("SELECT * FROM new_genes_per_year").write_csv(
    str(OUTPUT_FOLDER / "new_genes_per_year.csv")
)


# Newly published genes per year (by gene types)
con.execute("""
    CREATE TABLE new_genes_per_year_by_type AS
        SELECT
            tax_id,
            type_of_gene,
            first_year AS year,
            COUNT(DISTINCT gene_id) AS new_genes
        FROM first_pub
        WHERE tax_id = '9606' and first_year is not null
        GROUP BY tax_id, type_of_gene, first_year
        ORDER BY tax_id, type_of_gene, first_year
    """)
con.sql("SELECT * FROM new_genes_per_year_by_type").write_csv(
    str(OUTPUT_FOLDER / "new_genes_per_year_by_type.csv")
)

gene_published_by_year = con.sql("""SELECT
        ng.tax_id,
        ng.year,
        ng.new_genes,
        SUM(ng.new_genes) OVER (
            PARTITION BY ng.tax_id
            ORDER BY ng.year
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_genes,
        cy.cumulative_publications
    FROM new_genes_per_year ng
    LEFT JOIN cumulative_papers cy
        ON ng.year = cy.year and ng.tax_id = cy.tax_id
    WHERE ng.year is not null
    ORDER BY
        ng.tax_id,
        ng.year
    """)
gene_published_by_year.write_csv(str(OUTPUT_FOLDER / "published_genes_yr.csv"))

gene_published_by_year_by_type = con.sql("""SELECT
        tax_id,
        type_of_gene,
        year,
        new_genes,
        SUM(new_genes) OVER (
            PARTITION BY tax_id, type_of_gene
            ORDER BY year
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_genes
    FROM new_genes_per_year_by_type
    WHERE year is not null
    ORDER BY
        tax_id,
        type_of_gene,
        year
    """)
gene_published_by_year_by_type.write_csv(
    str(OUTPUT_FOLDER / "published_genes_yr_by_type.csv")
)


print("Done")
