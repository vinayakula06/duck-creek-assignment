from collections import defaultdict
from datetime import date

from src.article_cleaning import clean_articles
from src.entity_evaluation import evaluate_entities
from src.knowledge_graph import build_sample_graph
from src.weekly_aggregation import count_by_topic_and_week

SAMPLE_ARTICLES = [
    {"title": "City Council Approves New Transit Line", "topic": "local", "date": "2026-08-01"},
    {"title": "City Council Approves New Transit Line", "topic": "Local", "date": "08/01/2026"},
    {"title": "Tech Firm Announces Layoffs", "topic": "business", "date": "2026-08-03"},
    {"title": "Regional Team Wins Championship", "topic": "sports", "date": "2026-08-06"},
    {"title": "Tech Firm Opens New Office", "topic": "business", "date": "2026-08-09"},
]

REFERENCE_ENTITIES = {
    "People": ["Maria Gomez"],
    "Organizations": ["Northwind Logistics"],
    "Locations": ["Denver"],
}

PREDICTED_ENTITIES = {
    "People": ["Maria Gomez"],
    "Organizations": ["Northwind Logistics", "Denver"],
    "Locations": [],
}


def run_part_a():
    print("=== Part A: Article Cleaning & Weekly Topic Counts ===")
    result = clean_articles(SAMPLE_ARTICLES)
    cleaned = result["cleaned"]
    dupes = result["duplicates"]

    print(f"Cleaned articles ({len(cleaned)} unique from {len(SAMPLE_ARTICLES)} raw; {len(dupes)} duplicate removed):")
    for article in cleaned:
        print(f"  - {article['date'].isoformat()} | {article['topic']:<8} | {article['title']}")

    if dupes:
        print("\nCleaning notes:")
        for d in dupes:
            raw = d["raw"]
            print(
                f"  - Dropped duplicate row #{d['index'] + 1} ('{d['title']}'): "
                f"topic '{raw['topic']}' -> '{d['topic']}', "
                f"date '{raw['date']}' -> '{d['date'].isoformat()}' matched an earlier row."
            )

    if result["errors"] or result["conflicts"]:
        print(f"Errors: {result['errors']} | Conflicts: {result['conflicts']}")

    grouped_weeks = defaultdict(list)
    for (topic, year, week), count in count_by_topic_and_week(cleaned).items():
        grouped_weeks[(year, week)].append((topic, count))

    print("\nArticles published per topic per calendar week (ISO Mon-Sun):")
    for (year, week), topic_counts in grouped_weeks.items():
        start = date.fromisocalendar(year, week, 1)
        end = date.fromisocalendar(year, week, 7)
        print(f"\n  Week Starting: {start.isoformat()} ({year}-W{week:02d}, {start:%b %d} - {end:%b %d})")
        for topic, count in topic_counts:
            print(f"    {topic:<10}: {count}")


def run_part_b1():
    print("\n=== Part B1: Entity Extraction Evaluation ===")
    scores = evaluate_entities(REFERENCE_ENTITIES, PREDICTED_ENTITIES)
    micro = scores["micro"]
    macro = scores["macro"]
    name_only = scores["name_only"]

    print(f"  Correct answers (TP): {micro['tp']} / {micro['tp'] + micro['fn']}")
    print("  Category          TP  FP  FN   Precision  Recall     F1")
    print("  -----------------------------------------------------------")
    for category, m in scores["per_type"].items():
        print(
            f"  {category:<17} {m['tp']:>2}  {m['fp']:>2}  {m['fn']:>2}   "
            f"{m['precision']:>9.2f}  {m['recall']:>6.2f}  {m['f1']:>5.2f}"
        )
    print("  -----------------------------------------------------------")
    print(
        f"  {'Strict (Micro)':<17} {micro['tp']:>2}  {micro['fp']:>2}  {micro['fn']:>2}   "
        f"{micro['precision']:>9.2f}  {micro['recall']:>6.2f}  {micro['f1']:>5.2f}"
    )
    print(
        f"  {'Macro Average':<17}  -   -   -   "
        f"{macro['precision']:>9.2f}  {macro['recall']:>6.2f}  {macro['f1']:>5.2f}"
    )
    print(
        f"  {'Name-Only (Span)':<17} {name_only['tp']:>2}  {name_only['fp']:>2}  {name_only['fn']:>2}   "
        f"{name_only['precision']:>9.2f}  {name_only['recall']:>6.2f}  {name_only['f1']:>5.2f}"
    )
    print(f"  False positives: {scores['false_positives']}")
    print(f"  False negatives: {scores['false_negatives']}")

    print("\nExplanation:")
    print(
        f"  - Strict Precision = {micro['tp']}/{micro['tp'] + micro['fp']} ({micro['precision']:.2f}) and "
        f"Recall = {micro['tp']}/{micro['tp'] + micro['fn']} ({micro['recall']:.2f}): "
        "2 of 3 entities matched on both name and category."
    )
    print(
        f"  - Name-Only F1 is {name_only['f1']:.2f} ({name_only['tp']}/3): the extractor actually caught all "
        "3 entity spans, so the drop comes entirely from one label mismatch."
    )
    print(
        f"  - Macro F1 ({macro['f1']:.2f}) drops below Micro F1 ({micro['f1']:.2f}) because "
        "Locations scored 0.00 across 3 equally weighted categories."
    )

    print("\nThe error:")
    print(
        "  - 'Denver' was extracted under Organizations instead of Locations. In the phrase "
        "'partnership with the city of Denver', the city acts like a municipal partner, so the swap "
        "is understandable, yet strict scoring penalizes it twice (1 FP in Organizations, 1 FN in Locations)."
    )

    print("\nWhich error matters more:")
    print(
        "  - Worst to least severe in general: (1) hallucinated entities not in the text, "
        "(2) missed entities, (3) right entity with the wrong type."
    )
    print(
        "  - For automated Knowledge Graph writes, wrong entity types (false positives) matter most: "
        "'Northwind Logistics --locatedIn--> Denver' violates the graph schema if Denver is typed as "
        "an Organization, and city-level queries break silently."
    )
    print(
        "  - Rule of thumb: prioritize Precision for automated database writes and decisions; "
        "prioritize Recall when results go to human review or search indexing."
    )


def run_part_b2():
    print("\n=== Part B2: Knowledge Graph & Co-Mention Query ===")
    graph = build_sample_graph()

    print(f"Graph ({len(graph.nodes)} nodes, {len(graph.edges)} edges):")
    for line in graph.format_edges():
        print(f"  {line}")

    people = ", ".join(graph.people())
    try:
        entered = input(f"\nEnter a person's name ({people}) [Maria Gomez]: ").strip()
    except EOFError:
        entered = ""

    person = entered or "Maria Gomez"
    orgs = graph.orgs_co_mentioned_with(person)
    denver_companies = graph.companies_in("Denver")
    print(f"Organizations mentioned with {person}: {orgs}")
    print(f"Companies located in Denver: {denver_companies}")

    print("\nExplanation:")
    print(
        "  - Traversal: start at the matching Person node, follow incoming 'mentions' edges to every "
        "Article mentioning them, then collect distinct Organization nodes from those articles."
    )
    print(
        "  - Schema safety: edges are validated against allowed (source, target) labels so a mislabeled "
        "'Denver (Organization)' from Part B1 is rejected before corrupting 'locatedIn' queries."
    )


def main():
    run_part_a()
    run_part_b1()
    run_part_b2()


if __name__ == "__main__":
    main()
