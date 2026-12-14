from collections import Counter


def _score(tp, fp, fn):
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def evaluate_entities(reference, predicted):
    categories = sorted(set(reference) | set(predicted))
    per_type = {}
    false_positives = {}
    false_negatives = {}

    total_tp = total_fp = total_fn = 0
    ref_names = Counter()
    pred_names = Counter()

    for category in categories:
        ref = Counter(reference.get(category, []))
        pred = Counter(predicted.get(category, []))
        ref_names.update(ref)
        pred_names.update(pred)

        tp = sum((ref & pred).values())
        extras = pred - ref
        missed = ref - pred
        fp = sum(extras.values())
        fn = sum(missed.values())

        per_type[category] = _score(tp, fp, fn)
        if extras:
            false_positives[category] = list(extras.elements())
        if missed:
            false_negatives[category] = list(missed.elements())

        total_tp += tp
        total_fp += fp
        total_fn += fn

    active = [m for m in per_type.values() if m["tp"] + m["fp"] + m["fn"] > 0]
    if active:
        macro = {
            k: sum(m[k] for m in active) / len(active)
            for k in ("precision", "recall", "f1")
        }
    else:
        macro = {"precision": 0.0, "recall": 0.0, "f1": 0.0}

    name_tp = sum((ref_names & pred_names).values())
    name_fp = sum((pred_names - ref_names).values())
    name_fn = sum((ref_names - pred_names).values())

    return {
        "per_type": per_type,
        "micro": _score(total_tp, total_fp, total_fn),
        "macro": macro,
        "name_only": _score(name_tp, name_fp, name_fn),
        "false_positives": false_positives,
        "false_negatives": false_negatives,
    }
