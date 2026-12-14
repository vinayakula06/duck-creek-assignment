from collections import defaultdict
def count_by_topic_and_week(articles):
    counts = defaultdict(int)
    for article in articles:
        iso_year, iso_week, _ = article["date"].isocalendar()
        counts[(article["topic"], iso_year, iso_week)] += 1
    return dict(sorted(counts.items(), key=lambda item: (item[0][1], item[0][2], item[0][0])))
