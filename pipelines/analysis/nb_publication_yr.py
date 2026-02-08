"""Number of cumulative the publictions by the time"""

from pathlib import Path
import duckdb


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_INPUT = BASE_DIR / "data" / "processed" / "gene2pubmed_metadata.csv"
OUTPUT_FOLDER = BASE_DIR / "data" / "analysis"

duckdb.query(
    f"""
    with data as (
        select
            CAST(SUBSTR(pubdate, 1, 4) AS INTEGER) as pubdate,
            count(*) as count
        from read_csv('{DATA_INPUT}')
        group by CAST(SUBSTR(pubdate, 1, 4) AS INTEGER)
)
select
  pubdate,
  sum(count) over (order by pubdate asc rows between unbounded preceding and current row) as nb_publications
from data
"""
).write_csv(f"{OUTPUT_FOLDER}/total_cumulative_publication_rate.csv")
