# gene-anotation-timeline

# Temporal Dynamics of Gene Annotation

This project studies how gene functional annotation accumulates over time
using public NCBI data.

## Organisms

- Homo sapiens
- Saccharomyces cerevisiae
- Escherichia coli

## Core Questions

- How long does it take for genes to receive functional annotation?
- How does annotation velocity differ across organisms?
- Which genes remain unannotated for long periods?

## Data Sources

- NCBI Gene
- RefSeq
- PubMed

Project Struture

```
gene-annotation-time/
│
├── data/
│   ├── raw/
│   ├── processed/
│
├── pipelines/
│   ├── extract/
│   ├── transform/
│
├── analysis/
│
├── dashboard/
│
├── reports/
│
├── notebooks/
│
├── config/
│   └── organisms.yaml
│
├── .gitignore
├── requirements.txt
└── README.md
```
