# bucket-witness

Find the exact smallest and largest number of observations at or below a
threshold when all you retained are histogram buckets and an exact sum.
Get two concrete distributions that prove the endpoints are possible.

Suppose an old metric stores four whole-millisecond observations in
`[0, 10]`, with sum 26. A new objective asks how many were at most 5 ms.
It could be **zero** (`[6, 6, 7, 7]`) or **two** (`[5, 5, 8, 8]`).
Both fit the same aggregate. A target of 50% at or below 5 ms cannot be
settled from this rollup.

Requires Python 3.13 or newer. No dependencies or setup.

```sh
python3 -B bucket_witness.py examples/latency.json
python3 -B -m unittest discover -s tests -v
```

Each bucket is `[low, high, count]`, with both integer endpoints included.
Buckets must be sorted and nonoverlapping; gaps are allowed and contain no
observations. `sum` and `threshold` must be nonnegative integers in the
same units as the bounds. Each witness is a list of `[value, count]` pairs.
An impossible or invalid input exits 2. Duplicate JSON object keys are
invalid, even when their values agree, so conflicting aggregates cannot be
silently replaced during parsing. A valid audit exits 0, even when
the count is uncertain. Reported endpoints describe the supplied model,
not confidence intervals or observed raw values.

This does not parse live metrics or convert Prometheus/OTLP bucket conventions,
cumulative counts, overflow buckets, rounded sums, or fractional samples.
If those assumptions cannot be established, do not treat the result as exact.

[How it works](docs/architecture.md) · [Related work](docs/related-work.md)
