"""Exact integer threshold counts for closed, disjoint histogram buckets."""
import argparse
import json
from pathlib import Path


def is_natural(value):
    return type(value) is int and value >= 0


def audit(data):
    if type(data) is not dict or set(data) != {"buckets", "sum", "threshold"}:
        raise ValueError("expected exactly buckets, sum, and threshold")
    rows, total, t = (data[k] for k in ("buckets", "sum", "threshold"))
    if type(rows) is not list or not rows or not is_natural(total) or not is_natural(t):
        raise ValueError("expected nonempty buckets and nonnegative integer sum and threshold")
    groups = []
    last_hi = -1
    for row in rows:
        if type(row) is not list or len(row) != 3 or not all(map(is_natural, row)):
            raise ValueError("each bucket must be [low, high, count] of nonnegative integers")
        lo, hi, n = row
        if not last_hi < lo <= hi:
            raise ValueError("buckets must be closed, ordered and disjoint")
        groups.append((lo, hi, n))
        last_hi = hi

    minimum = sum(lo * n for lo, _, n in groups)
    maximum = sum(hi * n for _, hi, n in groups)
    if not minimum <= total <= maximum:
        raise ValueError("sum cannot be realized by these counts and intervals")

    fixed = sum(n for _, hi, n in groups if hi <= t)
    split = next((i for i, (lo, hi, n) in enumerate(groups) if n and lo <= t < hi), None)
    low = high = 0
    if split is not None:
        lo, hi, n = groups[split]
        delta = t + 1 - lo
        # The smallest sum makes every observation above t as small as possible.
        low = max(0, (minimum + n * delta - total + delta - 1) // delta)
        high = min(n, (maximum - total) // (hi - t))

    def witness(k):
        intervals = groups
        if split is not None:
            lo, hi, n = groups[split]
            intervals = groups[:split] + [(lo, t, k), (t + 1, hi, n - k)] + groups[split + 1:]
        slack = total - sum(lo * n for lo, _, n in intervals)
        histogram = []
        for lo, hi, n in intervals:
            if not n:
                continue
            amount = min(slack, (hi - lo) * n)
            step, extra = divmod(amount, n)
            histogram.append([lo + step, n - extra])
            if extra:
                histogram.append([lo + step + 1, extra])
            slack -= amount
        assert slack == 0
        return histogram

    return {"threshold": t, "samples": sum(n for _, _, n in groups),
            "count_min": fixed + low, "count_max": fixed + high,
            "min_witness": witness(low), "max_witness": witness(high)}


def unique_object(pairs):
    """Reject ambiguous input before JSON's default last-key-wins behavior."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_path", type=Path)
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.json_path.read_text(encoding="utf-8"),
                                  object_pairs_hook=unique_object))
    except (OSError, ValueError) as error:
        parser.exit(2, f"bucket-witness: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
