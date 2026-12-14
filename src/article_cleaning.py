from datetime import date, datetime

DATE_FORMATS = (
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%Y/%m/%d",
    "%d/%m/%Y",
    "%m-%d-%Y",
    "%d-%m-%Y",
    "%b %d, %Y",
    "%B %d, %Y",
)


def parse_date(raw_date):
    if isinstance(raw_date, date) and not isinstance(raw_date, datetime):
        return raw_date
    if not isinstance(raw_date, str):
        raise ValueError(f"Unsupported date format: {raw_date!r}")

    text = raw_date.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass

    iso_text = f"{text[:-1]}+00:00" if text.endswith("Z") else text
    try:
        return datetime.fromisoformat(iso_text).date()
    except ValueError as err:
        raise ValueError(f"Unsupported date format: {raw_date!r}") from err


def clean_articles(articles):
    cleaned = []
    duplicates = []
    errors = []
    conflicts = []
    seen = {}

    for i, row in enumerate(articles):
        try:
            title = " ".join(row["title"].split())
            topic = " ".join(row["topic"].split()).lower()
            pub_date = parse_date(row["date"])
            if not title or not topic:
                raise ValueError("title and topic cannot be empty")
        except (KeyError, AttributeError, TypeError, ValueError) as err:
            errors.append({"index": i, "record": row, "reason": str(err)})
            continue

        item = {"title": title, "topic": topic, "date": pub_date}
        key = title.casefold()

        if key not in seen:
            seen[key] = item
            cleaned.append(item)
            continue

        prev = seen[key]
        diffs = [f for f in ("topic", "date") if prev[f] != item[f]]
        if diffs:
            conflicts.append({
                "index": i,
                "title": title,
                "existing": prev,
                "incoming": item,
                "fields": diffs,
            })
        else:
            duplicates.append({
                "index": i,
                "title": title,
                "topic": item["topic"],
                "date": item["date"],
                "raw": row,
            })

    return {
        "cleaned": cleaned,
        "duplicates": duplicates,
        "errors": errors,
        "conflicts": conflicts,
    }
