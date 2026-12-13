"""Board state, dice rolling, and move execution for Backgammon."""

import random

WHITE = 1
BLACK = -1


class Board:
    """Store the 24 points, bar, bear-off counts, and current dice."""

    def __init__(self):
        """Initialize the board with the standard starting positions."""
        self.points = []
        self.bar = {}
        self.bear_off = {}
        self.dice = []
        self.moves_left = []
        self.setup_board()

    def setup_board(self):
        """Place all 15 checkers per player in their starting positions."""
        self.points = [0] * 24
        self.points[23] = 2
        self.points[12] = 5
        self.points[7] = 3
        self.points[5] = 5

        self.points[0] = -2
        self.points[11] = -5
        self.points[16] = -3
        self.points[18] = -5

        self.bar = {WHITE: 0, BLACK: 0}
        self.bear_off = {WHITE: 0, BLACK: 0}
        self.dice = []
        self.moves_left = []

    def roll_dice(self):
        """Roll two dice and return the list of available move steps."""
        d1 = random.randint(1, 6)
        d2 = random.randint(1, 6)
        self.dice = [d1, d2]
        self.moves_left = [d1] * 4 if d1 == d2 else [d1, d2]
        return self.dice

    def get_owner(self, index):
        """Return WHITE, BLACK, or None for the owner of point index."""
        if self.points[index] > 0:
            return WHITE
        if self.points[index] < 0:
            return BLACK
        return None

    def make_move(self, player, start, end, die):
        """Move one checker from start to end and consume die."""
        if start == -1:
            self.bar[player] -= 1
        else:
            self.points[start] -= player

        if end == 24:
            self.bear_off[player] += 1
        else:
            if self.points[end] == -player:
                self.points[end] = 0
                self.bar[-player] += 1
            self.points[end] += player

        self.moves_left.remove(die)
