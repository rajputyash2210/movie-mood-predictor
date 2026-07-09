"""
Run this ONCE to pre-fetch TMDB posters and overviews.
After it finishes, delete or ignore this file — you won't need it again.

Usage:
    python run_prefetch.py
"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from utils.data_processor import load_and_clean_movies, build_genre_matrix
from utils.tmdb_cache import bulk_prefetch

print("Loading movie dataset...")
df = load_and_clean_movies()
df, matrix, genre_cols = build_genre_matrix(df)

print(f"Starting TMDB prefetch for top 500 movies...\n")
bulk_prefetch(df, top_n=500)