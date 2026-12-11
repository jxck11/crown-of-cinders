"""Reel strip generator for Crown of Cinders.

Strips are built from stacks of identical symbols so that a 5-row window usually shows only two or
three distinct symbols per reel. That is what gives the game its roughly 1-in-5 hit rate with chunky
multi-way wins. Output is deterministic for a given spec + seed.

Usage: python tools/gen_reels.py            (writes reels/*.csv)
"""

import csv
import os
import random
import sys

PAY = ["H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4", "L5"]
NUM_REELS = 6
ROWS = 5

# Per reel-set spec:
#   length   strip length (all reels equal, required by the SDK csv format)
#   weights  relative share of cells for each pay symbol
#   stacks   {stack_length: weight}
#   wilds    wild count per reel (reel 1 always 0)
#   scatters scatter count per reel
#   phoenix  phoenix count per reel (reels 2-5 only)
#   reel_mods optional per-reel multipliers on the symbol weights. Thinning a different group of
#            symbols on each of reels 1-3 lowers the hit rate without needing tall stacks.
_F = 0.22
THIN = [
    {"H1": _F, "L1": _F, "L4": _F},
    {"H2": _F, "H4": _F, "L2": _F},
    {"H3": _F, "L3": _F, "L5": _F},
    {}, {}, {},
]

SPECS = {
    "BR0": dict(
        seed=101, length=180,
        weights=dict(H1=5, H2=6, H3=7, H4=8, L1=11, L2=12, L3=13, L4=14, L5=15),
        stacks={1: 3, 2: 4, 3: 3, 4: 1},
        wilds=[0, 1, 1, 1, 1, 1], scatters=[3, 2, 2, 2, 2, 2], phoenix=[0] * 6,
        reel_mods=THIN,
    ),
    "FR0": dict(
        seed=202, length=180,
        weights=dict(H1=6, H2=7, H3=8, H4=9, L1=11, L2=12, L3=13, L4=14, L5=14),
        stacks={1: 3, 2: 4, 3: 3, 4: 1},
        wilds=[0, 3, 3, 3, 3, 3], scatters=[1, 1, 1, 1, 1, 1], phoenix=[0, 1, 0, 1, 0, 0],
    ),
    "FR1": dict(
        seed=404, length=180,
        weights=dict(H1=6, H2=7, H3=8, H4=9, L1=11, L2=12, L3=13, L4=14, L5=14),
        stacks={1: 3, 2: 4, 3: 3, 4: 1},
        wilds=[0, 1, 1, 1, 1, 1], scatters=[1, 1, 1, 1, 1, 1], phoenix=[0, 0, 1, 0, 0, 0],
    ),
    "FR2": dict(
        seed=505, length=180,
        weights=dict(H1=6, H2=7, H3=8, H4=9, L1=11, L2=12, L3=13, L4=14, L5=14),
        stacks={1: 3, 2: 4, 3: 3, 4: 1},
        wilds=[0, 1, 0, 1, 0, 1], scatters=[1, 1, 1, 1, 1, 1], phoenix=[0, 0, 0, 0, 0, 0],
    ),
    # Max-win reels: only used by the forced "wincap" simulations, never in normal play books.
    "WCAP": dict(
        seed=303, length=180,
        weights=dict(H1=10, H2=10, H3=10, H4=10, L1=10, L2=10, L3=10, L4=10, L5=10),
        stacks={2: 2, 3: 4, 4: 4, 5: 3},
        wilds=[0, 4, 4, 4, 4, 4], scatters=[1, 1, 1, 1, 1, 1], phoenix=[0, 5, 5, 5, 5, 0],
    ),
}


def build_reel(rng, spec, reel):
    length = spec["length"]
    specials = (
        ["W"] * spec["wilds"][reel] + ["S"] * spec["scatters"][reel] + ["P"] * spec["phoenix"][reel]
    )
    n_pay = length - len(specials)
    mods = spec.get("reel_mods", [{}] * NUM_REELS)[reel]
    weights = {s: w * mods.get(s, 1.0) for s, w in spec["weights"].items()}
    tot_w = sum(weights.values())
    remaining = {s: max(1, round(n_pay * w / tot_w)) for s, w in weights.items()}
    # fix rounding drift on the most common symbol
    drift = n_pay - sum(remaining.values())
    remaining[max(remaining, key=remaining.get)] += drift

    lens, lw = list(spec["stacks"].keys()), list(spec["stacks"].values())
    stacks = []
    for sym in PAY:
        left = remaining[sym]
        while left > 0:
            n = min(left, rng.choices(lens, lw)[0])
            stacks.append((sym, n))
            left -= n

    # order stacks so that no two neighbouring stacks share a symbol (cyclically)
    for _ in range(500):
        pool = {}
        for sym, n in stacks:
            pool.setdefault(sym, []).append(n)
        ordered, last = [], None
        while pool:
            options = [s for s in pool if s != last]
            if not options:
                break
            sym = rng.choices(options, [len(pool[s]) ** 2 for s in options])[0]
            ordered.append((sym, pool[sym].pop(rng.randrange(len(pool[sym])))))
            if not pool[sym]:
                del pool[sym]
            last = sym
        if not pool and ordered[0][0] != ordered[-1][0]:
            stacks = ordered
            break
    else:
        raise RuntimeError("could not arrange stacks")

    # drop specials into evenly spread stack boundaries so none share a 5-row window
    n_gaps = len(stacks)
    step = n_gaps / max(1, len(specials))
    offset = rng.random() * step
    rng.shuffle(specials)
    gap_special = {int(offset + i * step) % n_gaps: s for i, s in enumerate(specials)}
    strip = []
    for i, (sym, n) in enumerate(stacks):
        if i in gap_special:
            strip.append(gap_special[i])
        strip.extend([sym] * n)
    assert len(strip) == length, (len(strip), length)
    # verify special spacing: at most one special symbol of a kind in any 5-row window
    for kind in "SP":
        idx = [i for i, s in enumerate(strip) if s == kind]
        for a in idx:
            for b in idx:
                if a != b:
                    d = min((a - b) % length, (b - a) % length)
                    assert d >= ROWS + 1, f"{kind} too close on reel {reel}"
    return strip


def main(only=None):
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reels")
    only = sys.argv[1:] if only is None else only
    for name, spec in SPECS.items():
        if only and name not in only:
            continue
        rng = random.Random(spec["seed"])
        reels = [build_reel(rng, spec, r) for r in range(NUM_REELS)]
        with open(os.path.join(out_dir, f"{name}.csv"), "w", newline="") as f:
            w = csv.writer(f)
            for row in range(spec["length"]):
                w.writerow([reels[r][row] for r in range(NUM_REELS)])
        if only is not None and not only: continue
        print(name, "written")


if __name__ == "__main__":
    main()
