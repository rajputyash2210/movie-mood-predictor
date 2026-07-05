import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from config import MOODS

# --- rest of your recommender.py continues below ---

def build_mood_vector(mood_name: str,
                       genre_cols: list) -> np.ndarray:
    """Convert mood config into a genre weight vector."""
    mood   = MOODS[mood_name]
    vector = np.zeros(len(genre_cols))
    for i, col in enumerate(genre_cols):
        genre = col.replace("g_", "")
        if genre in mood["genres"]:
            vector[i] = 2.0        # strong positive
        elif genre in mood.get("avoid", []):
            vector[i] = -1.0       # penalty
    return vector.reshape(1, -1)

def score_movies(df: pd.DataFrame,
                  genre_matrix: np.ndarray,
                  genre_cols: list,
                  mood_name: str,
                  top_n: int = 5,
                  min_year: int = 1990,
                  language_pref: str = "any") -> pd.DataFrame:
    """Score and rank movies for a given mood."""
    mood_vec   = build_mood_vector(mood_name, genre_cols)
    genre_only = genre_matrix.copy()
    # Zero out avoid-genre columns
    mood_cfg   = MOODS[mood_name]
    for i, col in enumerate(genre_cols):
        if col.replace("g_","") in mood_cfg.get("avoid",[]):
            genre_only[:, i] = 0

    scores = cosine_similarity(genre_only, mood_vec).flatten()

    # Composite score: similarity + rating bonus + popularity
    norm_rating = (df["avg_rating"] - 1) / 4
    norm_count  = np.log1p(df["rating_count"]) /                   np.log1p(df["rating_count"].max())
    composite   = (scores * 0.6 +
                   norm_rating * 0.25 +
                   norm_count  * 0.15)

    df = df.copy()
    df["mood_score"]  = scores
    df["final_score"] = composite

    # Apply year filter
    mask = df["year"].fillna(0) >= min_year
    df   = df[mask]

    top = df.nlargest(top_n, "final_score").copy()
    top["match_pct"] = (top["final_score"] * 100).round()
    top["reason"]    = top.apply(
        lambda r: _make_reason(r, mood_cfg), axis=1)
    return top

def _make_reason(row, mood_cfg) -> str:
    """Generate a human-readable match reason."""
    matched = [g for g in row["genre_list"]
               if g in mood_cfg["genres"]]
    rating  = round(row["avg_rating"], 1)
    count   = int(row["rating_count"])
    parts   = []
    if matched:
        parts.append(f"Strong {' + '.join(matched[:2])} match")
    parts.append(f"Rated {rating}/5 by {count:,} viewers")
    return " · ".join(parts)