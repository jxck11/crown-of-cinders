"""Independent replay check of the published books.

Reads books straight from the compressed publish files and replays every event the way the front end
will: it tracks the board through reveals and tumbles and the ember grid through ignite / update /
Phoenix / cool events, then recomputes every win by brute-force enumeration of the ways (not the
closed-form formula the game code uses). It asserts that

  * every winInfo amount equals the recomputed amount,
  * ember updates and Phoenix doublings follow the rules (start x2, +1 per burn, caps 20 / 256),
  * free-spin counts, retriggers and guaranteed Phoenix spins are right for the feature,
  * the sum of all wins (capped at the max win) equals the book's payoutMultiplier, which equals the
    payout in the lookup table.

Usage (from the math-sdk root):  python games/crown_of_cinders/tools/replay_check.py [books per mode]
"""

import io
import itertools
import json
import os
import sys

import zstandard

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from game_config import GameConfig  # noqa: E402

ROWS = 5


def replay(book, cfg, mode, lut_payout):
    pays = cfg.pay_by_symbol
    wincap_c = int(cfg.wincap * 100)
    board = None  # [reel] -> list of 7 names (top padding, 5 rows, bottom padding)
    embers = [[0] * ROWS for _ in range(cfg.num_reels)]
    gametype = "basegame"
    total_c = 0
    feature, fs_seen, tot_fs, phoenix_spins = None, 0, 0, set()
    pending_burn = None
    buy = mode in cfg.buy_features
    for ev in book["events"]:
        t = ev["type"]
        if t == "reveal":
            board = [[s["name"] for s in reel] for reel in ev["board"]]
            gametype = ev["gameType"]
            assert all(len(r) == ROWS + 2 for r in board)
            assert all(n not in ("W", "P") for n in board[0][1:-1]), "wild on reel 1"
            if gametype == "basegame":
                assert all(n != "P" for r in board for n in r[1:-1]), "Phoenix in base game"
            assert all(n != "P" for n in board[5][1:-1]), "Phoenix on reel 6"
        elif t == "igniteEmbers":
            assert mode == "ember" and len(ev["embers"]) == 3
            for c in ev["embers"]:
                assert c["value"] == 2 and embers[c["reel"]][c["row"] - 1] == 0
                embers[c["reel"]][c["row"] - 1] = c["value"]
        elif t == "featureStart":
            feature = ev["feature"]
            embers = [[0] * ROWS for _ in range(cfg.num_reels)]
            assert len(ev["embers"]) == cfg.features[feature]["prelit"]
            for c in ev["embers"]:
                assert c["value"] in cfg.features[feature]["prelit_values"]
                embers[c["reel"]][c["row"] - 1] = c["value"]
            if buy:
                assert feature == cfg.buy_features[mode]
        elif t == "freeSpinTrigger":
            tot_fs = ev["totalFs"]
            n = len(ev["positions"])
            assert tot_fs == cfg.freespin_triggers["basegame"][min(n, 6)]
        elif t == "freeSpinRetrigger":
            n = len(ev["positions"])
            assert ev["totalFs"] == tot_fs + cfg.freespin_triggers["freegame"][min(n, 6)]
            tot_fs = ev["totalFs"]
        elif t == "updateFreeSpin":
            assert ev["amount"] == fs_seen and ev["total"] == tot_fs
            fs_seen += 1
        elif t == "phoenixRise":
            assert gametype == "freegame"
            cap = cfg.ember_cap[gametype]
            for pos in ev["positions"]:
                assert board[pos["reel"]][pos["row"]] == "P" and 1 <= pos["reel"] <= 4
                embers = [[2 if v == 0 else min(v * 2, cap) for v in reel] for reel in embers]
            assert embers == ev["embers"], "Phoenix doubling mismatch"
            phoenix_spins.add(fs_seen)
        elif t == "winInfo":
            cap = cfg.ember_cap[gametype]
            expect, burn = {}, set()
            for name in dict.fromkeys(board[0][1:-1]):
                if name not in pays:
                    continue
                per_reel = []
                for reel in range(cfg.num_reels):
                    rows = [
                        r for r in range(ROWS)
                        if board[reel][r + 1] == name or (reel > 0 and board[reel][r + 1] in ("W", "P"))
                    ]
                    if not rows:
                        break
                    per_reel.append(rows)
                kind = len(per_reel)
                if kind < 3:
                    continue
                mult_ways = 0
                for way in itertools.product(*per_reel):
                    mult_ways += max(1, sum(embers[reel][row] for reel, row in enumerate(way)))
                expect[name] = (kind, int(round(pays[name][kind] * mult_ways * 100)))
                burn.update((reel, row) for reel, rows in enumerate(per_reel) for row in rows)
            got = {w["symbol"]: (w["kind"], w["win"]) for w in ev["wins"]}
            if total_c + sum(v[1] for v in expect.values()) < wincap_c:
                assert got == expect, f"win mismatch {got} vs {expect}"
            else:  # the event clips amounts at the max win
                assert set(got) == set(expect)
            assert expect, "winInfo without a win"
            total_c += sum(v[1] for v in expect.values())
            pending_burn = (burn, cap)
        elif t == "updateEmbers":
            burn, cap = pending_burn
            assert {(c["reel"], c["row"] - 1) for c in ev["embers"]} == burn
            for c in ev["embers"]:
                reel, row = c["reel"], c["row"] - 1
                old = embers[reel][row]
                new = 2 if old == 0 else min(old + 1, cap)
                assert c["value"] == new, "ember step mismatch"
                embers[reel][row] = new
        elif t == "tumbleBoard":
            burn, _ = pending_burn
            assert {(c["reel"], c["row"] - 1) for c in ev["explodingSymbols"]} == burn
            for reel in range(cfg.num_reels):
                gone = {row for (r, row) in burn if r == reel}
                new = [s["name"] for s in ev["newSymbols"][reel]]
                assert len(new) == len(gone)
                if gone:
                    col = board[reel]
                    keep = [col[r + 1] for r in range(ROWS) if r not in gone]
                    board[reel] = [new[0]] + new[1:] + [col[0]] + keep + [col[-1]]
                    assert len(board[reel]) == ROWS + 2
            pending_burn = None
        elif t == "coolEmbers":
            assert gametype == "basegame"
            embers = [[0] * ROWS for _ in range(cfg.num_reels)]
        elif t == "setTotalWin":
            assert ev["amount"] == min(total_c, wincap_c)
        elif t == "finalWin":
            assert ev["amount"] == min(total_c, wincap_c)

    payout = book["payoutMultiplier"]
    assert payout == min(total_c, wincap_c), f"payout {payout} vs replay {total_c}"
    assert payout == lut_payout, "book payout differs from lookup table"
    assert payout % 10 == 0
    if total_c < wincap_c and feature is not None:
        assert fs_seen == tot_fs, "free spins not all played"
        rule = cfg.features[feature]["phoenix"]
        if rule == "first4":
            assert any(s <= 4 for s in phoenix_spins), "Inferno without a Phoenix in the first 4 spins"
        if rule == "every3":
            assert all(s in phoenix_spins for s in range(3, tot_fs + 1, 3)), "missing third-spin Phoenix"
    if buy:
        assert payout > 0, "bought feature paid nothing"
    return feature


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    cfg = GameConfig()
    for bm in cfg.bet_modes:
        mode = bm.get_name()
        lut = {}
        with open(os.path.join(cfg.publish_path, f"lookUpTable_{mode}_0.csv"), encoding="UTF-8") as f:
            for line in f:
                i, _, p = line.strip().split(",")
                lut[int(i)] = int(p)
        count, feats, maxes = 0, {}, 0
        with open(os.path.join(cfg.publish_path, f"books_{mode}.jsonl.zst"), "rb") as fh:
            reader = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding="UTF-8")
            for line in reader:
                book = json.loads(line)
                # replay the first `limit` books and every max-win book
                if count >= limit and book["payoutMultiplier"] < cfg.wincap * 100:
                    continue
                f = replay(book, cfg, mode, lut[book["id"]])
                feats[f] = feats.get(f, 0) + 1
                maxes += book["payoutMultiplier"] >= cfg.wincap * 100
                count += 1
        print(f"{mode}: replayed {count} books OK ({maxes} max-win books; features {feats})")


if __name__ == "__main__":
    main()
