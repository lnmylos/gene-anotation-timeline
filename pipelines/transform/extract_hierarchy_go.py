"""Extract hierarchy for Go terms"""

from pathlib import Path
import pandas as pd
import duckdb
import networkx
import obonet


BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DATA_FILE = BASE_DIR / "data" / "raw" / "go.obo"
INPUT_CSV = BASE_DIR / "data" / "processed" / "selected_gene2go.csv"
OUTPUT_DATA_DIR = BASE_DIR / "data" / "processed"


graph = obonet.read_obo(RAW_DATA_FILE)

df = pd.read_csv(INPUT_CSV)
print(len(df))


conn = duckdb.connect(database=":memory:")
conn.execute(
    """
    CREATE TABLE go_table (
        child VARCHAR,
        parent_level VARCHAR,
        go_id VARCHAR,
        go_term VARCHAR
    )
"""
)


id_to_name = {id_: data.get("name") for id_, data in graph.nodes(data=True)}

name_to_id = {
    data["name"]: id_ for id_, data in graph.nodes(data=True) if "name" in data
}

results = []
for child_node in df["go_id"]:

    try:

        paths = networkx.all_simple_paths(
            graph, source=child_node, target=name_to_id["molecular_function"]
        )

        for path in paths:
            results.append(
                {
                    "child": child_node,
                    "parent_level": "child",
                    "go_id": child_node,
                    "go_term": id_to_name[child_node],
                }
            )
            for i, node in enumerate(path[:-1]):
                results.append(
                    {
                        "child": child_node,
                        "parent_level": f"parent_{i+1}",
                        "go_id": node,
                        "go_term": id_to_name[node],
                    }
                )
    except:
        results.append(
            {
                "child": child_node,
                "parent_level": "child",
                "go_id": child_node,
                "go_term": "",
            }
        )

insert_sql = (
    "INSERT INTO go_table (child, parent_level, go_id, go_term) VALUES (?, ?, ?, ?)"
)
values = [
    (result["child"], result["parent_level"], result["go_id"], result["go_term"])
    for result in results
]
conn.executemany(insert_sql, values)

conn.sql("SELECT * FROM go_table").write_csv(str(OUTPUT_DATA_DIR / "go_hierarchy.csv"))
