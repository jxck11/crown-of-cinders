"""Crown of Cinders executables: embers, Phoenix, tumbling and feature setup."""

import random

from game_calculations import GameCalculations
from game_events import (
    feature_start_event,
    ignite_embers_event,
    update_embers_event,
    phoenix_rise_event,
    cool_embers_event,
    tumble_board_event,
)
from src.events.events import reveal_event, fs_trigger_event


class GameExecutables(GameCalculations):
    """Game specific executable functions."""

    # ---- embers ---------------------------------------------------------------------------------

    def clear_embers(self) -> None:
        self.embers = [[0] * self.config.num_rows[reel] for reel in range(self.config.num_reels)]

    def light_random_cells(self, count: int, values: list) -> list:
        """Light `count` distinct unlit cells. Returns the cells as (reel, row)."""
        unlit = [
            (reel, row)
            for reel in range(self.config.num_reels)
            for row in range(self.config.num_rows[reel])
            if self.embers[reel][row] == 0
        ]
        cells = random.sample(unlit, count)
        for reel, row in cells:
            self.embers[reel][row] = random.choice(values)
        return sorted(cells)

    def start_base_spin(self) -> None:
        """Ember Spins mode: light cells before the reveal."""
        count = self.config.base_prelit.get(self.betmode, 0)
        if count > 0:
            cells = self.light_random_cells(count, [self.config.ember_start])
            ignite_embers_event(self, cells)

    def cool_embers(self) -> None:
        """Embers clear at the end of every base spin."""
        if any(v > 0 for reel in self.embers for v in reel):
            self.clear_embers()
            cool_embers_event(self)

    def burn_winning_cells(self) -> list:
        """Raise the ember on every cell that was part of a win. Returns the burnt cells."""
        cap = self.config.ember_cap[self.gametype]
        burnt = []
        for reel, column in enumerate(self.board):
            for row, sym in enumerate(column):
                if sym.explode:
                    value = self.embers[reel][row]
                    if value == 0:
                        self.embers[reel][row] = self.config.ember_start
                    else:
                        self.embers[reel][row] = min(value + self.config.ember_step, cap)
                    burnt.append((reel, row))
        update_embers_event(self, burnt)
        return burnt

    # ---- phoenix --------------------------------------------------------------------------------

    def fire_phoenixes(self) -> None:
        """Every Phoenix that has just landed doubles all embers (and lights unlit cells at x2)."""
        if self.gametype != self.config.freegame_type:
            return
        landed = []
        for reel, column in enumerate(self.board):
            for row, sym in enumerate(column):
                if sym.name == "P" and not sym.locked:
                    sym.locked = True  # a Phoenix fires once, then stays on the board as a wild
                    landed.append((reel, row))
        if not landed:
            return
        cap = self.config.ember_cap[self.gametype]
        for _ in landed:
            for reel in range(self.config.num_reels):
                column = self.embers[reel]
                for row, value in enumerate(column):
                    column[row] = self.config.ember_start if value == 0 else min(value * 2, cap)
        self.phoenix_count += len(landed)
        phoenix_rise_event(self, landed)

    def place_guaranteed_phoenix(self) -> None:
        """Put a Phoenix on a random cell of reels 2-5 if the reveal has none."""
        if any(sym.name == "P" for column in self.board for sym in column):
            return
        while True:
            reel = random.randint(1, 4)
            row = random.randrange(self.config.num_rows[reel])
            if self.board[reel][row].name != "S":
                break
        self.board[reel][row] = self.create_symbol("P")
        self.get_special_symbols_on_board()

    # ---- boards ---------------------------------------------------------------------------------

    def draw_base_board(self) -> None:
        """Reveal for the base spin. A bought feature always opens on a board with no ways win."""
        self.draw_board(emit_event=False)
        if self.get_current_betmode().get_buybonus():
            while self.get_ember_ways_wins()["totalWin"] > 0:
                self.draw_board(emit_event=False)
        reveal_event(self)

    def draw_freespin_board(self) -> None:
        guarantee = self.config.features[self.feature_type]["phoenix"]
        self.draw_board(emit_event=False)
        if (guarantee == "first4" and self.fs == self.guaranteed_spin) or (
            guarantee == "every3" and self.fs % 3 == 0
        ):
            self.place_guaranteed_phoenix()
        reveal_event(self)

    def play_tumble_chain(self) -> None:
        """Evaluate the revealed board and keep tumbling while there are wins."""
        self.fire_phoenixes()
        self.evaluate_board()
        while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
            burnt = self.burn_winning_cells()
            self.tumble_board()
            tumble_board_event(self, burnt)
            self.fire_phoenixes()
            self.evaluate_board()

    def evaluate_board(self) -> None:
        self.win_data = self.get_ember_ways_wins()
        if self.win_data["totalWin"] > 0:
            self.win_manager.tumble_win = self.win_data["totalWin"]
            self.win_manager.update_spinwin(self.win_data["totalWin"])
        self.emit_tumble_win_events()

    # ---- free spins -----------------------------------------------------------------------------

    def scatter_count(self) -> int:
        return self.count_special_symbols("scatter")

    def update_freespin_amount(self, scatter_key: str = "scatter") -> None:
        """Initial free spins from the base game. Also fixes the feature type."""
        triggers = self.config.freespin_triggers[self.gametype]
        count = min(self.scatter_count(), max(triggers.keys()))
        self.tot_fs = triggers[count]
        if self.betmode in self.config.buy_features:
            self.feature_type = self.config.buy_features[self.betmode]
        elif count >= self.config.inferno_min_scatters:
            self.feature_type = "inferno"
        else:
            self.feature_type = "rebirth"
        fs_trigger_event(self, basegame_trigger=True, freegame_trigger=False)

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter") -> None:
        triggers = self.config.freespin_triggers[self.gametype]
        count = min(self.scatter_count(), max(triggers.keys()))
        self.tot_fs += triggers[count]
        fs_trigger_event(self, freegame_trigger=True, basegame_trigger=False)

    def start_feature(self) -> None:
        """Clear the grid, light the feature's starting cells and fix the guaranteed Phoenix spin."""
        feature = self.config.features[self.feature_type]
        self.clear_embers()
        cells = []
        if feature["prelit"] > 0:
            cells = self.light_random_cells(feature["prelit"], feature["prelit_values"])
        self.guaranteed_spin = random.randint(1, 4)
        feature_start_event(self, cells)
