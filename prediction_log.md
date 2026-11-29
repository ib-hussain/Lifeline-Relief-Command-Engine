# LIFELINE - Prediction Log (Phase II, Group 18)

**Before interpreting benchmark results:** Predictions below are analytical expectations from complexity bounds and the seeded data specification, not observations. The measurements are collected independently by `python -m src.experiments`. The report must compare predictions with the resulting `results.csv` (including any contradictions).

| Module | Prediction before measurement | Reason / failure case | Measurement column(s) |
|---|---|---|---|
| A | Exact knapsack DP grows approximately with `n * capacity`, while ratio-greedy can fail badly on 18-47 | Integer weights (1-20), optimal 0/1 reconstruction; trap 47 deliberately defeats ratio-greedy | `seconds`, `peak_rss_bytes`, `objective`, `baseline` |
| B | Heap Dijkstra scales with roads and vertices rather than all possible paths; shortest-hop is not necessarily cheapest | Sparse active network; destination penalties; 18-48 is hostile to hop count | Time, reachability, cost vs fewest-hops cost in sample JSON |
| C | Both interval algorithms scale as `n log n`; weighted and count objectives differ | Study 3 overlaps; touching is compatible | Time, `max_value`, `max_count` |
| D | Heap service is `O(m log m)` and mean waiting increases in overloaded M/L cases | Arrival rate > 1 while one alarm is served per tick | Time, mean wait and queue peak |
| E | KMP visits the log linearly per pattern; naive comparison worsens for repeated prefixes, especially trap 49 | 38-symbol alphabet, near misses | Time, matching counts, Huffman vs fixed-width bits |
| F | Kruskal `O(E log E)` should work efficiently on sparse networks | Only reachable active HQ component is connected | Time, cable total |
| G | Exact matrix-chain DP is cubic in stages; drum-cut DP quadratic in length | L tiers have up to 300 stages and 2,000 drum lengths | Time, left-fold/uncut baselines |
| H | Exact tour and sensor-cover are practical on S, not on large instances; heuristics yield valid upper bounds only | NP-hard TSP/cover; 3-SAT has bounded runtime | Time, exact claim equality S, heuristic-status indicators |
| I | Closest pair grows `n log n`; Karatsuba should improve asymptotic multiplication over schoolbook for long serial numbers | Coordinates 0-999; tier X may have 3,000 crates | Time, closest squared distance, product checksum |

## Calibration and reproducibility

- Use seed 18 `cases.xlsx` unchanged. Run `python validator/validate.py cases.xlsx` before experiments.
- Compare S-tier A, C, G, H to all six `claims` fields with `python -m unittest discover -s tests_phase2 -v`.
- Benchmark with `python -m src.experiments --cases 18-00 18-20 18-40 18-47 18-49 --out results/phase2` (cross-tier sample); full scope: `--all`.
- Memory is sampled **process resident memory (RSS)** (10 ms intervals). It includes previously loaded workbook memory and can miss short-lived allocation spikes. Timed execution excludes workbook parsing. Report machine, Python, repeats, and cases, and avoid hardware-independent claims from wall-clock times.
- H on M/L/X: 2-opt and greedy cover have **no optimality certificate**; an unsuccessful search is `unknown`, never "impossible" without proof.
- Predictions are not measurements. Observed comparisons and discrepancies are discussed in `docs/Final_Report_Phase_II.pdf`, using the 50-case, three-repeat evidence in `results/phase2_final/results.csv`.
