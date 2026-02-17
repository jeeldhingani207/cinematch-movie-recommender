import streamlit as st
import pickle
import pandas as pd
import requests
import time

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CineMatch",
    page_icon="🎬",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
body {
    background-color: #0E1117;
}
h1 {
    text-align: center;
    color: #E50914;
    font-size: 55px;
}
.section-title {
    font-size: 28px;
    margin-top: 20px;
}
.movie-title {
    font-size: 16px;
    font-weight: bold;
    text-align:center;
}
.footer {
    text-align:center;
    font-size:14px;
    opacity:0.6;
}
.stButton>button {
    background-color: #E50914;
    color: white;
    border-radius: 8px;
    height: 3em;
    font-size: 18px;
}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
recommendations = pickle.load(open('recommendations.pkl', 'rb'))


API_KEY = "aea209e5d9d495493c8b30d9a8112587"  # 🔴 Replace this

# ---------------- TMDB FUNCTIONS ----------------
def fetch_movie_details(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
    return requests.get(url).json()

def fetch_poster(movie_id):
    data = fetch_movie_details(movie_id)
    poster_path = data.get("poster_path")
    if poster_path:
        return "https://image.tmdb.org/t/p/w500/" + poster_path
    return "https://via.placeholder.com/500x750?text=No+Image"

def fetch_trending():
    url = f"https://api.themoviedb.org/3/trending/movie/week?api_key={API_KEY}"
    data = requests.get(url).json()
    results = data.get("results", [])[:5]
    posters = []
    titles = []
    for movie in results:
        poster_path = movie.get("poster_path")
        if poster_path:
            posters.append("https://image.tmdb.org/t/p/w500/" + poster_path)
        else:
            posters.append("https://via.placeholder.com/500x750?text=No+Image")
        titles.append(movie.get("title"))
    return titles, posters

# ---------------- RECOMMEND FUNCTION ----------------
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    recommended_indices = recommendations[movie_index]

    recommended_movies = []
    recommended_posters = []

    for idx in recommended_indices:
        movie_id = movies.iloc[idx]['movie_id']
        recommended_movies.append(movies.iloc[idx]['title'])
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_posters

# ---------------- HEADER ----------------
st.markdown("<h1>🎬 CineMatch</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; font-size:20px;'>AI Powered Movie Recommendation Engine</p>", unsafe_allow_html=True)
st.markdown("---")

# ---------------- TRENDING SECTION ----------------
st.markdown("<div class='section-title'>🔥 Trending This Week</div>", unsafe_allow_html=True)

trend_titles, trend_posters = fetch_trending()
trend_cols = st.columns(5)

for i in range(5):
    with trend_cols[i]:
        st.image(trend_posters[i])
        st.markdown(f"<div class='movie-title'>{trend_titles[i]}</div>", unsafe_allow_html=True)

st.markdown("---")

# ---------------- SELECT MOVIE ----------------
st.markdown("<div class='section-title'>🎯 Get Personalized Recommendations</div>", unsafe_allow_html=True)

selected_movie = st.selectbox(
    "Choose a Movie You Like",
    movies['title'].values
)

# ---------------- BUTTON ----------------
if st.button("✨ Recommend Movies"):

    # Animated Loader
    progress_bar = st.progress(0)
    for percent_complete in range(100):
        time.sleep(0.01)
        progress_bar.progress(percent_complete + 1)

    names, posters = recommend(selected_movie)

    st.markdown("## 🍿 Recommended For You")
    rec_cols = st.columns(5)

    for i in range(5):
        with rec_cols[i]:
            st.image(posters[i])
            st.markdown(f"<div class='movie-title'>{names[i]}</div>", unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.markdown("---")
st.markdown("<div class='footer'>Built by JeelDhingani | ML Project</div>", unsafe_allow_html=True)
