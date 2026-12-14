# Perf issue

1. Measure first: the number, the data size, the command. A guess is not a baseline.
2. Profile to find where the time goes (`cProfile`, Spark UI, `EXPLAIN (ANALYZE, BUFFERS)`).
3. Change one thing at a time and remeasure.
4. Confirm the output is unchanged (same rows, same metric).
5. Report before and after, per `principles/explain-the-number.md`.

Check: the speedup was measured on the same work, and the result is identical.
