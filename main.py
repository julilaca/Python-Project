"""Launch the backgammon GUI."""

import tkinter as tk
from game.board import Board
from gui.board_view import BoardView


def main():
    """Create the game board and open the gui window."""
    root = tk.Tk()
    board = Board()
    BoardView(root, board)
    root.mainloop()


if __name__ == "__main__":
    main()
