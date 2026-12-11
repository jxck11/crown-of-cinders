"""Crown of Cinders: generate books, lookup tables and config files.

    python games/crown_of_cinders/run.py [--skip-sims] [mode ...]     (from the math-sdk root, in the SDK virtualenv)

Steps
  1. run_sims          simulate every bet mode with the Stake Engine math SDK and write the books
  2. run_optimization  set the lookup-table weights (tools/optimize_weights.py) so each mode hits its targets
  3. run_format_checks the SDK's own RGS format and Studio limit checks
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gamestate import GameState
from game_config import GameConfig
from utils.rgs_verification import execute_all_tests
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":

    num_threads = 4
    batching_size = 12500
    compression = True
    profiling = False

    num_sim_args = {
        "base": int(5e5),
        "ember": int(5e5),
        "bonus": int(1e5),
        "inferno": int(1e5),
        "phoenix": int(1e5),
    }

    # `--skip-sims` reuses the books already in library/ and only redoes the weights and checks.
    run_conditions = {
        "run_sims": "--skip-sims" not in sys.argv,
        "run_optimization": True,
        "run_format_checks": True,
    }
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    if only:
        num_sim_args = {k: v for k, v in num_sim_args.items() if k in only}

    config = GameConfig()
    gamestate = GameState(config)

    if run_conditions["run_sims"]:
        create_books(gamestate, config, num_sim_args, batching_size, num_threads, compression, profiling)

    generate_configs(gamestate)

    if run_conditions["run_optimization"]:
        from tools.optimize_weights import optimize_all

        optimize_all(config, list(num_sim_args.keys()))
        generate_configs(gamestate)

    if run_conditions["run_format_checks"]:
        execute_all_tests(config)
