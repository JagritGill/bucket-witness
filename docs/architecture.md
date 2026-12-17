# Architecture and tradeoffs

The CLI reads one explicitly supplied JSON file and calls a pure audit
function. It has no network, timestamp or filesystem writes.

With disjoint intervals, at most one occupied bucket can straddle a
threshold t. If k rows in that bucket are at most t, their allowed values
are in [low,t]; the others are in [t+1,high]. For an interval containing n
integers drawn with repetition, every integer sum from n times its lower
bound to n times its upper bound can be constructed by distributing
integer slack. This remains true when those ranges are summed across
intervals. Both bounds decline linearly as k increases, so integer
ceiling and floor give the first and last feasible k. Fully below
buckets add a fixed count, including observations exactly at t.

To produce each witness, start at the minimum sum and distribute slack
over groups in input order. Divide each group's slack by its count to
produce at most two distinct values in that group. The result scales
linearly in the number of buckets (ignoring integer bit complexity), not
in sample count or interval width. Witnesses are possible populations, not
estimates of which distribution actually occurred.

Exactness depends on whole units, finite closed intervals and a sum that
refers to the same observations. Extra constraints such as a known
observed minimum/maximum are not modeled.
