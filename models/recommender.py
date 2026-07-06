import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from config import MOODS


def build_mood_vector(mood_name: str, genre_cols: list) -> np.ndarray:
    mood   = MOODS[mood_name]
    vector = np.zeros(len(genre_cols))
    for i, col in enumerate(genre_cols):
        genre = col[2:].replace("_", " ")
        if genre in mood["genres"]:
            vector[i] = 2.0
        elif genre in mood.get("avoid", []):
            vector[i] = -1.0
    return vector.reshape(1, -1)


def score_movies(
    df: pd.DataFrame,
    genre_matrix: np.ndarray,
    genre_cols: list,
    mood_name: str,
    top_n: int = 5,
    min_year: int = 1980,
) -> pd.DataFrame:

    mood_cfg = MOODS[mood_name]
    mood_vec = build_mood_vector(mood_name, genre_cols)

    mat = genre_matrix.copy()
    for i, col in enumerate(genre_cols):
        genre = col[2:].replace("_", " ")
        if genre in mood_cfg.get("avoid", []):
            mat[:, i] = 0

    sim_scores  = cosine_similarity(mat, mood_vec).flatten()
    norm_rating = ((df["avg_rating"] - 1) / 4).clip(0, 1).values
    max_log     = np.log1p(df["rating_count"].max())
    norm_count  = (np.log1p(df["rating_count"]) / max_log).values if max_log > 0 else np.zeros(len(df))

    composite = sim_scores * 0.60 + norm_rating * 0.25 + norm_count * 0.15

    out = df.copy()
    out["mood_score"]  = sim_scores
    out["final_score"] = composite
    out = out[out["year"].fillna(0) >= min_year]
    out = out[out["mood_score"] > 0]
    out = out.nlargest(top_n, "final_score").reset_index(drop=True)

    # Build columns as plain Python lists — avoids pandas DataFrame assignment bug
    reasons    = []
    match_pcts = []

    for idx in range(len(out)):
        row = out.iloc[idx]
        matched = [g for g in row["genre_list"] if g in mood_cfg["genres"]]
        rating  = round(float(row["avg_rating"]), 1)
        count   = int(row["rating_count"])
        parts   = []
        if matched:
            parts.append(f"Strong {' + '.join(matched[:2])} match")
        parts.append(f"Rated {rating}/5 by {count:,} viewers")
        tag_text   = str(row.get("tag_text", "")).lower()
        matched_kw = [kw for kw in mood_cfg.get("keywords", []) if kw in tag_text]
        if matched_kw:
            parts.append(f"Tagged: {matched_kw[0]}")
        reasons.append(" · ".join(parts))
        match_pcts.append(int(min(100, round(float(row["final_score"]) * 100))))

    out = out.copy()
    out["reason"]    = reasons
    out["match_pct"] = match_pcts
    return out