"""Starting point for testing phase 1 board logic and legal moves."""

from game.board import Board, WHITE
from game.rules import get_legal_moves


def main():
    """Run a check of board setup, dice roll, and legal move output."""
    board = Board()
    dice = board.roll_dice()
    moves = get_legal_moves(board, WHITE)

    print("Points:", board.points)
    print("Bar:", board.bar, "Bear off:", board.bear_off)
    print("Dice rolled:", dice, "Moves left:", board.moves_left)
    print("Legal moves (start, end, die):", moves)

    if len(moves) >= 1:
        start, end, die = moves[0]
        board.make_move(WHITE, start, end, die)
        print("Applied move:", (start, end, die))
        print("Updated points:", board.points)
        print("Moves left:", board.moves_left)


if __name__ == "__main__":
    main()
