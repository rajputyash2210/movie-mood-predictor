# Movie Mood Predictor 🎬

> Pick how you feel. Get 5 movies matched to your mood right now.

**Status:** In progress — Day 6/7 complete

## What it does
- User selects 1 of 8 moods (Anxious, Bored, Sad, Hyped, Curious, Scared, Romantic, Nostalgic)
- Mood converts to a weighted genre vector
- Cosine similarity scores 2,269 movies from MovieLens dataset
- Results boosted by average rating and popularity
- TMDB API adds movie posters and plot overviews

## Progress
- [x] Day 1 — Project setup, VS Code environment, packages
- [x] Day 2 — Data processor, genre matrix, cosine similarity recommender
- [x] Day 3 — TMDB API integration with local JSON cache (300 movies)
- [x] Day 4 — Streamlit app UI
- [ ] Day 5 — Polish, filters, deploy

## Tech stack
- **Data:** MovieLens ml-latest-small (100K ratings)
- **Model:** Content-based filtering with cosine similarity (scikit-learn)
- **Enrichment:** TMDB API with local JSON cache
- **UI:** Streamlit (coming Day 4)
- **Deployment:** Streamlit Cloud (coming Day 6)

## Run locally

```bash
git clone https://github.com/YOUR_USERNAME/movie-mood-predictor
cd movie-mood-predictor
pip install -r requirements.txt

# Add your TMDB key
echo "TMDB_API_KEY=your_key_here" > .env

# Download MovieLens dataset from grouplens.org/datasets/movielens/latest/
# Unzip and place CSV files in data/ folder

python verify_day2.py
```

## Dataset
Download from [grouplens.org/datasets/movielens/latest](https://grouplens.org/datasets/movielens/latest/) — use `ml-latest-small.zip`