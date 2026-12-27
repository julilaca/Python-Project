"""Draw the backgammon board and handle player clicks."""

import tkinter as tk
from game.ai import choose_random_move
from game.board import BLACK, WHITE, Board
from game.rules import get_legal_moves
from game.storage import load_game, save_game


class BoardView:
    """Handle the game window, board drawing, matches, and saving."""

    def __init__(self, root, board, match_target=3):
        """Set up the window, canvas, buttons, and starting match state."""
        self.root = root
        self.board = board
        self.root.title("Backgammon")

        self.match_target = match_target
        self.scores = {WHITE: 0, BLACK: 0}
        self.current_player = WHITE
        self.selected_start = None
        self.legal_moves = []
        self.game_over = False
        self.match_over = False

        self.canvas = tk.Canvas(
            root, width=820, height=500, bg="#d9b38c", highlightthickness=0
        )
        self.canvas.pack(padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        controls = tk.Frame(root)
        controls.pack(pady=5)

        self.roll_btn = tk.Button(
            controls, text="Roll Dice", command=self.handle_roll_dice
        )
        self.roll_btn.pack(side=tk.LEFT, padx=8)

        self.next_btn = tk.Button(
            controls, text="Next Game", command=self.start_next_game
        )

        self.save_btn = tk.Button(
            controls, text="Save", command=self.handle_save
        )
        self.save_btn.pack(side=tk.LEFT, padx=8)

        self.load_btn = tk.Button(
            controls, text="Load", command=self.handle_load
        )
        self.load_btn.pack(side=tk.LEFT, padx=8)

        self.score_label = tk.Label(controls, text="", font=("Arial", 11))
        self.score_label.pack(side=tk.LEFT, padx=10)

        self.status_label = tk.Label(controls, text="", font=("Arial", 11))
        self.status_label.pack(side=tk.LEFT, padx=10)

        self.update_score_label()
        self.update_status()
        self.draw_board()

    def handle_save(self):
        """Save current game and match progress."""
        save_game(
            self.board, self.current_player, self.scores, self.match_target
        )
        self.status_label.config(text="Game saved.")

    def handle_load(self):
        """Load the last saved game and match progress."""
        loaded = load_game(self.board)
        if loaded is None:
            self.status_label.config(text="No save file found.")
            return

        self.current_player, self.scores, self.match_target = loaded
        self.selected_start = None
        self.game_over = (
            self.board.bear_off[WHITE] == 15
            or self.board.bear_off[BLACK] == 15
        )
        self.match_over = (
            self.scores[WHITE] >= self.match_target
            or self.scores[BLACK] >= self.match_target
        )
        self.legal_moves = (
            get_legal_moves(self.board, self.current_player)
            if self.board.dice and not self.game_over
            else []
        )

        self.next_btn.pack_forget()
        if self.game_over:
            self.roll_btn.pack_forget()
            self.next_btn.config(
                text="New Match" if self.match_over else "Next Game"
            )
            self.next_btn.pack(
                side=tk.LEFT, padx=8, before=self.save_btn
            )
        elif self.current_player == WHITE and not self.board.dice:
            self.roll_btn.pack(side=tk.LEFT, padx=8, before=self.save_btn)
        else:
            self.roll_btn.pack_forget()

        self.update_score_label()
        self.update_status()
        self.draw_board()

        if not self.game_over and self.current_player == BLACK:
            self.root.after(600, self.run_ai_turn)

    def start_next_game(self):
        """Reset the board for the next game or match."""
        fresh = Board()
        self.board.points = fresh.points
        self.board.bar = fresh.bar
        self.board.bear_off = fresh.bear_off
        self.board.dice = []
        self.board.moves_left = []

        if self.match_over:
            self.scores = {WHITE: 0, BLACK: 0}
            self.match_over = False

        self.current_player = WHITE
        self.selected_start = None
        self.legal_moves = []
        self.game_over = False

        self.next_btn.pack_forget()
        self.roll_btn.pack(side=tk.LEFT, padx=8, before=self.save_btn)
        self.update_score_label()
        self.update_status()
        self.draw_board()

    def get_win_points(self, winner, loser):
        """Calculate match points for the type of win"""
        if self.board.bear_off[loser] > 0:
            return 1, "Single"
        loser_in_winner_home = False
        if winner == WHITE:
            loser_in_winner_home = any(
                self.board.points[i] < 0 for i in range(18, 24)
            )
        else:
            loser_in_winner_home = any(
                self.board.points[i] > 0 for i in range(0, 6)
            )
        if self.board.bar[loser] > 0 or loser_in_winner_home:
            return 3, "Backgammon"
        return 2, "Gammon"

    def handle_roll_dice(self):
        """Roll the dice, find legal moves, and update the display."""
        if self.game_over or self.current_player != WHITE:
            return

        self.board.roll_dice()
        self.selected_start = None
        self.legal_moves = get_legal_moves(self.board, self.current_player)
        self.roll_btn.pack_forget()

        if not self.legal_moves:
            self.switch_turn()
            self.status_label.config(text="no legal moves. Turn: Black")
        else:
            self.update_status()

        self.draw_board()

    def run_ai_turn(self):
        """Roll dice and play random valid moves for the AI player."""
        if self.game_over or self.current_player != BLACK:
            return

        if not self.board.dice:
            self.board.roll_dice()
            self.legal_moves = get_legal_moves(self.board, BLACK)
            self.update_status()
            self.draw_board()
            if not self.legal_moves:
                self.switch_turn()
                self.status_label.config(text="no legal moves. Turn: White")
                return
            self.root.after(600, self.run_ai_turn)
            return

        move = choose_random_move(self.legal_moves)
        if move is None:
            self.switch_turn()
            self.draw_board()
            return

        start, end, die = move
        self.board.make_move(BLACK, start, end, die)
        self.draw_board()

        if self.check_winner():
            return

        self.legal_moves = get_legal_moves(self.board, BLACK)
        if not self.board.moves_left or not self.legal_moves:
            self.switch_turn()
        else:
            self.update_status()
            self.root.after(600, self.run_ai_turn)

    def switch_turn(self):
        """The turn goes to the other player and dice is reset."""
        self.current_player = BLACK if self.current_player == WHITE else WHITE
        self.selected_start = None
        self.legal_moves = []
        self.board.dice = []
        self.board.moves_left = []
        self.update_status()

        if self.current_player == BLACK:
            self.roll_btn.pack_forget()
            self.root.after(600, self.run_ai_turn)
        else:
            self.roll_btn.pack(side=tk.LEFT, padx=8, before=self.save_btn)

    def check_winner(self):
        """Check if the active player won the game or the match."""
        if self.board.bear_off[self.current_player] == 15:
            winner = self.current_player
            loser = BLACK if winner == WHITE else WHITE
            winner_name = "White" if winner == WHITE else "Black"

            pts, win_type = self.get_win_points(winner, loser)
            self.scores[winner] += pts
            self.game_over = True
            self.legal_moves = []
            self.selected_start = None
            self.roll_btn.pack_forget()

            if self.scores[winner] >= self.match_target:
                self.match_over = True
                self.next_btn.config(text="New Match")
                self.status_label.config(
                    text=f"{winner_name} wins match ({win_type}, +{pts})!"
                )
            else:
                self.next_btn.config(text="Next Game")
                self.status_label.config(
                    text=f"{winner_name} wins game ({win_type}, +{pts})!"
                )

            self.next_btn.pack(side=tk.LEFT, padx=8, before=self.save_btn)
            self.update_score_label()
            return True
        return False

    def update_score_label(self):
        """Display current match score and target."""
        self.score_label.config(
            text=(
                f"score W:{self.scores[WHITE]}  B:{self.scores[BLACK]} "
                f"(to {self.match_target})"
            )
        )

    def update_status(self):
        """Show the current turn, dice, and remaining moves on screen."""
        name = "White" if self.current_player == WHITE else "Black"
        dice_text = str(self.board.dice) if self.board.dice else "None"
        left_text = str(self.board.moves_left)
        self.status_label.config(
            text=f"Turn: {name} | Dice: {dice_text} | Moves left: {left_text}"
        )

    def get_point_x(self, index):
        """Calculate the left x position on the canvas for a point."""
        if 12 <= index <= 17:
            return 20 + (index - 12) * 55
        if 18 <= index <= 23:
            return 20 + 6 * 55 + 50 + (index - 18) * 55
        if 6 <= index <= 11:
            return 20 + (11 - index) * 55
        return 20 + 6 * 55 + 50 + (5 - index) * 55

    def get_valid_destinations(self):
        """List all points the selected checker can legally move to."""
        targets = []
        if self.selected_start is None:
            return targets
        for start, end, _ in self.legal_moves:
            if start == self.selected_start and end not in targets:
                targets.append(end)
        return targets

    def on_canvas_click(self, click):
        """Select a checker or move it to the clicked destination."""
        if (
            self.game_over
            or self.current_player != WHITE
            or not self.legal_moves
        ):
            return

        clicked = self.pixel_to_location(click.x, click.y)
        if clicked is None:
            return

        destinations = self.get_valid_destinations()
        if self.selected_start is not None and clicked in destinations:
            for start, end, die in self.legal_moves:
                if start == self.selected_start and end == clicked:
                    self.board.make_move(self.current_player, start, end, die)
                    break

            self.selected_start = None
            if not self.check_winner():
                self.legal_moves = get_legal_moves(
                    self.board, self.current_player
                )
                if not self.board.moves_left or not self.legal_moves:
                    self.switch_turn()
                else:
                    self.update_status()

            self.draw_board()
            return

        has_move = False
        for start, end, die in self.legal_moves:
            if start == clicked:
                has_move = True
                break

        self.selected_start = clicked if has_move else None
        self.draw_board()

    def pixel_to_location(self, x, y):
        """Find which point, bar, or off area was clicked."""
        bar_x = 20 + 6 * 55
        if bar_x <= x <= bar_x + 50:
            return -1

        off_x = 20 + 12 * 55 + 50
        if off_x <= x <= off_x + 70:
            return 24

        is_top = y < 250
        for i in range(24):
            if (i >= 12) != is_top:
                continue
            px = self.get_point_x(i)
            if px <= x <= px + 55:
                return i
        return None

    def draw_board(self):
        """Refresh the entire board using the latest game state."""
        self.canvas.delete("all")
        bar_x = 20 + 6 * 55
        off_x = 20 + 12 * 55 + 50

        self.canvas.create_rectangle(
            bar_x, 10, bar_x + 50, 490, fill="#a0522d", outline="#5c3a21"
        )
        self.canvas.create_rectangle(
            off_x, 10, off_x + 70, 490, fill="#a0522d", outline="#5c3a21"
        )

        destinations = self.get_valid_destinations()
        if 24 in destinations:
            self.canvas.create_rectangle(
                off_x, 10, off_x + 70, 490, fill="#90ee90", outline="#228b22"
            )

        for i in range(24):
            self.draw_point(i, i in destinations)

        self.draw_bar_and_off()

    def draw_point(self, index, is_dest):
        """Draw one triangle and stack its checkers on top."""
        x = self.get_point_x(index)
        is_top = index >= 12

        if is_dest:
            color = "#66cc66"
        elif self.selected_start == index:
            color = "#ffd966"
        else:
            color = "#a0522d" if index % 2 == 0 else "#f5deb3"

        if is_top:
            coords = [x, 10, x + 55, 10, x + 27, 210]
        else:
            coords = [x, 490, x + 55, 490, x + 27, 290]

        self.canvas.create_polygon(coords, fill=color, outline="#5c3a21")

        count = self.board.points[index]
        if count != 0:
            owner = WHITE if count > 0 else BLACK
            total = abs(count)
            shown = min(total, 5)
            for step in range(shown):
                cy = 32 + step * 36 if is_top else 468 - step * 36
                label = str(total) if (step == 4 and total > 5) else ""
                self.draw_checker(x + 27, cy, owner, label)

    def draw_bar_and_off(self):
        """Draw checkers on the bar and the bear off counts."""
        bar_x = 20 + 6 * 55 + 25
        if self.selected_start == -1:
            self.canvas.create_rectangle(
                bar_x - 25, 10, bar_x + 25, 490, fill="#ffd966", outline=""
            )

        if self.board.bar[WHITE] > 0:
            self.draw_checker(bar_x, 210, WHITE, str(self.board.bar[WHITE]))
        if self.board.bar[BLACK] > 0:
            self.draw_checker(bar_x, 290, BLACK, str(self.board.bar[BLACK]))

        off_x = 20 + 12 * 55 + 85
        self.canvas.create_text(
            off_x,
            40,
            text=f"Black Off\n{self.board.bear_off[BLACK]}",
            fill="#ffffff",
        )
        self.canvas.create_text(
            off_x,
            460,
            text=f"White Off\n{self.board.bear_off[WHITE]}",
            fill="#ffffff",
        )

    def draw_checker(self, cx, cy, owner, text=""):
        """Draw a checker circle and show the count if provided."""
        fill = "#ffffff" if owner == WHITE else "#222222"
        text_color = "#000000" if owner == WHITE else "#ffffff"
        self.canvas.create_oval(
            cx - 18, cy - 18, cx + 18, cy + 18, fill=fill, outline="#000000"
        )
        if text:
            self.canvas.create_text(cx, cy, text=text, fill=text_color)
