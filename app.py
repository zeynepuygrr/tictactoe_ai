from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# --- OYUN MANTIĞI ---
board = [" "] * 9
current_player = "X"
stats = {"minimax_nodes": 0, "alpha_beta_nodes": 0, "alpha_cuts": 0, "beta_cuts": 0, "nodes_skipped": 0, "efficiency": 0}

def check_winner(b, player):
    wins = [
        [0,1,2],[3,4,5],[6,7,8],
        [0,3,6],[1,4,7],[2,5,8],
        [0,4,8],[2,4,6]
    ]
    return any(b[i]==b[j]==b[k]==player for i,j,k in wins)

def is_full(b):
    return " " not in b

# --- MİNİMAX + ALPHA-BETA PRUNING ---
def minimax(b, depth, alpha, beta, is_maximizing):
    stats["minimax_nodes"] += 1
    if check_winner(b, "O"): return 1
    if check_winner(b, "X"): return -1
    if is_full(b): return 0

    if is_maximizing:
        best = -1000
        for i in range(9):
            if b[i] == " ":
                b[i] = "O"
                score = minimax(b, depth+1, alpha, beta, False)
                b[i] = " "
                best = max(best, score)
                alpha = max(alpha, best)
                if beta <= alpha:
                    stats["alpha_cuts"] += 1
                    stats["nodes_skipped"] += 1
                    break
                else:
                    stats["alpha_beta_nodes"] += 1
        return best
    else:
        best = 1000
        for i in range(9):
            if b[i] == " ":
                b[i] = "X"
                score = minimax(b, depth+1, alpha, beta, True)
                b[i] = " "
                best = min(best, score)
                beta = min(beta, best)
                if beta <= alpha:
                    stats["beta_cuts"] += 1
                    stats["nodes_skipped"] += 1
                    break
                else:
                    stats["alpha_beta_nodes"] += 1
        return best

def ai_move():
    best_score = -1000
    best_i = -1
    for i in range(9):
        if board[i] == " ":
            if best_i == -1:
                best_i = i
            board[i] = "O"
            score = minimax(board, 0, -1000, 1000, False)
            board[i] = " "
            if score > best_score:
                best_score = score
                best_i = i
    return best_i

# --- FLASK ROUTES ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/move", methods=["POST"])
def move():
    global board, current_player, stats
    data = request.json
    i = data["index"]

    if board[i] != " " or current_player != "X":
        return jsonify({"error": "Geçersiz hamle"})

    board[i] = "X"
    if check_winner(board, "X"):
        return jsonify({"board": board, "status": "Kazandın! 🎉", "stats": stats})
    if is_full(board):
        return jsonify({"board": board, "status": "Berabere!", "stats": stats})

    stats = {"minimax_nodes": 0, "alpha_beta_nodes": 0, "alpha_cuts": 0, "beta_cuts": 0, "nodes_skipped": 0, "efficiency": 0}
    ai_i = ai_move()
    board[ai_i] = "O"

    total = stats["minimax_nodes"]
    skipped = stats["nodes_skipped"]
    if total + skipped > 0:
        stats["efficiency"] = round((skipped / (total + skipped)) * 100)

    if check_winner(board, "O"):
        return jsonify({"board": board, "status": "AI kazandı! 🤖", "ai_move": ai_i, "stats": stats})
    if is_full(board):
        return jsonify({"board": board, "status": "Berabere!", "ai_move": ai_i, "stats": stats})

    return jsonify({"board": board, "status": "Senin sıran", "ai_move": ai_i, "stats": stats})

@app.route("/restart", methods=["POST"])
def restart():
    global board, current_player, stats
    board = [" "] * 9
    current_player = "X"
    stats = {"minimax_nodes": 0, "alpha_beta_nodes": 0, "alpha_cuts": 0, "beta_cuts": 0, "nodes_skipped": 0, "efficiency": 0}
    return jsonify({"board": board, "status": "Senin sıran", "stats": stats})

if __name__ == "__main__":
    app.run(debug=True)