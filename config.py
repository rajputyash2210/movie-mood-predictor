import os
from dotenv import load_dotenv

load_dotenv()

TMDB_API_KEY = os.getenv("TMDB_API_KEY")
TMDB_BASE    = "https://api.themoviedb.org/3"
TMDB_IMG     = "https://image.tmdb.org/t/p/w300"

DATA_DIR     = "data/"
MOVIES_PATH  = "data/movies.csv"
RATINGS_PATH = "data/ratings.csv"
TAGS_PATH    = "data/tags.csv"

# 8 mood dimensions — core of the whole project
MOODS = {
    "Anxious / Need comfort": {
        "genres": ["Animation", "Family", "Comedy"],
        "keywords": ["heartwarming", "feel-good", "cozy"],
        "avoid":    ["Horror", "Thriller"],
        "color":    "#E6F1FB",
        "icon":     "ti-heart"
    },
    "Bored / Need excitement": {
        "genres": ["Action", "Adventure", "Science Fiction"],
        "keywords": ["adrenaline", "fast-paced", "epic"],
        "avoid":    ["Documentary", "Romance"],
        "color":    "#FAEEDA",
        "icon":     "ti-bolt"
    },
    "Sad / Need to cry it out": {
        "genres": ["Drama", "Romance"],
        "keywords": ["emotional", "tearjerker", "moving"],
        "avoid":    ["Comedy", "Action"],
        "color":    "#E6F1FB",
        "icon":     "ti-droplet"
    },
    "Hyped / Party mode": {
        "genres": ["Comedy", "Music", "Action"],
        "keywords": ["fun", "energetic", "upbeat"],
        "avoid":    ["Horror", "Drama"],
        "color":    "#FBEAF0",
        "icon":     "ti-confetti"
    },
    "Curious / Want to learn": {
        "genres": ["Documentary", "History", "Science Fiction"],
        "keywords": ["thought-provoking", "mind-bending", "intelligent"],
        "avoid":    ["Horror", "Comedy"],
        "color":    "#E1F5EE",
        "icon":     "ti-bulb"
    },
    "Scared / Want a scare": {
        "genres": ["Horror", "Thriller", "Mystery"],
        "keywords": ["scary", "suspenseful", "dark"],
        "avoid":    ["Comedy", "Animation"],
        "color":    "#FCEBEB",
        "icon":     "ti-ghost"
    },
    "Romantic / Date night": {
        "genres": ["Romance", "Drama", "Comedy"],
        "keywords": ["romantic", "love", "chemistry"],
        "avoid":    ["Horror", "War"],
        "color":    "#FBEAF0",
        "icon":     "ti-heart"
    },
    "Nostalgic / Throwback": {
        "genres": ["Family", "Animation", "Adventure"],
        "keywords": ["classic", "childhood", "timeless"],
        "avoid":    ["Horror"],
        "color":    "#EEEDFE",
        "icon":     "ti-clock"
    }
}