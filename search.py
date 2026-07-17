import chess
from eval import evaluate

def minimax(board, depth, alpha, beta, maximizing, weights):
    #Minimax with alpha-beta pruning and move ordering. Returns (score, best_move).
    if depth == 0 or board.is_game_over():
        return evaluate(board, weights), None

    legal = order_moves(board, list(board.legal_moves))
    best_move = None

    if maximizing:
        max_eval = float('-inf')
        for move in legal:
            board.push(move)
            eval_score, _ = minimax(board, depth - 1, alpha, beta, False, weights)
            board.pop()
            if eval_score > max_eval:
                max_eval = eval_score
                best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval, best_move
    else:
        min_eval = float('inf')
        for move in legal:
            board.push(move)
            eval_score, _ = minimax(board, depth - 1, alpha, beta, True, weights)
            board.pop()
            if eval_score < min_eval:
                min_eval = eval_score
                best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return min_eval, best_move

def order_moves(board, moves):
    #Sort moves: castling first, then captures, then checks, then everything else.
    def move_priority(move):
        if board.is_castling(move):
            return 3
        if board.is_capture(move):
            return 2
        board.push(move)
        gives_check = board.is_check()
        board.pop()
        if gives_check:
            return 1
        return 0
    return sorted(moves, key=move_priority, reverse=True)
