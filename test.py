import chess
from board_utils import new_game
from search import minimax
from personality import PERSONALITIES

board = new_game()
for uci in ["f2f3", "e7e5", "g2g4"]:
    board.push(chess.Move.from_uci(uci))

maximizing = board.turn == chess.WHITE
score, move = minimax(board, 2, float('-inf'), float('inf'), maximizing, PERSONALITIES['professor'])
print(f"Move: {board.san(move)}, Score: {score}")