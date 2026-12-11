from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import requests

app = Flask(__name__)

# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movies.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Stores the API key through a codespace secret
TMDB_TOKEN = os.environ.get("TMDB_TOKEN")

# Define table structure
class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, unique=True)
    title = db.Column(db.String(150), nullable=False)
    release_date = db.Column(db.String(20))
    overview = db.Column(db.Text)
    rating = db.Column(db.Float)
    poster_path = db.Column(db.String(200))
    popularity = db.Column(db.Float)
    is_popular = db.Column(db.Boolean, default=False)

# Turns any null values in the table to empty strings because app inventor doesn't know what null values are
    def to_app_inventor_dict(self):
        return {
            "tmdb_id": self.tmdb_id,
            "title": self.title,
            "release_date": self.release_date or "",
            "overview": self.overview or "",
            "poster_path": self.poster_path or "",
            "is_popular": bool(self.is_popular),
            "rating": self.rating if self.rating is not None else 0, # Returns a rating of 0 if the movie doesn't have one
        }

# Initialize the database file
with app.app_context():
    db.create_all()

# Connect to TMDB
def get_from_tmdb(path, params=None):
    """Tries to pull data from TMDB. Returns the JSON as a dictionary (returns None if it failed)"""
    if not TMDB_TOKEN:
        print("TMDB_TOKEN isn't set. It should be saved as a codespace secret.")
    url = "https://api.themoviedb.org/3" + path
    headers = {
        "accept": "application/json",
        "Authorization": "Bearer " + str(TMDB_TOKEN),
    }

# Check API response for errors
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
    except requests.RequestException:
        return None # Recieved no response from TMDB (No internet, TMDB is down, etc...)
    
    if response.status_code != 200:
        return None # Recieved a response, but with an error (probably a bad token)
    
    return response.json() # Recieved a response without any errors

# Saves one movie from TMDB to the database and returns it. If the movie is already saved, update it with the most recent data
def save_movie(item):
    movie = Movie.query.filter_by(tmdb_id=item["id"]).first()

    if movie is None: # A value of None means it's not in the database
        movie = Movie(tmdb_id=item["id"])
        db.session.add(movie)

    movie.title = item.get("title") or "Untitled"
    movie.release_date = item.get("release_date") or ""
    movie.overview = item.get("overview") or ""
    movie.rating = item.get("vote_average")
    movie.poster_path = item.get("poster_path") or ""
    movie.popularity = item.get("popularity")
    return movie

# Route MIT App Inventor calls
@app.route("/api/popular")
def popular():
    movies = Movie.query.filter_by(is_popular=True).order_by(Movie.popularity.desc()).all()
    source = "cache"

    if len(movies) == 0:
        movie_data = get_from_tmdb("/movie/popular")
        if movie_data is None: 
                return jsonify({"error": "Could not get movies from TMDB", "results": []}), 502 # Prints a JSON formatted error response instead of actual data

        movies = []
        for item in movie_data["results"]:
            movie = save_movie(item)
            movie.is_popular = True
            movies.append(movie)
        db.session.commit()
        source = "tmdb"

    return jsonify({"source": source, "results": [movie.to_app_inventor_dict() for movie in movies]})

if __name__ == '__main__':
    app.run(debug=False, host="0.0.0.0", port=5000)