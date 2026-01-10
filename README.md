# gene-anotation-timeline

# Temporal Dynamics of Gene Annotation

This project studies how gene functional annotation accumulates over time
using public NCBI data.

This study does not attempt to infer the true discovery date of genes, which is not directly available in public databases. Instead, it focuses on curated functional annotations and publication evidence as observable proxies for the accumulation of biological knowledge.

## Organisms

- Homo sapiens
- Saccharomyces cerevisiae
- Escherichia coli

## Core Questions

- How long does it take for genes to receive functional annotation?
- How does annotation velocity differ across organisms?
- Which genes remain unannotated for long periods?

## Data Sources

- NCBI Gene:
[Gene Info](https://ftp.ncbi.nlm.nih.gov/gene/DATA/GENE_INFO/)

  - _E.coli_
  - _Homo sapiens_
  - _Saccharomyces c._
  
- RefSeq
- PubMed

Project Struture

```
gene-annotation-time/
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── qa_kpi/
│
├── pipelines/
│   ├── extract/
│   │     ├── download_info.py
│   │     ├── query_api_eutils.py
│   │
│   ├── transform/
│   │     ├── column_selection.py
│   │
│   ├── qa_kpis/
│        ├── qa_kpis.py
│
├── docs/
│
├── analysis/
│
├── config/
│   └── data_description.yaml
│
├── .gitignore
├── requirements.txt
└── README.md
```
