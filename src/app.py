from flask import Flask, render_template, request
import pandas as pd
from pymongo import MongoClient
from data_preprocessing import load_data
import calendar
import requests

app = Flask(__name__)

# --- Add your TMDB API Key here ---
TMDB_API_KEY = "c0d175e3281be9d9bba29cc945d1ec27"

# --- A simple cache to store poster URLs ---
poster_cache = {}


# Define and register the custom Jinja filter
def month_name_filter(month_number):
    try:
        return calendar.month_name[int(month_number)]
    except (ValueError, IndexError):
        return month_number


app.jinja_env.filters['month_name'] = month_name_filter


# --- Function to get a movie poster from TMDB ---
def get_movie_poster(title):
    """Fetches a movie poster URL from the TMDB API."""
    if title in poster_cache:
        return poster_cache[title]

    search_title = title.split('(')[0].strip()

    try:
        url = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={search_title}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        if data['results']:
            poster_path = data['results'][0].get('poster_path')
            if poster_path:
                poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
                poster_cache[title] = poster_url
                return poster_url
    except requests.exceptions.RequestException as e:
        print(f"Error fetching poster for {title}: {e}")

    poster_cache[title] = None
    return None


# MongoDB connection
client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["moviedb"]
collection = db["recommendations"]

# Preload data
_, ratings, movies = load_data()
movies_pd = movies.toPandas()
ratings_pd = ratings.toPandas()

# Data processing
movies_pd['release_year'] = pd.to_numeric(movies_pd['title'].str.extract(r'\((\d{4})\)', expand=False), errors='coerce')
ratings_pd['rating_date'] = pd.to_datetime(ratings_pd['timestamp'], unit='s')
ratings_pd['rating_year'] = ratings_pd['rating_date'].dt.year
ratings_pd['rating_month'] = ratings_pd['rating_date'].dt.month

# Pre-calculate lists for forms
all_genres = set()
for genres in movies_pd['genres'].str.split('|'):
    all_genres.update(genres)
unique_genres = sorted([genre for genre in all_genres if genre != "(no genres listed)"])
release_years = sorted(movies_pd['release_year'].dropna().unique().astype(int), reverse=True)
rating_years = sorted(ratings_pd['rating_year'].dropna().unique().astype(int), reverse=True)


@app.route("/")
def home():
    top_movies = ratings_pd.groupby("movieId").size().reset_index(name="rating_count")
    top_movies = top_movies.sort_values(by="rating_count", ascending=False).head(10)
    top_movies = pd.merge(top_movies, movies_pd, on="movieId")

    # --- ADDED: Fetch posters for the home page ---
    top_movies['poster'] = top_movies['title'].apply(get_movie_poster)
    # ----------------------------------------------

    return render_template("index.html", movies=top_movies.to_dict(orient="records"))


@app.route("/recommendations", methods=["GET", "POST"])
def recommendations():
    user_id = None
    recs = []
    selected_genres = []

    if request.method == "POST":
        user_id = int(request.form["userId"])
        selected_genres = request.form.getlist("genre")
        user_doc = collection.find_one({"userId": user_id})

        if user_doc:
            recs_df = pd.DataFrame(user_doc["recommendations"])
            recs_df = pd.merge(recs_df, movies_pd, on="movieId")

            if selected_genres:
                genre_pattern = '|'.join(selected_genres)
                recs_df = recs_df[recs_df['genres'].str.contains(genre_pattern)]

            recs_df['poster'] = recs_df['title'].apply(get_movie_poster)
            recs = recs_df.sort_values(by="rating", ascending=False).to_dict(orient="records")

    return render_template("recommendations.html",
                           genres=unique_genres,
                           recs=recs,
                           user_id=user_id,
                           selected_genres=selected_genres)


@app.route("/genres", methods=["GET", "POST"])
def genres():
    selected_genre = None
    top_movies_list = []
    if request.method == "POST":
        selected_genre = request.form.get("genre")
        if selected_genre:
            genre_movies = movies_pd[movies_pd['genres'].str.contains(selected_genre)]
            merged_df = pd.merge(ratings_pd, genre_movies, on='movieId')
            movie_stats = merged_df.groupby('title').agg(
                rating_count=('rating', 'size'),
                avg_rating=('rating', 'mean')
            ).reset_index()
            min_ratings_threshold = 50
            popular_movies = movie_stats[movie_stats['rating_count'] >= min_ratings_threshold]
            top_movies = popular_movies.sort_values(by='avg_rating', ascending=False).head(10)

            # --- ADDED: Fetch posters for the genres page ---
            top_movies['poster'] = top_movies['title'].apply(get_movie_poster)
            # ------------------------------------------------

            top_movies_list = top_movies.to_dict('records')

    return render_template("genres.html",
                           genres=unique_genres,
                           movies=top_movies_list,
                           selected_genre=selected_genre)


@app.route("/timeline", methods=["GET", "POST"])
def timeline():
    form_data = {}
    top_movies_list = []
    query_title = ""
    if request.method == "POST":
        # (logic for filtering by timeline remains the same...)
        filter_type = request.form.get("filter_type")
        form_data = request.form.to_dict()
        merged_df = pd.DataFrame()
        if filter_type == 'release_year':
            year = int(form_data.get("release_year"))
            query_title = f"Top Movies Released in {year}"
            year_movies = movies_pd[movies_pd['release_year'] == year]
            merged_df = pd.merge(ratings_pd, year_movies, on='movieId')
        elif filter_type == 'rating_year':
            year = int(form_data.get("rating_year"))
            query_title = f"Top Movies Rated in {year}"
            ratings_in_year = ratings_pd[ratings_pd['rating_year'] == year]
            merged_df = pd.merge(ratings_in_year, movies_pd, on='movieId')
        elif filter_type == 'rating_month':
            year = int(form_data.get("rating_month_year"))
            month = int(form_data.get("rating_month_val"))
            month_name = calendar.month_name[month]
            query_title = f"Top Movies Rated in {month_name} {year}"
            ratings_in_month = ratings_pd[(ratings_pd['rating_year'] == year) & (ratings_pd['rating_month'] == month)]
            merged_df = pd.merge(ratings_in_month, movies_pd, on='movieId')

        if not merged_df.empty:
            movie_stats = merged_df.groupby('title').agg(
                rating_count=('rating', 'size'),
                avg_rating=('rating', 'mean')
            ).reset_index()
            min_ratings_threshold = max(5, int(movie_stats['rating_count'].quantile(0.75)))
            popular_movies = movie_stats[movie_stats['rating_count'] >= min_ratings_threshold]
            top_movies = popular_movies.sort_values(by='avg_rating', ascending=False).head(10)

            # --- ADDED: Fetch posters for the timeline page ---
            top_movies['poster'] = top_movies['title'].apply(get_movie_poster)
            # --------------------------------------------------

            top_movies_list = top_movies.to_dict('records')

    return render_template("timeline.html",
                           release_years=release_years,
                           rating_years=rating_years,
                           movies=top_movies_list,
                           query_title=query_title,
                           form_data=form_data)


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)