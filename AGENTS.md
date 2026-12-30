# Agent guide

Purpose: bound the count at or below an integer threshold without recovering
raw observations. Start with the README and architecture proof.

- `bucket_witness.py`: validation, bounds, compressed witnesses and JSON CLI.
- `examples/latency.json`: synthetic four-observation demo.
- `tests/test_bucket.py`: small exhaustive oracle, edge cases and CLI.
- `scripts/check_release.py`: staged-file inventory, known secret patterns,
  private paths, Python syntax and local Markdown links.
- `docs/`: architecture and pre-build comparisons.

No install needed. From the repo root, verified commands:
`python3 -B bucket_witness.py examples/latency.json`,
`python3 -B -m unittest discover -s tests -v`, and after staging,
`python3 -B scripts/check_release.py` plus `git diff --cached --check`.
The release gate checks syntax; no separate lint/typecheck is configured.

Keep exact integer arithmetic, closed intervals, the inclusive threshold,
and compressed witnesses that match every count and the sum. Reject duplicate
JSON object keys at the CLI boundary before auditing aggregates. Don't add
network access, live metrics, real logs or credentials. Don't assume a
bucket's contents are evenly distributed. Preserve JSON output and exit
behavior unless documenting a deliberate breaking change. Rerun the
oracle after math changes; update the release inventory deliberately when
adding files, and describe any test or assumptions still unverified.
