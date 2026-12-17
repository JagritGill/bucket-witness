# Related work

Reviewed before coding on December 17, 2026, including a public search for
histogram threshold bounds with an exact sum and for the project name.

- [Prometheus histogram guidance](https://prometheus.io/docs/practices/histograms/)
  and [HistogramFraction implementation](https://github.com/prometheus/prometheus/blob/main/promql/quantile.go):
  the closest use case is fraction below an in-bucket threshold. Prometheus
  estimates fractions by interpolation when a boundary does not align.
  This tool reports attainable extremal counts using a supplied exact sum
  instead of choosing one distribution or implementing PromQL.
- [OpenTelemetry's metrics data model](https://opentelemetry.io/docs/specs/otel/metrics/data-model/)
  describes explicit bucket histograms and aggregate sums. This tool takes
  similar summary inputs but requires an intentionally narrower finite,
  closed, integer model; it is not an OTLP reader or collector.
- [HdrHistogram](https://github.com/HdrHistogram/HdrHistogram) exposes
  equivalent value ranges as part of configurable recording precision.
  This tool instead works from preexisting declared bins and one global sum
  to prove bounds on a chosen count; it doesn't record or estimate percentiles.

No third-party implementation copied. This comparison is not a claim
that nobody has published the same mathematical observation.
