# 🎬 Big Data Movie Recommendation System

## Overview

The Big Data Movie Recommendation System is a Flask-based web application that uses Apache Spark, Hadoop (HDFS), and MongoDB to analyze large-scale movie rating data and generate personalized movie recommendations for users.

It processes large datasets using PySpark’s ALS (Alternating Least Squares) algorithm and stores the final recommendations in MongoDB, which are then displayed through an interactive Flask web interface.

---

## Key Features

* Big Data Storage: Movie datasets stored and managed in HDFS (Hadoop Distributed File System).
* Fast Processing: Uses Apache Spark for distributed data processing and machine learning.
* Personalized Recommendations: Implements the ALS algorithm for collaborative filtering.
* NoSQL Database: Stores recommendation results in MongoDB for fast retrieval.
* Web Interface: Built using Flask for user interaction.
* Data Visualization: Insights generated using Matplotlib and Seaborn.

---

## Tech Stack

| Component           | Technology Used        | Description                                       |
| ------------------- | ---------------------- | ------------------------------------------------- |
| Frontend            | HTML, CSS              | User interface for displaying recommendations     |
| Backend             | Flask (Python)         | Handles user input and displays movie results     |
| Big Data Processing | Apache Spark (PySpark) | Processes and trains ML model on large datasets   |
| Data Storage        | Hadoop HDFS            | Stores massive datasets distributedly             |
| Database            | MongoDB                | Stores final recommendation results               |
| Machine Learning    | ALS (Spark MLlib)      | Collaborative filtering algorithm for predictions |

---

## Project Structure

```
BDA/
│
├── data/
│   └── movielens/
│       ├── movies.csv
│       ├── ratings.csv
│
├── src/
│   ├── app.py                # Flask web application
│   ├── data_preprocessing.py # Spark data loading & cleaning
│   ├── train_model.py        # ALS model training
│   ├── recommend.py          # Recommendation logic
│   ├── save_to_mongo.py      # Stores Spark output into MongoDB
│   ├── visualize.py          # Generates visual insights
│   └── main.py               # Orchestrates full Spark pipeline
│
├── requirements.txt
└── README.md
```

---

## Working Flow

### Step 1 — Data Storage (Hadoop)

* Upload raw datasets to HDFS:

  ```
  hdfs dfs -mkdir -p /movielens
  hdfs dfs -put ratings.csv /movielens/
  hdfs dfs -put movies.csv /movielens/
  ```
* Hadoop splits large files into 128 MB blocks and distributes them across DataNodes.

### Step 2 — Data Processing (Apache Spark)

* Spark reads data directly from HDFS using PySpark:

  ```
  ratings = spark.read.csv("hdfs://localhost:9000/movielens/ratings.csv", header=True, inferSchema=True)
  movies = spark.read.csv("hdfs://localhost:9000/movielens/movies.csv", header=True, inferSchema=True)
  ```
* Data is cleaned, merged, and trained using the ALS (Alternating Least Squares) algorithm to predict movie ratings.

### Step 3 — Store Recommendations (MongoDB)

* The trained model generates top movie recommendations for each user.
* These results are stored in MongoDB:

  ```
  client = MongoClient("mongodb://localhost:27017/")
  db = client["moviedb"]
  collection = db["recommendations"]
  collection.insert_many(recommendations_data)
  ```

### Step 4 — Display via Flask

* Flask fetches data from MongoDB and displays it on a web interface:

  ```
  user_doc = collection.find_one({"userId": user_id})
  ```
* The user enters their User ID (and optionally genre), and Flask shows the top recommended movies.

---

## System Architecture

```
+----------------------------+
|       MovieLens Dataset    |
| (ratings.csv, movies.csv)  |
+-------------+--------------+
              |
              ↓
+----------------------------+
|      Hadoop (HDFS)         |
| Stores raw datasets        |
+-------------+--------------+
              |
              ↓
+----------------------------+
|      Apache Spark (PySpark)|
| Cleans data, trains ALS ML |
| model, generates predictions|
+-------------+--------------+
              |
              ↓
+----------------------------+
|         MongoDB            |
| Stores recommendation data |
+-------------+--------------+
              |
              ↓
+----------------------------+
|          Flask App         |
| Displays results to users  |
+----------------------------+
```

---

## ALS Algorithm (Simplified)

The ALS algorithm finds relationships between users and movies based on past ratings.
It predicts how much a user will like a movie they haven’t seen yet.
Then, it recommends the Top-N movies for each user.

Example:

```
User 1 liked: Inception, Interstellar
→ Recommends: The Dark Knight, Avatar
```

---

## Installation & Setup

### Prerequisites

* Python 3.10+
* Apache Spark 3.5+
* Hadoop 3.3+
* MongoDB 7.0+
* Flask


## Conclusion

This project demonstrates the integration of Big Data tools — Hadoop, Spark, and MongoDB — to build a scalable and intelligent movie recommendation system.
It efficiently handles large datasets, performs machine learning using Spark’s ALS algorithm, and delivers personalized movie suggestions through a Flask-based web interface.

---
