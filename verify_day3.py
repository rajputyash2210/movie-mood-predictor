import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import json
from utils.data_processor import load_and_clean_movies, build_genre_matrix
from utils.tmdb_cache import get_tmdb, load_cache

print("=== Day 3 Verification ===\n")

# Check 1 — cache file exists
cache_path = "data/tmdb_cache.json"
if not os.path.exists(cache_path):
    print("FAIL  Cache file not found. Run: python run_prefetch.py first")
    sys.exit(1)

cache = load_cache()
print(f"PASS  Cache loaded — {len(cache)} movies cached")

# Check 2 — spot check 5 well-known movies
df = load_and_clean_movies()
df, matrix, genre_cols = build_genre_matrix(df)

test_movies = df.nlargest(5, "rating_count")[["clean_title", "year"]].values
print(f"\nSpot checking 5 most-rated movies:\n")

hits = 0
for title, year in test_movies:
    data = get_tmdb(title, year, cache)
    has_poster   = bool(data.get("poster_url"))
    has_overview = bool(data.get("overview"))
    status = "PASS" if has_poster else "NO POSTER"
    hits  += 1 if has_poster else 0
    print(f"  {status}  {title} ({int(year) if year==year else 'N/A'})")
    if has_overview:
        print(f"         {data['overview'][:80]}...")
    print()

print(f"{hits}/5 movies have posters")
if hits >= 3:
    print("Day 3 complete! Ready to build the Streamlit app (Day 4).")
else:
    print("Low poster count — check your TMDB_API_KEY in .env file.")