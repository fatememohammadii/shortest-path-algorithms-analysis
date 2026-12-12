# Single-Source Shortest Path (SSSP) Algorithms — Theoretical & Experimental Analysis

A comparative study and from-scratch Python 3 implementation of three classical Single-Source Shortest Path (SSSP) algorithms on weighted directed graphs:

1. **Array-Based Dijkstra's Algorithm**
2. **Binary Min-Heap Dijkstra's Algorithm** (custom indexed `MinHeap`, without `heapq` or built-in priority queues)
3. **Bellman-Ford Algorithm** (with negative-weight edge support and negative cycle detection)

---

## Table of Contents

- [Overview](#overview)
- [Complexity Summary](#complexity-summary)
- [Key Features](#key-features)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
- [Experimental Highlights](#experimental-highlights)
- [Campus / District Road Network Application](#campus--district-road-network-application)
- [Author](#author)
- [References](#references)

---

## Overview

This project investigates how data structure selection and graph density affect the asymptotic and practical runtime performance of SSSP algorithms. All graphs are represented using **adjacency lists** and evaluated across both **sparse** ($E \approx 4V$) and **dense** ($E \approx V^2 / 4$) random directed graphs.

---

## Complexity Summary

| Algorithm | Time Complexity | Auxiliary Space | Negative Edges | Negative Cycle Detection |
| :--- | :---: | :---: | :---: | :---: |
| **Array-Based Dijkstra** | $\Theta(V^2 + E) = O(V^2)$ | $\Theta(V)$ | No ($w \ge 0$) | No |
| **Binary Heap Dijkstra** | $O((V + E) \log V)$ | $\Theta(V)$ | No ($w \ge 0$) | No |
| **Bellman-Ford** | $O(VE)$ | $\Theta(V)$ | Yes | Yes |

---

## Key Features

- **Custom Binary Min-Heap (`MinHeap`):** Implemented from scratch using a backing array and a position-tracking array (`pos[node]`) for $O(1)$ membership checks and $O(\log V)$ `decrease_key` / `extract_min` operations.
- **Automated Correctness Suite:** Validates that all three algorithms produce identical shortest-path distance vectors across **55 random directed graphs** (spanning both sparse and dense regimes).
- **Multi-Repeat Benchmarking:** Measures average runtime over **5 repetitions** per `(algorithm, graph_type, V)` configuration using `time.perf_counter()`, covering:
  - Sparse graphs ($E \approx 4V$): $V \in \{100, 500, 1000, 2000, 5000, 10000\}$ (Bellman-Ford capped at $V = 5000$)
  - Dense graphs ($E \approx V^2 / 4$): $V \in \{100, 500, 1000, 2000\}$ (Bellman-Ford capped at $V = 1000$)
- **Negative-Weight Edge & Cycle Demo:** Demonstrates why Dijkstra's greedy choice invariant fails on negative edges and how Bellman-Ford detects reachable negative cycles on the $|V|$-th pass.
- **Real-World Road Network Model:** Computes shortest travel times across a 22-node, 44-edge campus/district transportation network.

---

## Repository Structure

```text
.
├── sssp_analysis.py          # Core algorithms, custom MinHeap, tests, benchmarks & road network app
├── report/
│   └── sssp_analysis_report.pdf  # Complete theoretical & experimental analysis report
└── README.md
```

---

## Getting Started

### Prerequisites

- **Python 3.8+** (no external libraries required to run the core algorithms, tests, and benchmarks)
- Optional: `matplotlib` if you want to generate `runtime_sparse.png` and `runtime_dense.png` plots.

### Running the Code

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
python3 sssp_analysis.py
```

The script automatically runs:
1. Automated correctness verification across 55 random graphs.
2. Experimental runtime benchmarks (5 repeats per configuration).
3. Shortest-path queries on the 22-node, 44-edge campus/district road network.

---

## Experimental Highlights

- **Sparse Graphs ($E \approx 4V$):** Binary Heap Dijkstra scales as $O((V + E)\log V)$ and significantly outperforms both Array Dijkstra and Bellman-Ford as $V$ increases (e.g., at $V = 10{,}000$, Binary Heap Dijkstra finishes in $\approx 0.025\text{ s}$ vs. $\approx 1.55\text{ s}$ for Array Dijkstra).
- **Dense Graphs ($E \approx V^2 / 4$):** As $E$ approaches $\Theta(V^2)$, Binary Heap Dijkstra degrades to $O(V^2 \log V)$ and incurs frequent `sift_up` and index-update overhead. Array-based Dijkstra remains $\Theta(V^2)$ with strong CPU cache locality, outperforming the heap-based version at $V = 500, 1000, 2000$.
- **Asymptotic Validation:** Normalized ratios $T / V^2$, $T / ((V + E)\log_2 V)$, and $T / (VE)$ converge to stable constants as $V$ grows, confirming the theoretical bounds.

---

## Campus / District Road Network Application

On the 22-node, 44-directed-edge network, all three algorithms agree on the following origin–destination queries:

| Origin $\rightarrow$ Destination | Shortest Time | Route |
| :--- | :---: | :--- |
| `00_Ana_Kapi` $\rightarrow$ `14_Hastane_Kavsagı` | **16 min** | `00 -> 02 -> 06 -> 07 -> 12 -> 13 -> 14` |
| `03_Ogrenci_Yurtlari` $\rightarrow$ `19_Teknopark` | **14 min** | `03 -> 04 -> 05 -> 11 -> 19` |
| `07_Merkez_Kutuphane` $\rightarrow$ `21_Otogar_Baglantisi` | **11 min** | `07 -> 12 -> 18 -> 21` |

---

## Author

- **Fatemehzahra Mohammadi** (Student ID: `21360859121`)
- Course: *Algorithm Analysis* — December 2026

---

## References

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. *Introduction to Algorithms* (4th ed.). MIT Press.
2. Kleinberg, J., & Tardos, É. *Algorithm Design*. Pearson.
3. Dijkstra, E. W. (1959). *A note on two problems in connexion with graphs*. Numerische Mathematik, 1(1), 269–271.
4. Bellman, R. (1958). *On a routing problem*. Quarterly of Applied Mathematics, 16(1), 87–90.
