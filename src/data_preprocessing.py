# data_preprocessing.py
from pyspark.sql import SparkSession
from pyspark.sql.utils import AnalysisException
import os

# HDFS and local file paths
HDFS_RATINGS_PATH = "hdfs://localhost:9000/movielens/ratings.csv"
HDFS_MOVIES_PATH = "hdfs://localhost:9000/movielens/movies.csv"

LOCAL_RATINGS_PATH = "data/movielens/ratings.csv"
LOCAL_MOVIES_PATH = "data/movielens/movies.csv"


def _create_spark():
    os.environ["JAVA_HOME"] = "/usr/lib/jvm/java-11-openjdk-amd64"
    os.environ["SPARK_HOME"] = "/opt/spark"
    os.environ["HADOOP_HOME"] = "/home/swarali/hadoop"
    os.environ["PYSPARK_PYTHON"] = "/usr/bin/python3"
    os.environ["PYSPARK_DRIVER_PYTHON"] = "/usr/bin/python3"

    spark = (
        SparkSession.builder
        .appName("BigDataMovieRecommendationSystem")
        .config("spark.jars", "/opt/spark/jars/*")
        .config("spark.hadoop.fs.defaultFS", "hdfs://localhost:9000")
        .config("spark.sql.catalogImplementation", "in-memory")
        .getOrCreate()
    )
    return spark


def _exists_on_hdfs(spark, path):
    try:
        fs = spark._jvm.org.apache.hadoop.fs.FileSystem.get(spark._jsc.hadoopConfiguration())
        return fs.exists(spark._jvm.org.apache.hadoop.fs.Path(path))
    except Exception:
        return False


def load_data():
    spark = _create_spark()

    # Check HDFS availability
    if _exists_on_hdfs(spark, HDFS_RATINGS_PATH) and _exists_on_hdfs(spark, HDFS_MOVIES_PATH):
        print("📂 Reading data from HDFS...")
        ratings_path, movies_path = HDFS_RATINGS_PATH, HDFS_MOVIES_PATH
    else:
        print("📁 HDFS not found. Reading local files instead...")
        ratings_path, movies_path = LOCAL_RATINGS_PATH, LOCAL_MOVIES_PATH

    ratings = spark.read.option("header", True).option("inferSchema", True).csv(ratings_path)
    movies = spark.read.option("header", True).option("inferSchema", True).csv(movies_path)

    return spark, ratings, movies


if __name__ == "__main__":
    spark, ratings, movies = load_data()
    print("✅ Ratings sample:")
    ratings.show(5)
    print("✅ Movies sample:")
    movies.show(5)
