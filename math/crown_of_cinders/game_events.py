"""Crown of Cinders specific book events.

Row indices follow the SDK convention: when padding is included, visible rows are 1..5.
"""

from src.events.events import json_ready_sym

FEATURE_START = "featureStart"
IGNITE_EMBERS = "igniteEmbers"
UPDATE_EMBERS = "updateEmbers"
PHOENIX_RISE = "phoenixRise"
COOL_EMBERS = "coolEmbers"
TUMBLE_BOARD = "tumbleBoard"


def _row(gamestate, row: int) -> int:
    return row + 1 if gamestate.config.include_padding else row


def _cells(gamestate, cells: list) -> list:
    return [
        {"reel": reel, "row": _row(gamestate, row), "value": int(gamestate.embers[reel][row])}
        for reel, row in cells
    ]


def feature_start_event(gamestate, lit_cells: list) -> None:
    """Free spins are starting: which feature, and which cells start lit. The ember grid is cleared first."""
    event = {
        "index": len(gamestate.book.events),
        "type": FEATURE_START,
        "feature": gamestate.feature_type,
        "embers": _cells(gamestate, lit_cells),
    }
    gamestate.book.add_event(event, copy=False)


def ignite_embers_event(gamestate, lit_cells: list) -> None:
    """Cells lit before a base spin (Ember Spins mode)."""
    event = {
        "index": len(gamestate.book.events),
        "type": IGNITE_EMBERS,
        "embers": _cells(gamestate, lit_cells),
    }
    gamestate.book.add_event(event, copy=False)


def update_embers_event(gamestate, burnt_cells: list) -> None:
    """New ember values on the cells that just burned. Sent after winInfo and before tumbleBoard."""
    event = {
        "index": len(gamestate.book.events),
        "type": UPDATE_EMBERS,
        "embers": _cells(gamestate, burnt_cells),
    }
    gamestate.book.add_event(event, copy=False)


def phoenix_rise_event(gamestate, phoenix_cells: list) -> None:
    """One or more Phoenix symbols landed. `embers` is the whole grid, [reel][row], after doubling."""
    event = {
        "index": len(gamestate.book.events),
        "type": PHOENIX_RISE,
        "positions": [{"reel": reel, "row": _row(gamestate, row)} for reel, row in phoenix_cells],
        "embers": [[int(v) for v in reel] for reel in gamestate.embers],
    }
    gamestate.book.add_event(event, copy=False)


def cool_embers_event(gamestate) -> None:
    """End of a base spin: every ember cools and clears."""
    gamestate.book.add_event({"index": len(gamestate.book.events), "type": COOL_EMBERS}, copy=False)


def tumble_board_event(gamestate, burnt_cells: list) -> None:
    """Same shape as the SDK tumbleBoard event, but each burning cell is listed once
    (a wild can be part of several winning symbols)."""
    special_attributes = list(gamestate.config.special_symbols.keys())
    exploding = [{"reel": reel, "row": _row(gamestate, row)} for reel, row in sorted(burnt_cells)]
    new_symbols = [[] for _ in range(gamestate.config.num_reels)]
    for reel, syms in enumerate(gamestate.new_symbols_from_tumble):
        if len(syms) > 0:
            new_symbols[reel] = [json_ready_sym(s, special_attributes) for s in syms]
    event = {
        "index": len(gamestate.book.events),
        "type": TUMBLE_BOARD,
        "newSymbols": new_symbols,
        "explodingSymbols": exploding,
    }
    gamestate.book.add_event(event, copy=False)
