# Tic-Tac-Toe AI 🎮

A web-based Tic-Tac-Toe game featuring an unbeatable AI powered by the **Minimax algorithm** with **Alpha-Beta Pruning** optimization.

The app includes a real-time statistics panel that compares pure Minimax vs Alpha-Beta Pruning on every move — making the efficiency gain visually observable.

---

## Features

- ♟️ Unbeatable AI using Minimax + Alpha-Beta Pruning
- 📊 Real-time statistics panel (node counts, prune triggers, efficiency gain)
- 🏆 Winner highlight animation
- 🔄 Score tracking across games
- 📱 Responsive design

---

## How It Works

The AI runs **two separate algorithms** on every move:

| Algorithm | Purpose |
|---|---|
| `minimax_pure()` | Counts total nodes without pruning (for comparison) |
| `minimax_ab()` | Finds the optimal move using Alpha-Beta Pruning |

The difference between the two node counts is displayed as the **efficiency gain** — typically **90%+ on early moves**.

---

## Tech Stack

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS, JavaScript

---

## Setup & Run

```bash
# Install dependencies
pip install flask

# Run the app
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

---

## Course

Principals of Artificial Intelligence — Applied Programming Project
