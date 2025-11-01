# visualize.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from data_preprocessing import load_data
from pymongo import MongoClient

def visualize_popular_movies():
    _, ratings, movies = load_data()
    ratings_pd = ratings.toPandas()
    movies_pd = movies.toPandas()

    top_movies = ratings_pd.groupby("movieId").size().reset_index(name="rating_count")
    top_movies = top_movies.sort_values(by="rating_count", ascending=False).head(10)
    top_movies = pd.merge(top_movies, movies_pd, on="movieId")

    plt.figure(figsize=(10, 6))
    sns.barplot(x="rating_count", y="title", data=top_movies, palette="viridis")
    plt.title("Top 10 Most Rated Movies")
    plt.xlabel("Number of Ratings")
    plt.ylabel("Movie Title")
    plt.tight_layout()
    plt.show()

def visualize_user_recommendations(user_id=1):
    client = MongoClient("mongodb://127.0.0.1:27017/")
    db = client["moviedb"]
    collection = db["recommendations"]
    user_doc = collection.find_one({"userId": user_id})
    if not user_doc:
        print(f"⚠️ No recommendations for userId={user_id}")
        return

    recs = pd.DataFrame(user_doc["recommendations"])
    _, _, movies = load_data()
    movies_pd = movies.toPandas()
    recs = pd.merge(recs, movies_pd, on="movieId")

    plt.figure(figsize=(8, 5))
    sns.barplot(x="rating", y="title", data=recs, palette="magma")
    plt.title(f"Top {len(recs)} Recommendations for User {user_id}")
    plt.xlabel("Predicted Rating")
    plt.ylabel("Movie Title")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    visualize_popular_movies()
    visualize_user_recommendations(user_id=1)
