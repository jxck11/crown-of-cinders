"""Crown of Cinders win calculation: ways pays with summed ember multipliers."""

from src.executables.executables import Executables


class GameCalculations(Executables):
    """Game specific calculations."""

    def get_ember_ways_wins(self) -> dict:
        """Evaluate the board for ways wins, left to right from reel 1.

        A way uses one matching cell on each of its reels. Its multiplier is the SUM of the ember values
        on those cells, or x1 when none of them is lit. For a symbol with n_r matching cells on reel r,
        the total over all of its ways is therefore:

            sum_r (embers on reel r) * (ways / n_r)  +  (number of ways that use only unlit cells)

        Winning symbols are flagged with `explode`.
        """
        board, embers = self.board, self.embers
        num_reels = self.config.num_reels
        wins, total = [], 0.0
        seen = set()
        for first in board[0]:
            name = first.name
            if name in seen:
                continue
            seen.add(name)
            pays = self.config.pay_by_symbol.get(name)
            if pays is None:
                continue
            per_reel = []
            for reel in range(num_reels):
                rows = [
                    row for row, sym in enumerate(board[reel]) if sym.name == name or (reel > 0 and sym.wild)
                ]
                if not rows:
                    break
                per_reel.append(rows)
            kind = len(per_reel)
            if kind not in pays:
                continue

            ways, unlit_ways = 1, 1
            for reel, rows in enumerate(per_reel):
                ways *= len(rows)
                unlit_ways *= sum(1 for row in rows if embers[reel][row] == 0)
            mult_ways = unlit_ways
            for reel, rows in enumerate(per_reel):
                mult_ways += sum(embers[reel][row] for row in rows) * (ways // len(rows))

            win = round(pays[kind] * mult_ways, 2)
            positions = []
            for reel, rows in enumerate(per_reel):
                for row in rows:
                    board[reel][row].explode = True
                    positions.append({"reel": reel, "row": row})
            wins.append(
                {
                    "symbol": name,
                    "kind": kind,
                    "win": win,
                    "positions": positions,
                    "meta": {
                        "ways": ways,
                        "multWays": mult_ways,
                        "winWithoutMult": round(pays[kind] * ways, 2),
                    },
                }
            )
            total += win

        return {"totalWin": round(total, 2), "wins": wins}
