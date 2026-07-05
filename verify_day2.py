import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from utils.data_processor import load_and_clean_movies, build_genre_matrix
from models.recommender import score_movies
from config import MOODS

print("=== Day 2 Verification ===\n")

df = load_and_clean_movies()
df, matrix, genre_cols = build_genre_matrix(df)

passed = 0
failed = []

for mood in MOODS.keys():
    try:
        results = score_movies(df, matrix, genre_cols, mood, top_n=5)
        if not results.empty:
            passed += 1
            top = results.iloc[0]
            yr  = int(top['year']) if top['year'] == top['year'] else 'N/A'
            print(f"  PASS  {mood}")
            print(f"    -> {top['clean_title']} ({yr})  {top['match_pct']}% match")
            print(f"       {top['reason']}")
        else:
            print(f"  SKIP  {mood}  (no results — check genre names in config)")
            failed.append(mood)
    except Exception as e:
        print(f"  FAIL  {mood}")
        print(f"    Error: {e}")
        failed.append(mood)
    print()

print(f"Result: {passed}/8 moods working")

if passed == 8:
    print("Day 2 complete! Ready for Day 3.")
elif passed >= 6:
    print("Almost there — check the SKIP moods above.")
else:
    print("Something needs fixing — paste the output above in chat.")