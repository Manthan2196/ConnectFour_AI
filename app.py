from flask import Flask, redirect, render_template, request, session, url_for
import numpy as np
import random

from player import AIPlayer, RandomPlayer


app = Flask(__name__)
app.secret_key = "connect4_render_secret_key"

BOARD_SHAPE = (6, 7)
DIFFICULTY_SETTINGS = {
    "easy": {"depth": 1, "random_move_chance": 0.55},
    "medium": {"depth": 3, "random_move_chance": 0.2},
    "hard": {"depth": 5, "random_move_chance": 0.0},
    "random": {"depth_range": (1, 5), "random_move_chance": 0.15},
}


def choose_ai_move(board, difficulty):
    bot = AIPlayer(2)
    settings = DIFFICULTY_SETTINGS.get(difficulty, DIFFICULTY_SETTINGS["medium"])
    valid_cols = bot.get_valid_columns(board)

    if random.random() < settings.get("random_move_chance", 0):
        return int(random.choice(valid_cols))

    if difficulty == "random":
        depth = random.randint(*settings["depth_range"])
    else:
        depth = settings["depth"]

    return bot.get_alpha_beta_move(board, depth_limit=depth)


def fresh_board():
    return np.zeros(BOARD_SHAPE, dtype=int)


def get_board():
    return np.array(session["board"], dtype=int)


def save_board(board):
    session["board"] = board.tolist()


def finish_game(board, winner_text):
    save_board(board)
    session["winner"] = winner_text
    return redirect(url_for("game_page"))


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/choose_mode", methods=["POST"])
def choose_mode():
    session["mode"] = request.form.get("game_mode", "human_vs_ai")
    if session["mode"] == "human_vs_ai":
        return redirect(url_for("difficulty_page"))
    session["difficulty"] = "medium"
    return redirect(url_for("init_board"))


@app.route("/difficulty")
def difficulty_page():
    return render_template("difficulty.html")


@app.route("/choose_difficulty", methods=["POST"])
def choose_difficulty():
    session["difficulty"] = request.form.get("difficulty_level", "medium")
    return redirect(url_for("init_board"))


@app.route("/init_board")
def init_board():
    session["board"] = fresh_board().tolist()
    session["winner"] = None
    session["turn"] = 1
    return redirect(url_for("game_page"))


@app.route("/game")
def game_page():
    if "board" not in session:
        return redirect(url_for("home"))

    turn = session.get("turn", 1)
    winner = session.get("winner")
    mode = session.get("mode", "human_vs_ai")
    if winner:
        current_player = winner
    elif mode == "human_vs_human":
        current_player = f"Player {turn} Turn"
    elif turn == 1:
        current_player = "Your Turn"
    else:
        current_player = "Computer Turn"

    return render_template(
        "index.html",
        board=session["board"],
        mode=mode,
        difficulty=session.get("difficulty", "medium"),
        turn=turn,
        winner=winner,
        current_player=current_player,
    )


@app.route("/move/<int:col>", methods=["POST"])
def make_move(col):
    if "board" not in session or session.get("winner"):
        return redirect(url_for("game_page"))

    board = get_board()
    current_player = int(session.get("turn", 1))
    game_utils = AIPlayer(player_number=current_player)
    valid_cols = game_utils.get_valid_columns(board)

    if col not in valid_cols:
        return redirect(url_for("game_page"))

    board = game_utils.put_piece_board(board, col, current_player)

    if game_utils.check_win(board, current_player):
        return finish_game(board, f"Player {current_player} wins")

    if not game_utils.get_valid_columns(board):
        return finish_game(board, "Draw")

    mode = session.get("mode", "human_vs_ai")
    if mode == "human_vs_human":
        session["turn"] = 2 if current_player == 1 else 1
        save_board(board)
        return redirect(url_for("game_page"))

    bot_player = 2
    if mode == "human_vs_random":
        bot = RandomPlayer(bot_player)
        bot_move = bot.get_move(board)
    else:
        bot_move = choose_ai_move(board, session.get("difficulty", "medium"))

    board = game_utils.put_piece_board(board, bot_move, bot_player)

    if game_utils.check_win(board, bot_player):
        return finish_game(board, "Computer wins")

    if not game_utils.get_valid_columns(board):
        return finish_game(board, "Draw")

    session["turn"] = 1
    save_board(board)
    return redirect(url_for("game_page"))


@app.route("/reset")
def reset():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
