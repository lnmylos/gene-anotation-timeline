"""Scripts to create the QA of files"""

from pathlib import Path
import os
import duckdb
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
INPUT_DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DATA_DIR = BASE_DIR / "data" / "qa_kpi"

file_list_raw = os.listdir(RAW_DATA_DIR)
file_list_selected = [f for f in os.listdir(INPUT_DATA_DIR) if "selected" in f]


## Size and unicity
sizes = []
for file in file_list_raw:

    file_name = file.split(".")[0]

    # Raw data
    raw_nb_lines = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(*) 
            FROM read_csv('{RAW_DATA_DIR}/{file_name}.gz', HEADER=True, delim='\t')
        """
    ).fetchone()[0]

    raw_unique_gene_id = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(DISTINCT "GeneID")
            FROM read_csv('{RAW_DATA_DIR}/{file_name}.gz', HEADER=True, delim='\t')
        """
    ).fetchone()[0]

    # Selected data
    selected_nb_lines = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(*) 
            FROM read_csv('{INPUT_DATA_DIR}/selected_{file_name}.csv')
        """
    ).fetchone()[0]

    selected_unique_gene_id = duckdb.query(  # type: ignore[index]
        f"""
            SELECT 
                COUNT(DISTINCT gene_id)
            FROM read_csv('{INPUT_DATA_DIR}/selected_{file_name}.csv')
        """
    ).fetchone()[0]

    sizes.append(
        {
            "file": file_name,
            "raw_nb_lines": raw_nb_lines,
            "selected_nb_lines": selected_nb_lines,
            "raw_unique_gene_id": raw_unique_gene_id,
            "selected_unique_gene_id": selected_unique_gene_id,
        }
    )

df = pd.DataFrame(sizes)
df.to_csv(f"{OUTPUT_DATA_DIR}/sizes.csv")


# Gene Info
## General Info
duckdb.query(
    f"""
        SELECT
            tax_id,
            count(gene_id) as nb_genes,
            count(distinct gene_id) as nb_unique_genes,
            count(symbol) as nb_symbols,
            count(distinct symbol) as nb_unique_symbols,
            count(type_of_gene) as nb_types,
            count(distinct type_of_gene) as nb_unique_types,
            MAX(modification_date) as max_date,
            MIN(modification_date) as min_date
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene_info.csv')
        GROUP BY tax_id
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene_info.csv")


## Type of genes
duckdb.query(
    f"""
        WITH gene_types as (
        SELECT distinct type_of_gene FROM read_csv('{INPUT_DATA_DIR}/selected_gene_info.csv')
        ),
        human as (
        SELECT
            tax_id,
            type_of_gene,
            count(gene_id) as nb_of_genes
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene_info.csv')
        WHERE tax_id = '9606'
        GROUP BY 
            type_of_gene,
            tax_id
        ),
        scharomyces as (
            SELECT
            tax_id,
            type_of_gene,
            count(gene_id) as nb_of_genes
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene_info.csv')
        WHERE tax_id = '559292'
        GROUP BY 
            type_of_gene,
            tax_id
        ),
        ecoli as (
            SELECT
            tax_id,
            type_of_gene,
            count(gene_id) as nb_of_genes
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene_info.csv')
        WHERE tax_id = '511145'
        GROUP BY 
            type_of_gene,
            tax_id
        ),
        all_tables as (
            SELECT 
                gt.type_of_gene, 
                hu.nb_of_genes as "9606",
                sa.nb_of_genes as "559292",
                ec.nb_of_genes as "511145"
            FROM gene_types gt
            FULL JOIN human hu ON gt.type_of_gene = hu.type_of_gene
            FULL JOIN scharomyces sa ON gt.type_of_gene = sa.type_of_gene
            FULL JOIN ecoli ec ON gt.type_of_gene = ec.type_of_gene
        )
        SELECT * FROM all_tables ORDER BY "9606" DESC
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene_info_type_genes.csv")


# Gene2Go
## General Info

duckdb.query(
    f"""
        SELECT
            tax_id,
            count(gene_id) as nb_genes,
            count(distinct gene_id) as nb_unique_genes,
            count(go_id) as nb_go_id,
            count(distinct go_id) as nb_unique_go_id,
            count(evidence) as nb_evidence,
            count(distinct evidence) as nb_unique_evidence,
            count(qualifier) as nb_qualifier,
            count(distinct qualifier) as nb_unique_qualifier,
            count(go_term) as nb_go_term,
            count(distinct go_term) as nb_unique_go_term,
            count(category) as nb_categories,
            count(distinct category) as nb_unique_category
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
        GROUP BY tax_id
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene2go.csv")

## Go by Gene
duckdb.query(
    f"""
        WITH counts as (
            SELECT
                tax_id,
                gene_id,
                count(go_term) as nb_go_term
            FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
            GROUP BY tax_id, gene_id
        ),
        averages as (
            SELECT
                tax_id,
                min(nb_go_term) as min_go_term,
                max(nb_go_term) as max_go_term,
                median(nb_go_term) as median_go_term,
                avg(nb_go_term) as mean_go_term,
                --sem(nb_go_term) as sem_go_term,
                stddev_pop(nb_go_term) as stad_go_term
            FROM counts
            GROUP BY tax_id
        )
        SELECT * FROM averages
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene2go_means.csv")

## Categories
duckdb.query(
    f"""
        SELECT
            tax_id,
            category,
            count(gene_id) as nb_gene_id,
            count(go_term) as nb_go_term
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
        GROUP BY tax_id, category
        ORDER BY category
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene2go_categories.csv")


## Terms
duckdb.query(
    f"""
        SELECT
            tax_id,
            go_term,
            count(gene_id) as nb_gene_id,
            count(go_term) as nb_go_term
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
        GROUP BY tax_id, go_term
        ORDER BY go_term
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene2go_go_term.csv")

## Evidence
duckdb.query(
    f"""
        WITH evidences as (
            SELECT distinct evidence FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
        ),
        human as (
            SELECT
                evidence,
                count(gene_id) as nb_genes
            FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
            WHERE tax_id = '9606'
            GROUP BY evidence
        ),
        sacharomyces as (
            SELECT
                evidence,
                count(gene_id) as nb_genes
            FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
            WHERE tax_id = '559292'
            GROUP BY evidence
        ),
        ecoli as (
            SELECT
                evidence,
                count(gene_id) as nb_genes
            FROM read_csv('{INPUT_DATA_DIR}/selected_gene2go.csv')
            WHERE tax_id = '511145'
            GROUP BY evidence
        ),
        all_tables as (
            SELECT
                ev.evidence,
                hu.nb_genes as "9606",
                sa.nb_genes as "559292",
                ec.nb_genes as "511145"
            FROM evidences ev
            FULL JOIN human hu ON ev.evidence = hu.evidence
            FULL JOIN sacharomyces sa ON ev.evidence = sa.evidence
            FULL JOIN ecoli ec ON ev.evidence = ec.evidence
        )
        SELECT * FROM all_tables ORDER BY "9606" DESC
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene2go_evidences.csv")


# Gene History
duckdb.query(
    f"""
        SELECT
            tax_id,
            count(gene_id) as nb_genes,
            count(distinct gene_id) as nb_unique_genes,
            count(discontinued_gene_id) as nb_discontinued_gene_ids,
            count(distinct discontinued_gene_id) as nb_unique_discontinued_gene_ids,
            count(discontinued_symbol) as nb_discontinued_symbol,
            count(distinct discontinued_symbol) as nb_unique_discontinued_symbol,
            MAX(discontinue_date) as max_date,
            MIN(discontinue_date) as min_date
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene_history.csv')
        GROUP BY tax_id
        ORDER BY tax_id ASC
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene_history.csv")

duckdb.query(
    f"""
        WITH by_gene as (
            SELECT
                tax_id,
                gene_id,
                count(discontinued_gene_id) as nb_discontinued
            FROM read_csv('{INPUT_DATA_DIR}/selected_gene_history.csv')
            GROUP BY tax_id, gene_id
        ),
        aggregated as (
            SELECT
                tax_id,
                min(nb_discontinued) as min_discontinued,
                max(nb_discontinued) as max_discontinued,
                median(nb_discontinued) as median_discontinued,
                avg(nb_discontinued) as mean_discontinued,
                stddev_pop(nb_discontinued) as stad_discontinued
            FROM by_gene
            GROUP BY tax_id
        )
        SELECT * FROM aggregated ORDER BY tax_id ASC
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene_history_discontinued.csv")

duckdb.query(
    f"""
        WITH years as (
            SELECT
                tax_id,
                date_part('year', discontinue_date::date) as year,
                discontinued_gene_id
            FROM read_csv('{INPUT_DATA_DIR}/selected_gene_history.csv') 
        ), 
        aggregated as (
            SELECT
                tax_id,
                year,
                count(discontinued_gene_id) as nb_discontinued_genes
            FROM years
            GROUP BY tax_id, year
        )
        SELECT * FROM aggregated ORDER BY tax_id, year ASC
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene_history_discontinued_by_year.csv")

# Gene2PubMed
duckdb.query(
    f"""
        SELECT
            tax_id,
            count(pubmed_id) as nb_total_publications,
            count(distinct pubmed_id) as nb_distinct_publications
        FROM read_csv('{INPUT_DATA_DIR}/selected_gene2pubmed.csv') 
        GROUP BY tax_id
        ORDER BY tax_id ASC
    """
).write_csv(f"{OUTPUT_DATA_DIR}/info_gene2pubmed.csv")
