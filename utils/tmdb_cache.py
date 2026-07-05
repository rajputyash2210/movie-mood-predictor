import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE    = "https://api.themoviedb.org/3"
TMDB_IMG     = "https://image.tmdb.org/t/p/w300"
CACHE_FILE   = "data/tmdb_cache.json"


def load_cache() -> dict:
    """Load existing cache from disk. Returns empty dict if none exists."""
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_cache(cache: dict):
    """Save cache to disk."""
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)


def get_tmdb(title: str, year=None, cache: dict = None) -> dict:
    """
    Fetch poster + overview for one movie.
    Checks local cache first — only calls API if not cached.
    """
    if cache is None:
        cache = load_cache()

    # Cache key = title + year
    key = f"{title}_{int(year) if year == year and year else 'unknown'}"

    if key in cache:
        return cache[key]   # return cached result instantly

    if not TMDB_API_KEY or TMDB_API_KEY == "paste_your_actual_key_here":
        return {}           # no key set — skip silently

    params = {
        "api_key":  TMDB_API_KEY,
        "query":    title,
        "language": "en-US"
    }
    if year == year and year:       # check for NaN
        params["year"] = int(year)

    try:
        r = requests.get(
            f"{TMDB_BASE}/search/movie",
            params=params,
            timeout=5
        )
        r.raise_for_status()
        results = r.json().get("results", [])

        if not results:
            cache[key] = {}
            save_cache(cache)
            return {}

        m = results[0]
        result = {
            "overview":   m.get("overview", "")[:300],
            "poster_url": f"{TMDB_IMG}{m['poster_path']}"
                          if m.get("poster_path") else None,
            "popularity": round(m.get("popularity", 0), 1),
            "vote_avg":   m.get("vote_average", 0),
            "tmdb_id":    m.get("id")
        }
        cache[key] = result
        save_cache(cache)
        return result

    except Exception as e:
        print(f"  TMDB error for '{title}': {e}")
        cache[key] = {}
        save_cache(cache)
        return {}


def bulk_prefetch(df, top_n: int = 300):
    """
    Pre-fetch TMDB data for the most-rated movies.
    Run this ONCE — after that everything comes from cache.
    Takes about 3-5 minutes for 300 movies.
    """
    cache   = load_cache()
    top_df  = df.nlargest(top_n, "rating_count")
    total   = len(top_df)
    fetched = 0
    skipped = 0

    print(f"Pre-fetching TMDB data for top {total} movies...")
    print("This runs once and saves to data/tmdb_cache.json\n")

    for _, row in top_df.iterrows():
        year = row.get("year")
        key  = f"{row['clean_title']}_{int(year) if year == year and year else 'unknown'}"

        if key in cache:
            skipped += 1
            continue

        get_tmdb(row["clean_title"], year, cache)
        fetched += 1
        time.sleep(0.25)    # respect TMDB rate limit (40 req/10s)

        if fetched % 50 == 0:
            print(f"  {fetched}/{total - skipped} fetched...")

    save_cache(cache)
    print(f"\nDone! {fetched} fetched, {skipped} already cached.")
    print(f"Cache saved to data/tmdb_cache.json ({len(cache)} total entries)")