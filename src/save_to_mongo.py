# save_to_mongo.py
from recommend import recommend_movies
from pymongo import MongoClient

def save_to_mongo():
    client = MongoClient("mongodb://127.0.0.1:27017/")
    db = client["moviedb"]
    collection = db["recommendations"]

    user_recs, _ = recommend_movies()
    user_recs_pd = user_recs.toPandas()

    collection.delete_many({})  # optional: clear previous data

    records = []
    for _, row in user_recs_pd.iterrows():
        records.append({
            "userId": int(row["userId"]),
            "recommendations": [
                {"movieId": rec.movieId, "rating": rec.rating}
                for rec in row["recommendations"]
            ]
        })

    if records:
        collection.insert_many(records)
        print(f"✅ Inserted {len(records)} users’ recommendations into MongoDB.")

if __name__ == "__main__":
    save_to_mongo()
