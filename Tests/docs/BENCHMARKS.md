<!-- Snapshot generated 2026-12-17 by `python Tests/run.py coverage --slow` / `python Tests/run.py bench`. Regenerate; do not edit by hand. Live copies: Tests/reports/. -->

# B# benchmarks

Python 3.14.10 on Linux-7.2.7-200.fc44.x86_64-x86_64-with-glibc2.43, median of 3 run(s).

| workload | median ms | throughput | peak memory | vs baseline |
|---|---:|---|---:|---:|
| lexer.10k_lines | 1495.5 | 6,687 lines/s | 73.5 MB |  |
| parser.10k_lines | 2254.7 | 4,435 lines/s | 84.9 MB |  |
| interp.fib_20 | 1731.8 |  | 0.1 MB |  |
| interp.loop_100k | 6571.7 | 15,217 iterations/s | 0.0 MB |  |
| interp.sieve_5000 | 1529.9 |  | 2.6 MB |  |
| interp.calls_20k | 2625.0 | 7,619 calls/s | 0.0 MB |  |
| interp.string_build_5k | 306.0 |  | 0.0 MB |  |
| interp.struct_churn_5k | 940.7 |  | 0.4 MB |  |
| interp.list_50k | 2923.6 | 17,102 elements/s | 7.7 MB |  |
| interp.flat_expr_50k | 1718.8 | 29,090 terms/s | 58.0 MB |  |
| interp.deep_recursion_499 | 62.6 |  | 1.5 MB |  |
| interp.nested_list_1000 | 1012.5 |  | 0.8 MB |  |
| end_to_end.10k_lines | 3454.7 | 2,895 lines/s | 84.9 MB |  |
| cli.startup | 135.2 |  | n/a |  |

Not applicable:

- **semantic_analysis**: B# has no separate semantic pass: checks run inside the parser and interpreter (covered by parser.* and interp.*)
- **compilation**: no compiler backend exists in the repository
