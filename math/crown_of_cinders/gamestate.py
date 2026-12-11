"""Crown of Cinders game logic: one simulated round per run_spin call."""

from game_override import GameStateOverride


class GameState(GameStateOverride):
    """Base game and free spins."""

    def run_spin(self, sim: int, simulation_seed=None) -> None:
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.start_base_spin()
            self.draw_base_board()

            self.play_tumble_chain()
            self.set_end_tumble_event()
            self.cool_embers()
            self.win_manager.update_gametype_wins(self.gametype)

            if not self.wincap_triggered and self.check_fs_condition() and self.check_freespin_entry():
                self.run_freespin_from_base()

            self.evaluate_finalwin()
            self.check_repeat()

        self.imprint_wins()

    def run_freespin(self) -> None:
        self.reset_fs_spin()
        self.start_feature()
        # The round ends the moment total wins reach the max win; remaining spins are forfeited.
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_freespin_board()

            self.play_tumble_chain()
            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            if not self.wincap_triggered and self.check_fs_condition():
                self.update_fs_retrigger_amt()

        self.end_freespin()
