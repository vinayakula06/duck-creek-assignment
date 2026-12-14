# News Article Entity Extraction & Knowledge Graph

Zero-dependency Python 3 implementation covering article cleaning, ISO calendar-week aggregation, entity extraction evaluation, and a schema-validated knowledge graph.

## Overview

| Part | Module | Responsibility |
|---|---|---|
| A | [src/article_cleaning.py](src/article_cleaning.py), [src/weekly_aggregation.py](src/weekly_aggregation.py) | Normalizes dates/topics, deduplicates titles, flags conflicts, and counts articles per topic per ISO week |
| B1 | [src/entity_evaluation.py](src/entity_evaluation.py) | Computes per-category, strict micro, macro, and name-only Precision / Recall / F1 plus FP/FN breakdowns |
| B2 | [src/knowledge_graph.py](src/knowledge_graph.py) | Schema-enforced entity graph with multi-article co-mention and location queries |
| Runner | [main.py](main.py) | Executes Parts A, B1, and B2 with formatted output and explanations |
| Tests | [tests/test_pipeline.py](tests/test_pipeline.py) | Unit tests for date parsing, cleaning, weekly counts, evaluation, and graph schema rules |

## How to Run

Uses only the Python standard library — no `pip install` required:

```bash
python main.py
```

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

When prompted in Part B2, enter a person's name (`Maria Gomez` or `Priya Nair`), or press Enter to use `Maria Gomez`.

## Key Design Decisions

- **Mixed date formats & week boundaries (Part A):** `08/01/2026` is parsed as `MM/DD/YYYY` (`2026-08-01`) to align with its duplicate ISO record. Calendar weeks follow ISO 8601 (Monday–Sunday), keeping both `2026-08-03` (Mon) and `2026-08-09` (Sun) inside `2026-W32`.
- **Strict vs. span scoring (Part B1):** Reports both strict `(type, name)` scores (`0.67`) and entity-name-only span F1 (`1.00`), isolating the `"Denver"` `Location` → `Organization` swap (`"city of Denver"`).
- **Schema-enforced graph (Part B2):** Validates `(source_label, relation, target_label)` on `add_edge` (`worksAt`, `locatedIn`, `mentions`), preventing mislabeled entities from corrupting graph edges. Equivalent Cypher query:

```cypher
MATCH (p:Person {name: $name})<-[:mentions]-(:Article)-[:mentions]->(o:Organization)
RETURN DISTINCT o.name
```

## Output

### Part A — Article Cleaning & Weekly Counts

![Part A Diagram](screenshots/part_a_diagram.png)

![Part A Output](screenshots/part_a.png)

### Part B1 — Entity Extraction Evaluation

![Part B1 Diagram](screenshots/part_b1_diagram.png)

![Part B1 Evaluation](screenshots/part_b1.png)

### Part B2 — Knowledge Graph & Co-Mention Query

![Part B2 Diagram](screenshots/part_b2_diagram.png)

![Part B2 Knowledge Graph](screenshots/part_b2.png)

### Unit Tests

![Unit Tests](screenshots/tests.png)
