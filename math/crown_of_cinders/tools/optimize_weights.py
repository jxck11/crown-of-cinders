"""Lookup-table weights for Crown of Cinders.

Stake Engine draws a round by picking a book with probability proportional to its weight in
lookUpTable_<mode>_0.csv. This script sets those weights so every bet mode hits its targets
(RTP, hit rate, free-spin frequency, max-win odds) exactly.

Method. Books are split into classes: max win, zero win, feature (free spins) and base-game win.
Each class gets a target probability, and the feature and base classes get a target average win.
Inside a class the simulated (natural) distribution is kept and only tilted smoothly:

    weight(book)  ~  win ** theta  *  exp(b * [win >= tail])

theta is solved so the class average hits its target; b (optional, one mode) trims the share of
rounds at or above a tail threshold. With theta = b = 0 the books keep their natural, simulated
frequencies, so theta and b measure how far the published table is from the raw reels.

The SDK's bundled optimizer was not used: it replaces the simulated win curve with random mixtures
of bell curves, which throws away the natural tail between a normal bonus and the max win.
"""

import csv
import json
import math
import os

import numpy as np

WEIGHT_TOTAL = 10**15

# Targets. p_* are probabilities per round, rtp_* are shares of the mode's cost.
TARGETS = {
    "base": dict(rtp=0.96695, max_odds=8_000_000, feature_odds=220, feature_rtp=0.37, base_odds=5.2),
    "ember": dict(rtp=0.96695, max_odds=3_000_000, feature_odds=48, base_rtp=0.295, base_odds=5.1),
# tail_limit=(win, prob): cap the share of rounds paying `win` or more (Stake's Studio risk checks
# allow at most 1% of rounds at 10,000x or more).
    "bonus": dict(rtp=0.96695, max_odds=500_000),
    "inferno": dict(rtp=0.96695, max_odds=40_000),
    "phoenix": dict(rtp=0.96695, max_odds=10_000, tail_limit=(10_000, 0.0095)),
}


def _tilt(x, theta, b, cost):
    logw = theta * np.log(x)
    if b:
        logw = logw + b * (x >= cost)
    logw -= logw.max()
    w = np.exp(logw)
    return w / w.sum()


def _solve_theta(x, target_mean, b, cost):
    """Find theta so the tilted mean of x equals target_mean (the mean is increasing in theta)."""
    lo, hi = -3.0, 3.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if float(_tilt(x, mid, b, cost) @ x) < target_mean:
            lo = mid
        else:
            hi = mid
    theta = 0.5 * (lo + hi)
    return theta, _tilt(x, theta, b, cost)


def optimize_mode(config, mode: str) -> dict:
    t = TARGETS[mode]
    betmode = next(bm for bm in config.bet_modes if bm.get_name() == mode)
    cost, wincap = betmode.get_cost(), betmode.get_wincap()
    lut_dir = os.path.join(config.library_path, "lookup_tables")

    with open(os.path.join(lut_dir, f"lookUpTable_{mode}.csv"), encoding="UTF-8") as f:
        rows = [line.strip().split(",") for line in f if line.strip()]
    ids = [r[0] for r in rows]
    payout_int = np.array([int(float(r[2])) for r in rows], dtype=np.int64)
    with open(os.path.join(lut_dir, f"lookUpTableSegmented_{mode}.csv"), encoding="UTF-8") as f:
        criteria = [line.split(",")[1] for line in f if line.strip()]
    assert len(criteria) == len(ids)
    x = payout_int / 100.0  # win in bets
    triggered = np.array([c in ("freegame", "wincap") for c in criteria])

    is_max = x >= wincap
    is_zero = x == 0
    is_feat = triggered & ~is_max & ~is_zero
    is_base = ~triggered & ~is_max & ~is_zero
    assert is_max.sum() > 0, "no max-win books"

    p = np.zeros(len(x))
    info = {"mode": mode, "cost": cost, "books": len(x), "max_books": int(is_max.sum())}
    p_max = 1.0 / t["max_odds"]
    p[is_max] = p_max / is_max.sum()
    rtp_max = p_max * wincap / cost

    if betmode.get_buybonus():
        assert not is_zero.any() and not is_base.any()
        xf = x[is_feat]
        target_mean = (t["rtp"] - rtp_max) * cost / (1 - p_max)
        b, tail = 0.0, cost
        if t.get("tail_limit"):
            tail, limit = t["tail_limit"]
            _, w = _solve_theta(xf, target_mean, 0.0, tail)
            if p_max + (1 - p_max) * float(w[xf >= tail].sum()) > limit:
                lo, hi = -3.0, 0.0
                for _ in range(50):
                    b = 0.5 * (lo + hi)
                    _, w = _solve_theta(xf, target_mean, b, tail)
                    if p_max + (1 - p_max) * float(w[xf >= tail].sum()) < limit:
                        lo = b
                    else:
                        hi = b
        theta, w = _solve_theta(xf, target_mean, b, tail)
        p[is_feat] = (1 - p_max) * w
        info.update(theta_feature=theta, b_feature=b, natural_feature_mean=float(xf.mean()))
    else:
        p_feat, p_base = 1.0 / t["feature_odds"], 1.0 / t["base_odds"]
        if "feature_rtp" in t:
            rtp_feat = t["feature_rtp"]
            rtp_base = t["rtp"] - rtp_max - rtp_feat
        else:
            rtp_base = t["base_rtp"]
            rtp_feat = t["rtp"] - rtp_max - rtp_base
        xf, xb = x[is_feat], x[is_base]
        theta_f, wf = _solve_theta(xf, rtp_feat * cost / p_feat, 0.0, cost)
        theta_b, wb = _solve_theta(xb, rtp_base * cost / p_base, 0.0, cost)
        p[is_feat] = p_feat * wf
        p[is_base] = p_base * wb
        p[is_zero] = (1 - p_max - p_feat - p_base) / is_zero.sum()
        info.update(
            theta_feature=theta_f,
            theta_base=theta_b,
            natural_feature_mean=float(xf.mean()),
            natural_base_mean=float(xb.mean()),
        )

    weights = np.maximum(1, np.rint(p * WEIGHT_TOTAL)).astype(np.int64)
    out = os.path.join(config.publish_path, f"lookUpTable_{mode}_0.csv")
    with open(out, "w", encoding="UTF-8", newline="") as f:
        w = csv.writer(f)
        for i in range(len(ids)):
            w.writerow([ids[i], int(weights[i]), int(payout_int[i])])

    info.update(table_stats(x, weights, cost, wincap, triggered))
    return info


def table_stats(x, weights, cost, wincap, triggered=None) -> dict:
    """Exact statistics of a weighted lookup table."""
    pr = weights / weights.sum()
    mean = float(pr @ x)
    var = float(pr @ (x - mean) ** 2)
    order = np.argsort(-x, kind="stable")
    cum = np.cumsum(pr[order])
    contrib = np.cumsum(pr[order] * x[order])

    def top_share(q):
        k = int(np.searchsorted(cum, q, side="left"))
        k = min(k, len(cum) - 1)
        # share of RTP in the top q of results (interpolating inside the boundary book)
        prev_c = contrib[k - 1] if k > 0 else 0.0
        prev_p = cum[k - 1] if k > 0 else 0.0
        return float((prev_c + (q - prev_p) * x[order][k]) / mean)

    def quantile(q):
        asc = np.argsort(x, kind="stable")
        c = np.cumsum(pr[asc])
        return float(x[asc][min(int(np.searchsorted(c, q)), len(c) - 1)])

    def odds(mask):
        s = float(pr[mask].sum())
        return (1 / s) if s > 0 else float("inf")

    stats = {
        "rtp": mean / cost,
        "std_in_costs": math.sqrt(var) / cost,
        "hit_rate_1_in": odds(x > 0),
        "prob_zero": float(pr[x == 0].sum()),
        "prob_return_cost_or_more": float(pr[x >= cost].sum()),
        "prob_profit": float(pr[x > cost].sum()),
        "max_win_1_in": odds(x >= wincap),
        "max_win_rtp_share": float(pr[x >= wincap].sum() * wincap / mean),
        "rtp_share_top_0.1pct": top_share(0.001),
        "rtp_share_top_1pct": top_share(0.01),
        "median": quantile(0.5),
        "p90": quantile(0.9),
        "p99": quantile(0.99),
        "odds_1000x_plus": odds(x >= 1000),
        "odds_5000x_plus": odds(x >= 5000),
        "odds_10000x_plus": odds(x >= 10000),
        "odds_25000x_plus": odds(x >= 25000),
        "effective_books": float(1.0 / (pr**2).sum()),
    }
    if triggered is not None and not triggered.all():
        feat = triggered & (x > 0)
        stats["feature_1_in"] = odds(feat)
        stats["feature_avg_win"] = float(pr[feat] @ x[feat] / pr[feat].sum())
        stats["feature_rtp"] = float(pr[feat] @ x[feat]) / cost
        stats["base_game_rtp"] = float(pr[~triggered] @ x[~triggered]) / cost
    return stats


def optimize_all(config, modes: list) -> dict:
    report = {}
    for mode in modes:
        report[mode] = optimize_mode(config, mode)
        r = report[mode]
        print(f"\n[{mode}] cost {r['cost']}x, {r['books']} books")
        for k, v in r.items():
            if k not in ("mode", "cost", "books"):
                print(f"    {k:28s} {v:,.6g}" if isinstance(v, float) else f"    {k:28s} {v}")
    out = os.path.join(config.library_path, "optimization_files", "weights_report.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    existing = {}
    if os.path.exists(out):
        with open(out, encoding="UTF-8") as f:
            existing = json.load(f)
    existing.update(report)
    with open(out, "w", encoding="UTF-8") as f:
        json.dump(existing, f, indent=2)
    return report
