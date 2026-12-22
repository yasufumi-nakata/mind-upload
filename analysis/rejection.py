"""Allow "no match" when a later nucleus is absent from the earlier catalogue.

Fix the acceptance rule on scan 7/5. Keep the candidate scan fixed throughout.
All three scans come from one animal. Matching is per query, without a one-to-one constraint.
"""
import numpy as np

from common import files, publish
from recognition import collect, INPUTS
from film import standard


def search(first, second, signals=True):
    scores = second["weights"] @ first["weights"].T
    top = scores.argmax(axis=1)
    row = np.arange(len(top))
    a = scores[row, top].copy()
    reciprocal = scores.argmax(axis=0)[top] == row
    scores[row, top] = -np.inf
    b = scores.max(axis=1)
    assert np.all(a > b)
    ref = first["table"].index.get_indexer(second["table"].index)
    result = dict(present=ref >= 0, correct=ref == top, score=a, gap=a - b, reciprocal=reciprocal)
    if signals:
        response = standard(second["trace"][:, :3]) @ standard(first["trace"][:, :3]).T
        result["agree"] = response.argmax(axis=1) == top
    return result


def counts(data, accept):
    p, c = data["present"], data["correct"]
    tp = int((accept & c).sum())
    choices = int(accept.sum())
    available = int(p.sum())
    return dict(n=len(c), available=available, top1=int(c.sum()), accepted=choices, hits=tp,
                wrong=int((accept & p & ~c).sum()), absent_accepted=int((accept & ~p).sum()),
                unanswered_present=int((~accept & p).sum()), unanswered_absent=int((~accept & ~p).sum()),
                precision=tp / choices if choices else None, recall=tp / available if available else None,
                f1=2 * tp / (choices + available) if choices + available else None)


def evaluate(data, levels):
    result = {"always": counts(data, np.ones(len(data["present"]), dtype=bool))}
    for method, v in levels.items():
        result[method] = counts(data, data[method] >= v)
    result["reciprocal"] = counts(data, data["reciprocal"])
    result["both"] = counts(data, data["reciprocal"] & (data["gap"] >= levels["gap"]))
    if "agree" in data:
        result["same_pick"] = counts(data, data["agree"])
    return result


def main():
    a, b, c = collect(files(__doc__, INPUTS)).values()
    dev = search(a, b)
    final = search(a, c)
    levels, curves = {}, {}
    # Fixed, coarse grid. Prefer the stricter threshold for equal training F1.
    for variable in ("score", "gap"):
        grid = [(t / 100, counts(dev, dev[variable] >= t / 100)) for t in range(101)]
        v, _ = max(grid, key=lambda pair: (pair[1]["f1"], pair[0]))
        levels[variable] = v
        curves[variable] = [{"level": x, "development": q, "later": counts(final, final[variable] >= x)}
                            for x, q in grid if x == v or abs(x - v) <= .051 or round(100 * x) % 10 == 0]
    subset = ~c["table"].index.isin(b["table"].index)
    new = {k: v[subset] for k, v in final.items()}
    publish(dict(threshold=levels, development=evaluate(dev, levels), later=evaluate(final, levels),
                 absent_in_development=evaluate(new, levels), sensitivity=curves))


if __name__ == "__main__":
    main()
