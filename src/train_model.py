# train_model.py
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from data_preprocessing import load_data

def train_model():
    spark, ratings, movies = load_data()

    # Split data
    (train, test) = ratings.randomSplit([0.8, 0.2])
    als = ALS(
        maxIter=10,
        regParam=0.1,
        rank=10,
        userCol="userId",
        itemCol="movieId",
        ratingCol="rating",
        coldStartStrategy="drop"
    )

    model = als.fit(train)
    predictions = model.transform(test)

    evaluator = RegressionEvaluator(metricName="rmse", labelCol="rating", predictionCol="prediction")
    rmse = evaluator.evaluate(predictions)
    print(f"📉 Root-mean-square error = {rmse:.4f}")

    return model, movies

if __name__ == "__main__":
    train_model()
