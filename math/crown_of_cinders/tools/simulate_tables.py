"""Play the published lookup tables the way the RGS does: draw rounds at random in proportion to
their weights, and measure RTP, hit rate and max-win frequency from the draws.

Usage (from the math-sdk root):  python games/crown_of_cinders/tools/simulate_tables.py [rounds=1e9] [buy rounds=2e8]
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from game_config import GameConfig  # noqa: E402


def main():
    rounds = int(float(sys.argv[1])) if len(sys.argv) > 1 else int(1e9)
    buy_rounds = int(float(sys.argv[2])) if len(sys.argv) > 2 else int(2e8)
    cfg = GameConfig()
    rng = np.random.default_rng(20261211)
    for bm in cfg.bet_modes:
        mode, cost = bm.get_name(), bm.get_cost()
        data = np.loadtxt(os.path.join(cfg.publish_path, f"lookUpTable_{mode}_0.csv"), delimiter=",", dtype=np.int64)
        weights, payout = data[:, 1], data[:, 2]
        cum = np.cumsum(weights)
        n = buy_rounds if bm.get_buybonus() else rounds
        total, hits, maxes, sq, done = 0, 0, 0, 0.0, 0
        while done < n:
            k = min(10_000_000, n - done)
            idx = np.searchsorted(cum, rng.integers(0, cum[-1], size=k), side="right")
            p = payout[idx]
            total += int(p.sum())
            sq += float((p.astype(np.float64) ** 2).sum())
            hits += int((p > 0).sum())
            maxes += int((p >= cfg.wincap * 100).sum())
            done += k
        mean = total / n / 100
        se = ((sq / n / 1e4 - mean**2) / n) ** 0.5
        print(
            f"{mode:8s} rounds {n:>13,}  RTP {mean / cost:.4%} (+-{se / cost:.4%})  "
            f"hit rate 1 in {n / hits:.3f}  max wins {maxes} (1 in {n / max(maxes, 1):,.0f})",
            flush=True,
        )


if __name__ == "__main__":
    main()
