from flask import Flask, jsonify, render_template, request
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


app = Flask(__name__)


# Load the dataset once when the app starts.
movies_df = pd.read_csv("movies.csv")


# Fill missing values so the app does not break if a column is empty.
movies_df["genres"] = movies_df["genres"].fillna("")
movies_df["rating"] = movies_df["rating"].fillna(0)


# We only use genres for recommendation to keep the logic beginner-friendly.
vectorizer = CountVectorizer(tokenizer=lambda text: text.split("|"))
genre_matrix = vectorizer.fit_transform(movies_df["genres"])
similarity_matrix = cosine_similarity(genre_matrix)


def get_recommendations(movie_name, total_results=8):
    """Return a list of similar movies based on genre similarity."""
    matching_movies = movies_df[movies_df["title"].str.lower() == movie_name.lower()]

    if matching_movies.empty:
        return None

    movie_index = matching_movies.index[0]
    similarity_scores = list(enumerate(similarity_matrix[movie_index]))

    # Sort movies by similarity score in descending order.
    sorted_movies = sorted(similarity_scores, key=lambda item: item[1], reverse=True)

    recommendations = []
    for index, score in sorted_movies[1:]:
        if score <= 0:
            continue

        movie = movies_df.iloc[index]
        recommendations.append(
            {
                "title": movie["title"],
                "genres": movie["genres"].replace("|", ", "),
                "rating": float(movie["rating"]),
                "similarity": round(float(score), 2),
            }
        )

        if len(recommendations) == total_results:
            break

    return recommendations


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    movie_name = data.get("movie_name", "").strip()

    if not movie_name:
        return jsonify({"error": "Please enter a movie name."}), 400

    recommendations = get_recommendations(movie_name)

    if recommendations is None:
        return jsonify({"error": "Movie not found in dataset. Try another title."}), 404

    if not recommendations:
        return jsonify({"error": "No similar movies found for this title."}), 404

    return jsonify({"movie": movie_name, "recommendations": recommendations})


if __name__ == "__main__":
    app.run(debug=True)
