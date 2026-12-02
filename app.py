from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import requests

app = Flask(__name__)

# Configure SQLite database path
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///movies.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define table structure
class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, unique=True)
    title = db.Column(db.String(150), nullable=False)
    release_date = db.Column(db.String(20))
    overview = db.Column(db.Text)
    rating = db.Column(db.Float)

# format table data to convert to JSON later
    def to_dict(self):
        return {
            "id": self.id,
            "tmdb_id": self.tmdb_id,
            "title": self.title,
            "release_date": self.release_date,
            "overview": self.overview,
            "rating": self.rating,
        }

# Initialize the database file
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return "Database connected!"

# Pull data from TMDB
@app.route('/fetch-movies')
def fetch_movies():
    url = "https://api.themoviedb.org/3/movie/popular"

    headers = {
        "accept": "application/json",
<<<<<<< HEAD
        "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiIwOTg0Njc2MWZjNDlmZmYyNWQ4MzhmYTIyZGUyMTRhZSIsIm5iZiI6MTc5MDM2NTU3NC42MjksInN1YiI6IjZhYjZjZjg2OTc5NTk5YWRkNzY1OTc1NCIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.6va1gl5rwhLPacvGZq06aMs4CtCn4sy4yb2dzjXNnj8"
=======
        "Authorization": "Bearer api key goes here"
>>>>>>> 491f01d53dd0914412624f4eb09ee7c4039f1b8e
    }
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        return jsonify({"error": "Could not fetch data from TMDB"}), 500 

# Convert JSON data to a dictionary
    data = response.json()
    movies_added = 0

    for item in data.get("results", []):
        if not Movie.query.filter_by(tmdb_id=item["id"]).first():
            new_movie = Movie(
                tmdb_id=item["id"],
                title=item.get("title"),
                release_date=item.get("release_date"),
                overview=item.get("overview"),
                rating=item.get("vote_average")                
            )
            db.session.add(new_movie)
            movies_added += 1
    db.session.commit()
    return jsonify({"message": f"Added {movies_added} new movies to the database!"})
#Pull all current movies as a JSON
@app.route('/movies', methods=['GET'])
def get_movies():
    movies = Movie.query.all()
    return jsonify([movie.to_dict() for movie in movies])

if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5000)
