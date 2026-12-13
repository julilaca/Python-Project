"""Functions that check Backgammon rules and find valid moves."""

from game.board import BLACK, WHITE


def can_bear_off(board, player):
    """Return True if player has no checkers on bar or outside home."""
    if board.bar[player] > 0:
        return False
    if player == WHITE:
        outside = range(6, 24)
    else:
        outside = range(0, 18)
    for i in outside:
        if board.get_owner(i) == player:
            return False
    return True


def is_open(board, player, index):
    """Return True if player can land on point index."""
    if player == WHITE:
        return board.points[index] >= -1
    return board.points[index] <= 1


def has_checkers_behind(board, player, index):
    """Return True if player has checkers behind index in home board."""
    if player == WHITE:
        behind = range(index + 1, 6)
    else:
        behind = range(18, index)
    for i in behind:
        if board.get_owner(i) == player:
            return True
    return False


def get_moves_for_die(board, player, die):
    """Return a list of (start, end, die) moves valid for one die."""
    moves = []

    if board.bar[player] > 0:
        target = 24 - die if player == WHITE else die - 1
        if is_open(board, player, target):
            moves.append((-1, target, die))
        return moves

    bearing_off = can_bear_off(board, player)

    for i in range(24):
        if board.get_owner(i) != player:
            continue

        target = i - die if player == WHITE else i + die

        if 0 <= target <= 23:
            if is_open(board, player, target):
                moves.append((i, target, die))
        elif bearing_off:
            exact = (player == WHITE and target == -1) or (
                player == BLACK and target == 24
            )
            overshoot = (player == WHITE and target < -1) or (
                player == BLACK and target > 24
            )
            if exact or (
                overshoot and not has_checkers_behind(board, player, i)
            ):
                moves.append((i, 24, die))

    return moves


def get_legal_moves(board, player):
    """Return all unique legal (start, end, die) moves for moves_left."""
    legal_moves = []
    for die in set(board.moves_left):
        legal_moves.extend(get_moves_for_die(board, player, die))
    return legal_moves
