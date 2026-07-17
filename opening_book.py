import chess
import random

OPENING_BOOK = {
    chess.STARTING_FEN: ["e2e4", "d2d4", "g1f3", "c2c4"],
}

def get_book_move(board):
    """Returns a move from the opening book if available, else None."""
    fen = board.fen()
    if fen in OPENING_BOOK:
        uci = random.choice(OPENING_BOOK[fen])
        return chess.Move.from_uci(uci)
    return None