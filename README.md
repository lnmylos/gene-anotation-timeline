# Gene annotation timeline

> 🚧 **Work in progress:** the article is published. But stronger quality checks and tests are coming to the code.

## Objective

For this work, we use public metadata from NCBI to follow where gene research attention has gone: how publications accumulated, when genes first appeared in the literature, how concentrated research is, and what it has talked about.

This repository holds the data pipeline. The results are presented in the article: [Gene annotation timeline](https://lnmylos.github.io/posts/gene-anotation-time-line/).

## Data sources

| Source | Data | Used for |
|---|---|---|
| [NCBI Gene FTP](https://ftp.ncbi.nlm.nih.gov/gene/DATA/) | `gene_info.gz` | Gene symbols and types |
| | `gene2pubmed.gz` | Links between genes and papers |
| | `gene_history.gz` | Discontinued and merged genes |
| | `gene2go.gz` | Quality checks only (not used in the article) |
| [NCBI E-utilities](https://eutils.ncbi.nlm.nih.gov/entrez/eutils) | `esummary` | Publication date, title, journal, authors |

The data is filtered to *Homo sapiens* (9606), *S. cerevisiae* (559292) and *E. coli* (511145). Data was collected in **December 2025**, meaning that recent years (2023, 2024 and 2025) are incomplete because indexing lags behind publication.

## Project structure

```
.
├── pipelines/
│   ├── extract/        # download NCBI files, fetch PubMed metadata
│   ├── transform/      # filter columns and organisms, build gene timeline
│   ├── qa_kpis/        # quality checks
│   └── analysis/       # result tables, run_analysis.sh
│       └── plots/      # charts, hero frames, run_plots.sh
├── data/
│   ├── raw/            # downloaded files (not uploaded)
│   ├── processed/      # intermediate files (not uploaded)
│   ├── analysis/       # final result tables (in this repo)
│   └── qa_kpi/         # quality check outputs (in this repo)
├── docs/assets/        # charts, fonts, hero frames (in this repo)
└── requirements.txt
```

## Pipeline

```mermaid
flowchart TD
    subgraph S1["1. Initial extraction and filtering"]
        DL
        RAW
        COL
        SEL
    end

    subgraph S2["2. Publication metadata extraction"]
        Q
        META
    end

    subgraph S3["3. Timeline and quality checks"]
        TL
        QA
    end

    subgraph S4["4. Analysis and charts"]
        STATS
        AGE
        WORDS
        TOPICS
        OUT
        PLOTS
        ASSETS
    end

    FTP[("NCBI Gene FTP")] --> DL["<b>download_info.py</b>"]
    DL --> RAW["data/raw"]
    RAW --> COL["<b>column_selection.py</b>"]
    COL --> SEL["Selected gene tables"]
    SEL --> Q["<b>query_api_eutils.py</b>"]
    API[("NCBI E-utilities")] --> Q
    Q --> META["PubMed metadata"]
    SEL --> TL["Gene timeline<br/><b>timeline_prep.py</b>"]
    META --> TL

    RAW --> QA["Quality checks<br/><b>qa_kpis.py</b>, <b>qa_timelines.py</b>"]
    SEL --> QA
    TL --> QA

    SEL --> STATS["Stats<br/><b>nb_genes_yr.py</b><br/><b>nb_publication_yr.py</b><br/><b>gini_by_year.py</b><br/><b>top_genes_by_year.py</b><br/><b>never_published_by_type.py</b>"]
    META --> STATS
    TL --> AGE["Years of publication<br/><b>publication_spam.py</b>"]
    META --> WORDS["Word frequencies, TF-IDF<br/><b>titles_analysis.py</b>"]
    META --> TOPICS["Topic clusters<br/>embeddings, UMAP, HDBSCAN<br/><b>topic_analysis.py</b>"]

    STATS --> OUT["data/analysis"]
    AGE --> OUT
    WORDS --> OUT
    TOPICS --> OUT
    OUT --> PLOTS["Plot scripts<br/><b>run_plots.sh</b>"]
    QA -->|gene type counts| PLOTS
    PLOTS --> ASSETS["docs/assets"]

    classDef ncbi fill:#DBEAFE,stroke:#2563EB,color:#1E252C
    classDef extract fill:#FFEDD5,stroke:#EA580C,color:#1E252C
    classDef etl fill:#CCFBF1,stroke:#0F8A8A,color:#1E252C
    classDef analysis fill:#F3E8FF,stroke:#800080,color:#1E252C

    class FTP,API ncbi
    class DL,Q extract
    class COL,TL,QA etl
    class STATS,AGE,WORDS,TOPICS,PLOTS analysis

    classDef stage fill:none,stroke:#9CA3AF,stroke-dasharray:4 4
    class S1,S2,S3,S4 stage
```

**Colors:** blue = NCBI sources, orange = extraction, teal = ETL and quality checks, purple = analysis and charts. Uncolored boxes are data.

## Engineering notes
- **SQL on large files:** DuckDB was used to filter and join the compressed NCBI files.
- **Polite and resumable API extraction:** PubMed metadata is fetched in batches of 200, pausing between requests, saved periodically and already saved IDs are skipped on reruns.
- **Quality checks:** dedicated scripts check the consistency and completeness of the extracted data.
- **Text analysis:** a biomedical language model [GanjinZero/coder_all](https://huggingface.co/GanjinZero/coder_all) converts publication titles into embeddings (saved for reuse). Titles are grouped into topics with UMAP and HDBSCAN, and TF-IDF picks out the words that characterise each topic and time period.

## How to run

Set `EMAIL` in `pipelines/extract/query_api_eutils.py`, then from the repo root:

```bash
pip install -r requirements.txt
mkdir -p data/processed

# 1. extract, transform and quality checks
python pipelines/extract/download_info.py
python pipelines/transform/column_selection.py
python pipelines/extract/query_api_eutils.py
python pipelines/transform/timeline_prep.py
python pipelines/qa_kpis/qa_kpis.py
python pipelines/qa_kpis/qa_timelines.py

# 2. analysis
bash pipelines/analysis/run_analysis.sh

# 3. charts
bash pipelines/analysis/plots/run_plots.sh
```
