import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
import requests
# from config import TMDB_API_KEY, TMDB_BASE, TMDB_IMG

def load_and_clean_movies() -> pd.DataFrame:
    """Load MovieLens data, merge ratings, clean genres."""
    movies  = pd.read_csv("data/movies.csv")
    ratings = pd.read_csv("data/ratings.csv")
    tags    = pd.read_csv("data/tags.csv")

    # Compute rating stats per movie
    rating_stats = ratings.groupby("movieId").agg(
        avg_rating  = ("rating", "mean"),
        rating_count= ("rating", "count")
    ).reset_index()

    # Merge and filter low-count movies
    df = movies.merge(rating_stats, on="movieId", how="left")
    df = df[df["rating_count"] >= 10].copy()

    # Parse genres into list
    df["genre_list"] = df["genres"].apply(
        lambda x: x.split("|") if x != "(no genres listed)" else []
    )

    # Extract year from title
    df["year"] = df["title"].str.extract(
        r"\((\d{4})\)").astype("float")
    df["clean_title"] = df["title"].str.replace(
        r" \(\d{4}\)", "", regex=True)

    # Aggregate user tags per movie
    tag_agg = tags.groupby("movieId")["tag"].apply(
        lambda x: " ".join(x.str.lower())).reset_index()
    df = df.merge(tag_agg, on="movieId", how="left")
    df["tag"] = df["tag"].fillna("")

    df = df.reset_index(drop=True)
    print(f"Clean dataset: {len(df)} movies")
    return df

def build_genre_matrix(df: pd.DataFrame):
    """One-hot encode genres for cosine similarity."""
    all_genres = sorted(set(
        g for gl in df["genre_list"] for g in gl
    ))
    for genre in all_genres:
        df[f"g_{genre}"] = df["genre_list"].apply(
            lambda gl: 1 if genre in gl else 0)
    genre_cols = [f"g_{g}" for g in all_genres]
    matrix = df[genre_cols].values.astype("float32")
    print(f"Genre matrix shape: {matrix.shape}")
    return df, matrix, genre_cols

def fetch_tmdb_data(movie_title: str, year=None) -> dict:
    """Fetch poster, overview, popularity from TMDB."""
    params = {
        "api_key": TMDB_API_KEY,
        "query":   movie_title,
        "language":"en-US"
    }
    if year:
        params["year"] = int(year)
    try:
        r = requests.get(
            f"{TMDB_BASE}/search/movie",
            params=params, timeout=5
        )
        results = r.json().get("results", [])
        if not results:
            return {}
        m = results[0]
        return {
            "overview":   m.get("overview", ""),
            "poster_url": f"{TMDB_IMG}{m['poster_path']}"
                           if m.get("poster_path") else None,
            "popularity": m.get("popularity", 0),
            "tmdb_id":    m.get("id")
        }
    except:
        return {}