import pandas as pd

movies  = pd.read_csv("data/movies.csv")
ratings = pd.read_csv("data/ratings.csv")
tags    = pd.read_csv("data/tags.csv")

print(f"Movies:  {len(movies):,}")
print(f"Ratings: {len(ratings):,}")
print(f"Tags:    {len(tags):,}")
print("Sample:")
print(movies.head(5))

# Expected output:
# Movies:  9,742
# Ratings: 100,836
# Tags:    3,683