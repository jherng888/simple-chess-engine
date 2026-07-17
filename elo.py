# elo.py
def calculate_elo_change(player_rating, opponent_rating, score, k=32):
    """score: 1 = win, 0.5 = draw, 0 = loss. Returns the point change (can be negative)."""
    expected = 1 / (1 + 10 ** ((opponent_rating - player_rating) / 400))
    return round(k * (score - expected))