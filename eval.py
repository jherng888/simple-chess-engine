import chess

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0
}

def material_balance(board):
    #Returns material score: positive favours white, negative favours black
    score = 0
    for piece_type, value in PIECE_VALUES.items():
        score += value * len(board.pieces(piece_type, chess.WHITE))
        score -= value * len(board.pieces(piece_type, chess.BLACK))
    return score

# Piece-square table for pawns — index 0 = a1, index 63 = h8, from WHITE's perspective
PAWN_TABLE = [
     0,  0,  0,  0,  0,  0,  0,  0,
     5, 10, 10,-20,-20, 10, 10,  5,
     5, -5,-10,  0,  0,-10, -5,  5,
     0,  0,  0, 20, 20,  0,  0,  0,
     5,  5, 10, 25, 25, 10,  5,  5,
    10, 10, 20, 30, 30, 20, 10, 10,
    50, 50, 50, 50, 50, 50, 50, 50,
     0,  0,  0,  0,  0,  0,  0,  0,
]

def piece_square_score(board):
    """Rewards pawns for advancing/central control based on PAWN_TABLE."""
    score = 0
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is None or piece.piece_type != chess.PAWN:
            continue
        if piece.color == chess.WHITE:
            score += PAWN_TABLE[square]
        else:
            # Black's perspective is mirrored (flip the board vertically)
            score -= PAWN_TABLE[chess.square_mirror(square)]
    return score

def mobility_score(board):
    """Rewards having more legal moves available. Positive favors white."""
    # Count moves for whoever's turn it currently is
    current_side_moves = len(list(board.legal_moves))

    # Temporarily flip turn to count the other side's moves,
    # then flip back so the board isn't left in a modified state
    board.turn = not board.turn
    other_side_moves = len(list(board.legal_moves))
    board.turn = not board.turn

    # Figure out which count belongs to white vs black
    if board.turn == chess.WHITE:
        white_moves = current_side_moves
        black_moves = other_side_moves
    else:
        white_moves = other_side_moves
        black_moves = current_side_moves

    return white_moves - black_moves

def king_safety_score(board):
    """Simple version: rewards having castled or moved the king to safety."""
    score = 0

    white_king_square = board.king(chess.WHITE)
    black_king_square = board.king(chess.BLACK)

    # Starting squares: e1 for white king, e8 for black king
    if white_king_square == chess.G1 or white_king_square == chess.C1:
        score += 70  # castled white king is safer than a simple king move
    elif white_king_square != chess.E1:
        score += 30  # king has moved off the back rank starting square

    if black_king_square == chess.G8 or black_king_square == chess.C8:
        score -= 70  # castled black king is safer than a simple king move
    elif black_king_square != chess.E8:
        score -= 30

    return score

def evaluate(board, weights):
    if board.is_checkmate():
        # Whoever is NOT to move just delivered mate — huge score in their favor
        return -99999 if board.turn == chess.WHITE else 99999

    score = 0
    score += weights['material'] * material_balance(board)
    score += weights['position'] * piece_square_score(board)
    score += weights['mobility'] * mobility_score(board)
    score += weights['king_safety'] * king_safety_score(board)
    return score