# News Article Processing & Knowledge Graph

Python implementation covering article normalization, weekly topic aggregation, entity extraction evaluation, and a lightweight knowledge graph.

## Project Structure

- `main.py` — Runs all three parts in sequence with formatted output and explanations.
- `src/article_cleaning.py` — Parses mixed date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `YYYY/MM/DD`, `DD/MM/YYYY`), normalizes whitespace and topic casing, removes duplicates, and flags conflicting duplicates.
- `src/weekly_aggregation.py` — Aggregates cleaned articles by `(topic, iso_year, iso_week)` using ISO-8601 Monday–Sunday calendar weeks.
- `src/entity_evaluation.py` — Computes per-category, micro, and macro precision, recall, and F1 scores along with false positives and false negatives.
- `src/knowledge_graph.py` — Builds a sample multi-article entity graph and queries organizations co-mentioned with a given person or located in a given city.
- `tests/test_pipeline.py` — Unit tests covering date parsing, cleaning/conflicts, weekly counts, entity evaluation, and graph queries.

## How to Run

```bash
python main.py
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

When prompted in Part B2, enter a person's name from the graph (`Maria Gomez` or `Priya Nair`), or press Enter to use `Maria Gomez`.

## Output

### Part A — Article Cleaning & Weekly Counts

![Part A Output](screenshots/part_a.png)

### Part B1 — Entity Extraction Evaluation

![Part B1 Evaluation](screenshots/part_b1.png)

### Part B2 — Knowledge Graph & Co-Mention Query

![Part B2 Knowledge Graph](screenshots/part_b2.png)
