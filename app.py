import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import streamlit as st
from utils.data_processor import load_and_clean_movies, build_genre_matrix
from models.recommender import score_movies
from utils.tmdb_cache import load_cache, get_tmdb
from config import MOODS

st.set_page_config(
    page_title="Movie Mood Picker",
    page_icon="🎬",
    layout="wide"
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
  .stButton > button {
    border-radius: 12px !important;
    font-size: 13px !important;
    padding: 10px 8px !important;
    white-space: normal !important;
    height: auto !important;
    width: 100% !important;
  }
  .movie-title {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-color);
    margin-top: 6px;
    line-height: 1.3;
  }
  .movie-meta {
    font-size: 11px;
    color: gray;
    margin-top: 2px;
  }
  .match-badge {
    display: inline-block;
    background: #E1F5EE;
    color: #085041;
    border-radius: 8px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 500;
    margin-top: 4px;
  }
</style>
""", unsafe_allow_html=True)


# ── Load data (cached so it only runs once) ──────────────────
@st.cache_data
def load_data():
    df = load_and_clean_movies()
    df, matrix, genre_cols = build_genre_matrix(df)
    return df, matrix, genre_cols

@st.cache_resource
def get_cache():
    return load_cache()

df, matrix, genre_cols = load_data()
tmdb_cache = get_cache()


# ── Sidebar ──────────────────────────────────────────────────
st.sidebar.title("🎬 Filters")
min_year = st.sidebar.slider("Oldest movie year", 1970, 2020, 1990)
top_n    = st.sidebar.selectbox("How many picks?", [5, 8, 10], index=0)

st.sidebar.markdown("---")

# Surprise Me button
if st.sidebar.button("🎲 Surprise me!"):
    import random
    st.session_state.selected_mood = random.choice(list(MOODS.keys()))

st.sidebar.markdown("---")
st.sidebar.caption("Data: MovieLens · Enriched by TMDB")
st.sidebar.caption("Built with Python + Streamlit")


# ── Header ───────────────────────────────────────────────────
st.title("🎬 What do you feel like watching?")
st.caption("Pick your mood — get movies matched to how you feel *right now*.")
st.markdown("---")


# ── Mood selector grid (8 moods in 4 columns) ────────────────
mood_names = list(MOODS.keys())

mood_emojis = {
    "Anxious / Need comfort":    "🤗",
    "Bored / Need excitement":   "⚡",
    "Sad / Need to cry it out":  "💧",
    "Hyped / Party mode":        "🎉",
    "Curious / Want to learn":   "💡",
    "Scared / Want a scare":     "👻",
    "Romantic / Date night":     "❤️",
    "Nostalgic / Throwback":     "⏰",
}

if "selected_mood" not in st.session_state:
    st.session_state.selected_mood = None

cols = st.columns(4)
for i, mood in enumerate(mood_names):
    with cols[i % 4]:
        emoji = mood_emojis.get(mood, "🎬")
        label = f"{emoji} {mood}"
        if st.button(label, key=f"mood_{i}"):
            st.session_state.selected_mood = mood


# ── Results ──────────────────────────────────────────────────
if st.session_state.selected_mood:
    mood = st.session_state.selected_mood
    emoji = mood_emojis.get(mood, "🎬")

    st.markdown("---")
    st.markdown(f"### {emoji} Picks for: **{mood}**")

    with st.spinner("Finding your movies..."):
        results = score_movies(
            df, matrix, genre_cols, mood,
            top_n=top_n, min_year=min_year
        )

    if results.empty:
        st.warning("No movies found. Try adjusting the year filter in the sidebar.")
    else:
        num_cols = min(len(results), 5)
        res_cols = st.columns(num_cols)

        for i, (_, row) in enumerate(results.iterrows()):
            with res_cols[i % num_cols]:
                year_str = f"({int(row['year'])})" if row["year"] == row["year"] else ""

                # Use cache ONLY — no live API calls during app use
                cache_key = f"{row['clean_title']}_{int(row['year']) if row['year']==row['year'] else 'unknown'}"
                tmdb = tmdb_cache.get(cache_key, {})

                # Poster
                if tmdb.get("poster_url"):
                    st.image(tmdb["poster_url"], width=180)
                else:
                    st.markdown("🎬", help="Poster not available")

                # Title + metadata
                st.markdown(
                    f"<div class='movie-title'>{row['clean_title']} {year_str}</div>",
                    unsafe_allow_html=True
                )
                st.markdown(
                    f"<div class='movie-meta'>⭐ {row['avg_rating']:.1f}/5 &nbsp;·&nbsp; "
                    f"{int(row['rating_count']):,} ratings</div>",
                    unsafe_allow_html=True
                )
                st.markdown(
                    f"<div class='match-badge'>✓ {row['match_pct']}% match</div>",
                    unsafe_allow_html=True
                )

                # Plot overview (expandable)
                if tmdb.get("overview"):
                    with st.expander("📖 Plot"):
                        st.write(tmdb["overview"])

        # Share section
        st.markdown("---")
        share_lines = [f"My {mood} movie picks:"]
        for i, (_, row) in enumerate(results.iterrows(), 1):
            yr = f"({int(row['year'])})" if row["year"] == row["year"] else ""
            share_lines.append(f"{i}. {row['clean_title']} {yr}")
        share_lines.append("\n🎬 Made with Movie Mood Picker")
        st.text_area("📋 Copy & share your picks", "\n".join(share_lines), height=160)

else:
    # Empty state
    st.markdown("### 👆 Pick a mood above to get started")
    st.markdown("""
    **How it works:**
    - Your mood maps to a weighted genre preference
    - Cosine similarity scores 2,269 movies against your mood
    - Results ranked by match score + rating quality
    - TMDB adds posters and plot overviews
    """)