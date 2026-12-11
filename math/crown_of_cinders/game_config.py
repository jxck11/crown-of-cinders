"""Crown of Cinders - game configuration.

6 reels x 5 rows, 15,625 ways, tumbling wins. Every winning cell is left with an ember whose value
multiplies later wins that use the cell (ember values on a way are summed). Embers cool after each
base spin and persist through free spins, where a Phoenix doubles every ember on the grid.

Publisher: 1000x Games.
"""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Crown of Cinders configuration."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "crown_of_cinders"
        self.provider_name = "1000x_games"
        self.provider_number = 0
        self.game_name = "crown_of_cinders"
        self.working_name = "Crown of Cinders"
        self.wincap = 50000.0
        self.win_type = "ways"
        self.rtp = 0.967
        self.construct_paths()

        # Game dimensions
        self.num_reels = 6
        self.num_rows = [5] * self.num_reels

        # Paytable: multiples of the total bet PER WAY. Stake Engine requires every payout to be a
        # multiple of 0.1x, so 0.1 per way is the smallest pay.
        #            3 of a kind, 4, 5, 6
        pays = {
            "H1": (0.2, 0.5, 1.5, 5.0),  # Ash King mask
            "H2": (0.2, 0.4, 1.0, 3.0),  # Burning sceptre
            "H3": (0.1, 0.3, 0.8, 2.0),  # Flame chalice
            "H4": (0.1, 0.2, 0.5, 1.5),  # Cinder ring
            "L1": (0.1, 0.2, 0.3, 0.8),  # Ruby ember stone
            "L2": (0.1, 0.1, 0.3, 0.6),  # Amber ember stone
            "L3": (0.1, 0.1, 0.2, 0.5),  # Topaz ember stone
            "L4": (0.1, 0.1, 0.2, 0.4),  # Garnet ember stone
            "L5": (0.1, 0.1, 0.2, 0.3),  # Obsidian ember stone
        }
        self.paytable = {}
        for sym, values in pays.items():
            for kind, value in zip((3, 4, 5, 6), values):
                self.paytable[(kind, sym)] = value
        # Same data keyed by symbol, for the ways evaluation.
        self.pay_by_symbol = {sym: dict(zip((3, 4, 5, 6), values)) for sym, values in pays.items()}

        self.include_padding = True
        # W = Ash Wild (reels 2-6). P = Phoenix (free spins only, reels 2-5): doubles all embers, then
        # acts as a wild. S = Crown scatter.
        self.special_symbols = {"wild": ["W", "P"], "scatter": ["S"], "phoenix": ["P"]}

        # Embers
        self.ember_start = 2  # value of a newly lit cell
        self.ember_step = 1  # added by each later burn on the same cell
        self.ember_cap = {self.basegame_type: 20, self.freegame_type: 256}

        # Free spins. 3/4/5/6 Crowns award 8/10/12/15 spins; 5 or 6 Crowns award the Inferno version.
        # Retrigger: 2 Crowns +3 spins, 3 or more +5 spins, no limit.
        self.freespin_triggers = {
            self.basegame_type: {3: 8, 4: 10, 5: 12, 6: 15},
            self.freegame_type: {2: 3, 3: 5, 4: 5, 5: 5, 6: 5},
        }
        self.anticipation_triggers = {
            self.basegame_type: min(self.freespin_triggers[self.basegame_type].keys()) - 1,
            self.freegame_type: min(self.freespin_triggers[self.freegame_type].keys()) - 1,
        }
        self.inferno_min_scatters = 5

        # Feature definitions.
        #   prelit        number of random cells lit before the first free spin
        #   prelit_values ember values drawn (uniformly) for pre-lit cells
        #   phoenix       None | "first4" (one guaranteed Phoenix on a random spin among the first 4)
        #                 | "every3" (a guaranteed Phoenix on every third free spin)
        self.features = {
            "rebirth": {"prelit": 0, "prelit_values": [2], "phoenix": None},
            "inferno": {"prelit": 6, "prelit_values": [2, 3, 4, 5], "phoenix": "first4"},
            "phoenix": {"prelit": 6, "prelit_values": [2, 3, 4, 5], "phoenix": "every3"},
        }
        # Bought features (bet mode name -> feature). Natural triggers pick rebirth/inferno by Crown count.
        self.buy_features = {"bonus": "rebirth", "inferno": "inferno", "phoenix": "phoenix"}
        # Ember Spins: every base spin starts with 3 random cells lit at x2.
        self.base_prelit = {"ember": 3}

        # Reels
        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv", "FR1": "FR1.csv", "FR2": "FR2.csv", "WCAP": "WCAP.csv"}
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(os.path.join(self.reels_path, f))

        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        base_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}}
        feature_reels = {"inferno": {"FR1": 1}, "phoenix": {"FR2": 1}}
        # Max-win books are generated on Phoenix-rich reels so the forced simulations finish quickly.
        wcap_reels = {self.basegame_type: {"BR0": 1}, self.freegame_type: {"WCAP": 1}}
        wcap_feature_reels = {"inferno": {"WCAP": 1}, "phoenix": {"WCAP": 1}}

        def wincap_dist(quota, scatters):
            return Distribution(
                criteria="wincap",
                quota=quota,
                win_criteria=self.wincap,
                conditions={
                    "reel_weights": wcap_reels,
                    "feature_reels": wcap_feature_reels,
                    "scatter_triggers": scatters,
                    "force_wincap": True,
                    "force_freegame": True,
                },
            )

        def freegame_dist(quota, scatters):
            return Distribution(
                criteria="freegame",
                quota=quota,
                conditions={
                    "reel_weights": base_reels,
                    "feature_reels": feature_reels,
                    "scatter_triggers": scatters,
                    "force_wincap": False,
                    "force_freegame": True,
                },
            )

        def zero_dist(quota):
            return Distribution(
                criteria="0",
                quota=quota,
                win_criteria=0.0,
                conditions={
                    "reel_weights": base_reels,
                    "feature_reels": feature_reels,
                    "force_wincap": False,
                    "force_freegame": False,
                },
            )

        def basegame_dist(quota):
            return Distribution(
                criteria="basegame",
                quota=quota,
                conditions={
                    "reel_weights": base_reels,
                    "feature_reels": feature_reels,
                    "force_wincap": False,
                    "force_freegame": False,
                },
            )

        # Crown counts for natural triggers, in the proportions the reels produce them.
        natural_scatters = {3: 2000, 4: 95, 5: 4, 6: 0.3}

        self.bet_modes = [
            BetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    wincap_dist(0.001, {3: 10, 4: 5, 5: 2, 6: 1}),
                    freegame_dist(0.1, natural_scatters),
                    zero_dist(0.4),
                    basegame_dist(0.5),
                ],
            ),
            # Ember Spins (3x): every spin starts with 3 cells lit at x2 and free spins trigger more often.
            BetMode(
                name="ember",
                cost=3.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    wincap_dist(0.001, {3: 10, 4: 5, 5: 2, 6: 1}),
                    freegame_dist(0.2, natural_scatters),
                    zero_dist(0.3),
                    basegame_dist(0.5),
                ],
            ),
            # Free spins buy (100x): Rebirth free spins with 3 Crowns (8 spins).
            BetMode(
                name="bonus",
                cost=100.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    wincap_dist(0.001, {3: 1}),
                    freegame_dist(0.999, {3: 1}),
                ],
            ),
            # Inferno buy (300x): 5 Crowns (12 spins), 6 cells pre-lit at x2-x5, Phoenix in the first 4 spins.
            BetMode(
                name="inferno",
                cost=300.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    wincap_dist(0.001, {5: 1}),
                    freegame_dist(0.999, {5: 1}),
                ],
            ),
            # Phoenix Rising buy (1,000x): 12 spins, 6 cells pre-lit, a Phoenix on every third spin.
            BetMode(
                name="phoenix",
                cost=1000.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    wincap_dist(0.002, {5: 1}),
                    freegame_dist(0.998, {5: 1}),
                ],
            ),
        ]
