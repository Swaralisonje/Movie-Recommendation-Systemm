# recommend.py
from train_model import train_model

def recommend_movies():
    model, movies = train_model()

    user_recs = model.recommendForAllUsers(10)
    item_recs = model.recommendForAllItems(10)

    user_recs.show(5, truncate=False)
    item_recs.show(5, truncate=False)

    return user_recs, item_recs

if __name__ == "__main__":
    recommend_movies()
