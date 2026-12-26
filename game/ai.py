"""Choose random legal moves for AI opponent."""

import random


def choose_random_move(legal_moves):
    """Return one random move from the list of legal ones."""
    if not legal_moves:
        return None
    return random.choice(legal_moves)
