import chess
from board_utils import new_game, legal_moves, make_move, is_game_over
from search import minimax
from personality import PERSONALITIES
from explain import explain_move

from opening_book import get_book_move

def choose_colour():
    print("Play as White or Black?")
    print("1. White")
    print("2. Black")
    choice = input("> ")
    return chess.WHITE if choice == "1" else chess.BLACK

def choose_personality():
    print("Choose your opponent:")
    names = list(PERSONALITIES.keys())
    for i, name in enumerate(names, 1):
        print(f"{i}. {name}")
    choice = int(input("> ")) - 1
    return names[choice]

# Bot logic
def main():
    board = new_game()
    personality = choose_personality()
    personality_data = PERSONALITIES[personality]
    weights = {k: v for k, v in personality_data.items() if k != 'depth'}
    human_colour = choose_colour()  
    depth = personality_data.get('depth', 3)

    while not is_game_over(board):
        print(board)
        print()

        if board.turn == human_colour:
            move_uci = input("Your move (UCI, e.g. e2e4): ")
            try:
                move = chess.Move.from_uci(move_uci)
                if move not in legal_moves(board):
                    print("Illegal move, try again.")
                    continue
                make_move(board, move)
            except ValueError:
                print("Invalid format, try again.")
                continue
        else:
            book_move = get_book_move(board)
            if book_move is not None:
                move = book_move
                print(f"Bot ({personality}) plays {board.san(move)} (from opening book)")
            else:
                maximizing = board.turn == chess.WHITE
                score, move = minimax(board, depth, float('-inf'), float('inf'), maximizing, weights)
                explanation = explain_move(board, move, weights)
                print(f"Bot ({personality}) plays {board.san(move)}")
                print(explanation)
            make_move(board, move)

    print("Game over!")
    print(f"Result: {board.result()}")

if __name__ == "__main__":
    main()
