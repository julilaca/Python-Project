"""Save and load game match state in a json file."""

import json
import os
from game.board import BLACK, WHITE

SAVE_FILE = "savegame.json"


def save_game(board, current_player, scores, match_target, path=SAVE_FILE):
    """Write current game state to a json file."""
    data = {
        "points": board.points,
        "bar": [board.bar[WHITE], board.bar[BLACK]],
        "bear_off": [board.bear_off[WHITE], board.bear_off[BLACK]],
        "dice": board.dice,
        "moves_left": board.moves_left,
        "current_player": current_player,
        "scores": [scores[WHITE], scores[BLACK]],
        "match_target": match_target,
    }
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file)


def load_game(board, path=SAVE_FILE):
    """Load saved state into the board and return turn and score data."""
    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    board.points = data["points"]
    board.bar = {WHITE: data["bar"][0], BLACK: data["bar"][1]}
    board.bear_off = {WHITE: data["bear_off"][0], BLACK: data["bear_off"][1]}
    board.dice = data["dice"]
    board.moves_left = data["moves_left"]

    scores = {WHITE: data["scores"][0], BLACK: data["scores"][1]}
    return data["current_player"], scores, data["match_target"]
