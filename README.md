# Simple Chess Engine

## Video Demo
https://youtu.be/2Af5drBRhDY

## Description
This is a simple chess engine that users can play with. The website has account feature where users can log in and save their own ratings.
Leaderboard page is also included so they can compare themselves with other users in the database. The highlight, which is the chess engine, features personalities such as noobas, berserker, professor. They are bots that have their own personality and playing style. To be specific, their so-called personality comes from the difference in weight for their evaluation profiles, for instance,attacking player like berserker has more mobility weight while professor has  balanced weight for all profiles (material, position, mobility, king safety).

I like to play chess since I was young, so making a chess bot is a dream come true. Although the bots are still making mistakes and dumb moves sometimes, it is already considered as an achievement for me since I realised my goal of making a chess bot. By using the knowledge I gained during the CS50 lectures, I am able to make a chess engine in a website with backends and simple UI, with the help of my AI partner. Below are  detailed explanations, limitations and techniques used to make this chess bot.
    

## Features
- Custom chess engine: minimax search with alpha-beta pruning and move ordering
- Evaluation function combining material, positional (piece-square tables), mobility, and king safety factors
- Six selectable bot personalities (Noobas, Berserker, Wall, Hoarder, Professor, ICBM) driven by different evaluation weight profiles
- Custom bot builder — choose your own search depth and evaluation weights
- Move explanations — bot explains its reasoning in plain English after each move
- User accounts, Elo rating system, leaderboard, and game history
- Web interface with drag-and-drop board (chessboard.js + chess.js)

## Technical Split (Attribution)
python-chess provides board representation, legal move generation, and rules
enforcement (castling, en passant, check/checkmate/stalemate detection).
The search algorithm (minimax with alpha-beta pruning), evaluation function,
personality weight system, move-explanation layer, Elo rating logic, and
web application are my own work.

## AI Tool Usage
Used Claude AI for architecture planning and
design feedback throughout development.
Used Github Copilot for debugging guidance

## Known Limitations
- King safety heuristic is simplified (rewards any king move off the
  starting square and castling) — can occasionally lead to
  suboptimal king moves in the eval.
- Search depth (3-5 ply) means the bot cannot see forced checkmates beyond
  its search horizon, an inherent limitation of fixed-depth search shared
  by all engines, just at a much smaller scale than professional engines.
- There are four evaluation profiles (material, position, mobility, king_safety)
  for the bots only, not to mention the each of the profiles has flaws, so if 
  the bots were to be upgraded, the profiles need to be modified fundamentally. 


## How to Run
1. `pip install -r requirements.txt`
2. `python init_db.py` (creates the database)
3. `python app.py` or `flask run`/`python -m flask --app app run`
4. Visit `http://127.0.0.1:5000`
