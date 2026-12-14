from datetime import date
import unittest

from src.article_cleaning import clean_articles, parse_date
from src.entity_evaluation import evaluate_entities
from src.knowledge_graph import KnowledgeGraph, build_sample_graph
from src.weekly_aggregation import count_by_topic_and_week


class PipelineTests(unittest.TestCase):
    def test_parse_date_formats(self):
        self.assertEqual(parse_date("2026-08-01"), date(2026, 8, 1))
        self.assertEqual(parse_date("08/01/2026"), date(2026, 8, 1))
        self.assertEqual(parse_date("2026/08/01"), date(2026, 8, 1))
        self.assertEqual(parse_date("25/08/2026"), date(2026, 8, 25))
        self.assertEqual(parse_date("Aug 1, 2026"), date(2026, 8, 1))
        self.assertEqual(parse_date("2026-08-01T10:30:00Z"), date(2026, 8, 1))
        with self.assertRaises(ValueError):
            parse_date("not-a-date")

    def test_clean_articles_and_weekly_counts(self):
        raw = [
            {"title": "City Council Approves New Transit Line", "topic": "local", "date": "2026-08-01"},
            {"title": "  City Council   Approves New Transit Line ", "topic": "Local", "date": "08/01/2026"},
            {"title": "Tech Firm Announces Layoffs", "topic": "business", "date": "2026-08-03"},
            {"title": "Regional Team Wins Championship", "topic": "sports", "date": "2026-08-06"},
            {"title": "Tech Firm Opens New Office", "topic": "business", "date": "2026-08-09"},
        ]
        res = clean_articles(raw)
        self.assertEqual(len(res["cleaned"]), 4)
        self.assertEqual(len(res["duplicates"]), 1)
        self.assertEqual(res["errors"], [])
        self.assertEqual(res["conflicts"], [])

        weekly = count_by_topic_and_week(res["cleaned"])
        self.assertEqual(
            weekly,
            {
                ("local", 2026, 31): 1,
                ("business", 2026, 32): 2,
                ("sports", 2026, 32): 1,
            },
        )

    def test_conflicts_and_bad_rows(self):
        raw = [
            {"title": "Headline", "topic": "tech", "date": "2026-08-01"},
            {"title": "Headline", "topic": "finance", "date": "2026-08-01"},
            {"title": "", "topic": "tech", "date": "2026-08-01"},
            {"title": "Bad Date", "topic": "tech", "date": "invalid"},
        ]
        res = clean_articles(raw)
        self.assertEqual(len(res["cleaned"]), 1)
        self.assertEqual(len(res["conflicts"]), 1)
        self.assertEqual(len(res["errors"]), 2)

    def test_entity_evaluation(self):
        ref = {
            "People": ["Maria Gomez"],
            "Organizations": ["Northwind Logistics"],
            "Locations": ["Denver"],
        }
        pred = {
            "People": ["Maria Gomez"],
            "Organizations": ["Northwind Logistics", "Denver"],
            "Locations": [],
        }
        scores = evaluate_entities(ref, pred)
        self.assertAlmostEqual(scores["micro"]["precision"], 2 / 3)
        self.assertAlmostEqual(scores["micro"]["recall"], 2 / 3)
        self.assertAlmostEqual(scores["micro"]["f1"], 2 / 3)
        self.assertAlmostEqual(scores["macro"]["f1"], 5 / 9)
        self.assertAlmostEqual(scores["name_only"]["f1"], 1.0)
        self.assertEqual(scores["false_positives"], {"Organizations": ["Denver"]})
        self.assertEqual(scores["false_negatives"], {"Locations": ["Denver"]})

    def test_knowledge_graph_queries_and_schema(self):
        graph = build_sample_graph()
        self.assertEqual(
            graph.orgs_co_mentioned_with("maria gomez"),
            ["Apex Freight", "Northwind Logistics"],
        )
        self.assertEqual(graph.orgs_co_mentioned_with("Priya Nair"), ["Harborline Freight"])
        self.assertEqual(graph.orgs_co_mentioned_with("Nobody"), [])
        self.assertEqual(graph.companies_in("denver"), ["Northwind Logistics"])
        self.assertEqual(graph.companies_in("Seattle"), ["Harborline Freight"])

        small = KnowledgeGraph()
        small.add_node("a", "Article", title="A")
        small.add_node("org", "Organization", name="Northwind")
        small.add_node("bad_loc", "Organization", name="Denver")
        with self.assertRaises(ValueError):
            small.add_node("a", "Person", name="A")
        with self.assertRaises(ValueError):
            small.add_edge("a", "mentions", "missing")
        with self.assertRaises(ValueError):
            small.add_edge("org", "locatedIn", "bad_loc")
        with self.assertRaises(ValueError):
            small.add_edge("a", "unknownRel", "org")


if __name__ == "__main__":
    unittest.main()
