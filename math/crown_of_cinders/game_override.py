"""Overrides of universal SDK state functions for Crown of Cinders."""

from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    """Extend universal state.py functions with game specific state."""

    def reset_book(self):
        super().reset_book()
        self.clear_embers()
        self.feature_type = None
        self.guaranteed_spin = 0
        self.phoenix_count = 0

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}

    def create_board_reelstrips(self) -> None:
        """Inferno and Phoenix Rising free spins use their own reel sets.

        The SDK picks reels from conditions["reel_weights"][gametype]; for those two features the
        free-game entry is swapped for conditions["feature_reels"][feature] while the board is drawn.
        """
        conditions = self.get_current_distribution_conditions()
        feature_reels = conditions.get("feature_reels", {})
        if self.gametype == self.config.freegame_type and self.feature_type in feature_reels:
            reel_weights = conditions["reel_weights"]
            default = reel_weights[self.gametype]
            reel_weights[self.gametype] = feature_reels[self.feature_type]
            try:
                super().create_board_reelstrips()
            finally:
                reel_weights[self.gametype] = default
        else:
            super().create_board_reelstrips()

    def check_repeat(self) -> None:
        """A bought feature always pays something: zero-win rounds are redrawn in the buy modes."""
        super().check_repeat()
        if not self.repeat and self.final_win == 0 and self.get_current_betmode().get_buybonus():
            self.repeat = True
