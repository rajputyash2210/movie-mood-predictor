from utils.data_processor import load_and_clean_movies, build_genre_matrix
from models.recommender import score_movies
from config import MOODS

df, matrix, genre_cols = build_genre_matrix(load_and_clean_movies())

# Test 3 moods
for mood in ["Anxious / Need comfort",
              "Scared / Want a scare",
              "Curious / Want to learn"]:
    results = score_movies(df, matrix, genre_cols, mood)
    print(f"--- {mood} ---")
    for _, row in results.iterrows():
        print(f"  {row['clean_title']} ({int(row['year'])}) - {row['match_pct']}%")
        print(f"    {row['reason']}")