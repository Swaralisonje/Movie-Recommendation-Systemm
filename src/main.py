# main.py
from data_preprocessing import load_data
from train_model import train_model
from recommend import recommend_movies
from save_to_mongo import save_to_mongo
from visualize import visualize_popular_movies

def main():
    print("🎬 Starting Big Data Movie Recommendatioswaran System...")

    print("\n📥 Loading data...")
    spark, ratings, movies = load_data()
    print(f"✅ Loaded {ratings.count()} ratings and {movies.count()} movies.")

    print("\n🤖 Training ALS model...")
    model, movies = train_model()
    print("✅ Model trained successfully.")

    print("\n🎯 Generating recommendations...")
    recommend_movies()
    print("✅ Recommendations generated.")

    print("\n💾 Saving to MongoDB...")
    save_to_mongo()
    print("✅ Saved recommendations to moviedb.recommendations.")

    print("\n📊 Visualizing top movies...")
    visualize_popular_movies()

    print("\n🚀 All tasks completed successfully!")

if __name__ == "__main__":
    main()
