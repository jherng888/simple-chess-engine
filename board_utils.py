import chess

def new_game():
    #Creates and returns a fresh chess board in the starting position.
    return chess.Board()

def legal_moves(board):
    #Returns a list of all legal moves in the current position.
    return list(board.legal_moves)

def make_move(board, move):
    #Plays a move on the board (mutates the board in place).
    board.push(move)

def undo_move(board):
    #Undoes the last move played.
    board.pop()

def is_game_over(board):
    #Returns True if the game has ended (checkmate, stalemate, or draw).
    return board.is_game_over()