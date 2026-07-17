from eval import material_balance, piece_square_score, mobility_score, king_safety_score

TEMPLATES = {
    'material':    "I played {move} to win material.",
    'position':    "I played {move} to improve my piece placement.",
    'mobility':    "I played {move} to open up more options for my pieces.",
    'king_safety': "I played {move} to keep my king safer.",
}

def explain_move(board, move, weights):
    """Explains why a move was chosen, based on which eval component changed most."""
    material_before = material_balance(board)
    position_before = piece_square_score(board)
    mobility_before = mobility_score(board)
    king_safety_before = king_safety_score(board)

    board.push(move)

    material_after = material_balance(board)
    position_after = piece_square_score(board)
    mobility_after = mobility_score(board)
    king_safety_after = king_safety_score(board)

    board.pop()

    deltas = {
        'material':    weights['material']    * (material_after - material_before),
        'position':    weights['position']    * (position_after - position_before),
        'mobility':    weights['mobility']    * (mobility_after - mobility_before),
        'king_safety': weights['king_safety'] * (king_safety_after - king_safety_before),
    }

    top_reason = max(deltas, key=lambda k: abs(deltas[k]))
    return TEMPLATES[top_reason].format(move=board.san(move))