"""Number of cumulative the publictions by the time"""

from pathlib import Path
import duckdb


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_INPUT = BASE_DIR / "data" / "processed" / "gene2pubmed_metadata.csv"
OUTPUT_FOLDER = BASE_DIR / "data" / "analysis"


duckdb.query(
    f"""SELECT
        source,
        CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) AS year,
        COUNT(*) AS count
    FROM read_csv('{DATA_INPUT}')
    WHERE pubdate IS NOT NULL
    GROUP BY source, CAST(SUBSTR(pubdate, 1, 4) AS INTEGER)
    ORDER BY CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) ASC, COUNT(*) DESC
    """
).write_csv(f"{OUTPUT_FOLDER}/source_by_year.csv")

duckdb.query(
    f"""SELECT
        source,
        COUNT(*) AS count
    FROM read_csv('{DATA_INPUT}')
    WHERE pubdate IS NOT NULL
    GROUP BY source
    ORDER BY COUNT(*) desc
    """
).write_csv(f"{OUTPUT_FOLDER}/sources_counts.csv")