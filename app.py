from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

board = [" "] * 9

WINS = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]

def check_winner(b, player):
    for combo in WINS:
        if b[combo[0]] == b[combo[1]] == b[combo[2]] == player:
            return combo
    return None

def is_full(b):
    return " " not in b

# ── Pure Minimax (No Alpha-Beta) ──────────────────────────────────────────────
def minimax_pure(b, depth, is_maximizing, counter):
    counter["nodes"] += 1
    if check_winner(b, "O"): return 10 - depth
    if check_winner(b, "X"): return depth - 10
    if is_full(b): return 0

    if is_maximizing:
        best = -1000
        for i in range(9):
            if b[i] == " ":
                b[i] = "O"
                best = max(best, minimax_pure(b, depth+1, False, counter))
                b[i] = " "
        return best
    else:
        best = 1000
        for i in range(9):
            if b[i] == " ":
                b[i] = "X"
                best = min(best, minimax_pure(b, depth+1, True, counter))
                b[i] = " "
        return best

# ── Alpha-Beta Minimax ─────────────────────────────────────────────────────────
def minimax_ab(b, depth, alpha, beta, is_maximizing, counter):
    counter["nodes"] += 1
    if check_winner(b, "O"): return 10 - depth
    if check_winner(b, "X"): return depth - 10
    if is_full(b): return 0

    if is_maximizing:
        best = -1000
        for i in range(9):
            if b[i] == " ":
                b[i] = "O"
                score = minimax_ab(b, depth+1, alpha, beta, False, counter)
                b[i] = " "
                best = max(best, score)
                alpha = max(alpha, best)
                if beta <= alpha:
                    counter["prune_triggers"] += 1
                    break
        return best
    else:
        best = 1000
        for i in range(9):
            if b[i] == " ":
                b[i] = "X"
                score = minimax_ab(b, depth+1, alpha, beta, True, counter)
                b[i] = " "
                best = min(best, score)
                beta = min(beta, best)
                if beta <= alpha:
                    counter["prune_triggers"] += 1
                    break
        return best

def ai_move():
    # 1) Pure Minimax — node count only (for comparison with Alpha-Beta)
    pure_counter = {"nodes": 0}
    for i in range(9):
        if board[i] == " ":
            board[i] = "O"
            minimax_pure(board, 0, False, pure_counter)
            board[i] = " "

    # 2) Alpha-Beta Minimax — find the actual best move
    ab_counter = {"nodes": 0, "prune_triggers": 0}
    best_score = -1000
    best_i = -1
    for i in range(9):
        if board[i] == " ":
            if best_i == -1:
                best_i = i
            board[i] = "O"
            score = minimax_ab(board, 0, -1000, 1000, False, ab_counter)
            board[i] = " "
            if score > best_score:
                best_score = score
                best_i = i

    total_possible = pure_counter["nodes"]
    ab_nodes = ab_counter["nodes"]
    prune_triggers = ab_counter["prune_triggers"]
    # nodes_skipped = pure minimax - alpha-beta difference (academically correct)
    nodes_skipped = total_possible - ab_nodes

    if total_possible > 0:
        efficiency = round((nodes_skipped / total_possible) * 100)
    else:
        efficiency = 0

    stats = {
        "minimax_nodes": total_possible,
        "alpha_beta_nodes": ab_nodes,
        "prune_triggers": prune_triggers,
        "nodes_skipped": max(nodes_skipped, 0),
        "efficiency": max(efficiency, 0)
    }

    return best_i, stats

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/move", methods=["POST"])
def move():
    global board
    data = request.get_json()
    if not data or "index" not in data:
        return jsonify({"error": "Missing data"}), 400
    i = data["index"]
    if not isinstance(i, int) or i < 0 or i > 8:
        return jsonify({"error": "Invalid index"}), 400
    if board[i] != " ":
        return jsonify({"error": "Invalid move"}), 400

    board[i] = "X"

    winner_combo = check_winner(board, "X")
    if winner_combo:
        return jsonify({"board": board, "status": "You won! 🎉",
                        "winner_combo": winner_combo,
                        "stats": {"minimax_nodes":0,"alpha_beta_nodes":0,"prune_triggers":0,"nodes_skipped":0,"efficiency":0}})
    if is_full(board):
        return jsonify({"board": board, "status": "Draw! 🤝",
                        "stats": {"minimax_nodes":0,"alpha_beta_nodes":0,"prune_triggers":0,"nodes_skipped":0,"efficiency":0}})

    ai_i, stats = ai_move()
    board[ai_i] = "O"

    winner_combo = check_winner(board, "O")
    if winner_combo:
        return jsonify({"board": board, "status": "AI wins! 🤖",
                        "ai_move": ai_i, "winner_combo": winner_combo, "stats": stats})
    if is_full(board):
        return jsonify({"board": board, "status": "Draw! 🤝",
                        "ai_move": ai_i, "stats": stats})

    return jsonify({"board": board, "status": "Your turn",
                    "ai_move": ai_i, "stats": stats})

@app.route("/restart", methods=["POST"])
def restart():
    global board
    board = [" "] * 9
    empty_stats = {"minimax_nodes":0,"alpha_beta_nodes":0,"prune_triggers":0,"nodes_skipped":0,"efficiency":0}
    return jsonify({"board": board, "status": "Your turn", "stats": empty_stats})

if __name__ == "__main__":
    app.run(debug=True)