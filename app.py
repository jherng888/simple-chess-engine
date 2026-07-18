from flask import Flask, render_template, request, jsonify, redirect, session, flash
from flask_session import Session
import sqlite3
import random
import chess
from werkzeug.security import check_password_hash, generate_password_hash

from board_utils import new_game, make_move, is_game_over
from search import minimax
from personality import PERSONALITIES, BOT_RATINGS
from explain import explain_move
from opening_book import get_book_move
from elo import calculate_elo_change

app = Flask(__name__)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def get_db():
    conn = sqlite3.connect("chess.db")
    conn.row_factory = sqlite3.Row
    return conn

# In-memory game state per session 
games = {}  # session_id -> {"board": ..., "personality": ..., "custom_weights": ..., "depth": ...}


# ---------- AUTH ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username or not password:
            flash("Username and password required.")
            return redirect("/register")
        if password != confirmation:
            flash("Passwords do not match.")
            return redirect("/register")

        db = get_db()
        existing = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if existing:
            flash("Username already taken.")
            db.close()
            return redirect("/register")

        hash_pw = generate_password_hash(password)
        db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", (username, hash_pw))
        db.commit()
        db.close()
        flash("Registered successfully. Please log in.")
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        db = get_db()
        row = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        db.close()

        if row is None or not check_password_hash(row["hash"], password):
            flash("Invalid username or password.")
            return redirect("/login")

        session["user_id"] = row["id"]
        session["username"] = row["username"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- LANDING / PLAY ----------

@app.route("/")
def index():
    if session.get("user_id") is None:
        return redirect("/login")
    return render_template("index.html", personalities=PERSONALITIES, ratings=BOT_RATINGS)


@app.route("/play/<personality>")
def play(personality):
    if session.get("user_id") is None:
        return redirect("/login")
    if personality not in PERSONALITIES:
        flash("Unknown personality.")
        return redirect("/")

    color = request.args.get("color", "white").lower()
    if color not in ["white", "black", "random"]:
        color = "white"
    if color == "random":
        color = random.choice(["white", "black"])

    personality_data = PERSONALITIES[personality].copy()
    depth = personality_data.pop("depth", 3)
    human_color = chess.WHITE if color == "white" else chess.BLACK

    board = new_game()
    initial_status = ""
    initial_explanation = ""

    if human_color == chess.BLACK:
        book_move = get_book_move(board)
        if book_move is not None:
            bot_move = book_move
            initial_explanation = "(From opening book)"
        else:
            maximizing = board.turn == chess.WHITE
            _, bot_move = minimax(board, depth, float('-inf'), float('inf'), maximizing, personality_data)
            initial_explanation = explain_move(board, bot_move, personality_data)
        bot_move_uci = bot_move.uci()
        make_move(board, bot_move)
        initial_status = "Bot played: " + bot_move_uci

    games[session["user_id"]] = {
        "board": board,
        "personality": personality,
        "weights": personality_data,
        "depth": depth,
        "human_color": human_color,
        "opponent_elo": BOT_RATINGS[personality],
        "opponent_name": personality,
    }
    return render_template(
        "play.html",
        personality=personality,
        initial_fen=board.fen(),
        initial_status=initial_status,
        initial_explanation=initial_explanation,
        human_color=color
    )


@app.route("/custom-bot", methods=["GET", "POST"])
def custom_bot():
    if session.get("user_id") is None:
        return redirect("/login")

    if request.method == "POST":
        weights = {
            "material": float(request.form.get("material")),
            "position": float(request.form.get("position")),
            "mobility": float(request.form.get("mobility")),
            "king_safety": float(request.form.get("king_safety")),
        }
        depth = int(request.form.get("depth"))
        name = request.form.get("name") or "Custom Bot"

        board = new_game()
        games[session["user_id"]] = {
            "board": board,
            "personality": name,
            "weights": weights,
            "depth": depth,
            "human_color": chess.WHITE,
            # custom bots don't affect ranked Elo
            "opponent_elo": None,
            "opponent_name": name,
        }
        return render_template(
            "play.html",
            personality=name,
            initial_fen=board.fen(),
            initial_status='',
            initial_explanation='',
            human_color='white'
        )

    return render_template("custom_bot.html")


# ---------- MOVE ENDPOINT ----------

@app.route("/move", methods=["POST"])
def move():
    if session.get("user_id") is None:
        return jsonify({"error": "not logged in"}), 401

    game = games.get(session["user_id"])
    if game is None:
        return jsonify({"error": "no active game"}), 400

    board = game["board"]
    weights = game["weights"]
    depth = game["depth"]

    # data input from the browser
    data = request.get_json()
    try:
        human_move = chess.Move.from_uci(data["move"])
    except ValueError:
        return jsonify({"error": "invalid move format"}), 400

    if human_move not in board.legal_moves:
        return jsonify({"error": "illegal move"}), 400

    make_move(board, human_move)

    if is_game_over(board):
        return finish_game(board, game)

    book_move = get_book_move(board)
    if book_move is not None:
        bot_move = book_move
        explanation = "(From opening book)"
    else:
        maximizing = board.turn == chess.WHITE
        score, bot_move = minimax(board, depth, float('-inf'), float('inf'), maximizing, weights)
        explanation = explain_move(board, bot_move, weights)

    bot_move_uci = bot_move.uci()
    make_move(board, bot_move)

    if is_game_over(board):
        return finish_game(board, game, bot_move_uci, explanation)

    return jsonify({
        "botMove": bot_move_uci,
        "explanation": explanation,
        "fen": board.fen(),
        "gameOver": False
    })


def finish_game(board, game, bot_move_uci=None, explanation=None):
    """Handles game-over: determines result, updates Elo, logs to DB."""
    result = board.result()  # "1-0", "0-1", "1/2-1/2"

    
    if result == "1-0":
        score = 1 if game.get("human_color", chess.WHITE) == chess.WHITE else 0
    elif result == "0-1":
        score = 1 if game.get("human_color", chess.WHITE) == chess.BLACK else 0
    else:
        score = 0.5

    if score == 1:
        outcome = "win"
    elif score == 0.5:
        outcome = "draw"
    else:
        outcome = "loss"

    elo_change = 0
    db = get_db()
    user_row = db.execute("SELECT elo FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    user_elo = user_row["elo"]

    if game["opponent_elo"] is not None:
        elo_change = calculate_elo_change(user_elo, game["opponent_elo"], score)
        db.execute("UPDATE users SET elo = elo + ? WHERE id = ?", (elo_change, session["user_id"]))

    db.execute(
        "INSERT INTO games (user_id, opponent_name, opponent_elo, result, elo_change) VALUES (?, ?, ?, ?, ?)",
        (session["user_id"], game["opponent_name"], game["opponent_elo"], outcome, elo_change)
    )
    db.commit()
    db.close()

    return jsonify({
        "botMove": bot_move_uci,
        "explanation": explanation,
        "fen": board.fen(),
        "gameOver": True,
        "result": result,
        "eloChange": elo_change
    })


# ---------- LEADERBOARD / PROFILE ----------

@app.route("/leaderboard")
def leaderboard():
    if session.get("user_id") is None:
        return redirect("/login")
    db = get_db()
    #db.execute returns a cursor, fetchall() gets all rows as a list of sqlite3.Row objects
    users = db.execute("SELECT username, elo FROM users ORDER BY elo DESC").fetchall()
    db.close()
    return render_template("leaderboard.html", users=users)


@app.route("/profile")
def profile():
    if session.get("user_id") is None:
        return redirect("/login")
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    game_history = db.execute(
        "SELECT * FROM games WHERE user_id = ? ORDER BY played_at DESC", (session["user_id"],)
    ).fetchall()
    db.close()
    return render_template("profile.html", user=user, games=game_history)


if __name__ == "__main__":
    app.run()