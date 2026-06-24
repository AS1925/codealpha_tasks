import random
import string
import validators
from flask import Flask, request, jsonify, redirect, render_template
from database import db
from models import URLMap

app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///urls.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()
def generate_short_code(length=6):

    characters = string.ascii_letters + string.digits

    while True:

        short_code = ''.join(random.choice(characters) for _ in range(length))

        existing_url = URLMap.query.filter_by(short_code=short_code).first()

        if not existing_url:
            return short_code

@app.route("/")
def home():
    return render_template("index.html")
@app.route("/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json(force=True, silent=True)
    
    if not data:
        return jsonify({
            "error": "Invalid JSON format"
        }), 400

    original_url = data.get("url")

    if not original_url:
        return jsonify({
            "error": "URL is required"
        }), 400

    if not validators.url(original_url):
        return jsonify({
            "error": "Invalid URL"
        }), 400

    short_code = generate_short_code()

    new_url = URLMap(
        original_url=original_url,
        short_code=short_code
    )

    db.session.add(new_url)
    db.session.commit()

    short_url = f"http://127.0.0.1:5000/{short_code}"

    return jsonify({
        "short_url": short_url
    })
@app.route("/<short_code>")
def redirect_to_url(short_code):

    url_entry = URLMap.query.filter_by(short_code=short_code).first()

    if url_entry:
        url_entry.clicks += 1
        db.session.commit()
        return redirect(url_entry.original_url)

    return jsonify({
        "error": "Short URL not found"
    }), 404

@app.route("/urls", methods=["GET"])
def get_all_urls():
    urls = URLMap.query.all()
    data = []
    for url in urls:
        data.append({
            "id": url.id,
            "original_url": url.original_url,
            "short_code": url.short_code,
            "short_url": f"http://127.0.0.1:5000/{url.short_code}",
            "clicks": url.clicks
        })
    return jsonify(data)

@app.route("/delete/<int:id>", methods=["DELETE"])
def delete_url(id):
    url = URLMap.query.get(id)

    if not url:
        return jsonify({
            "error": "URL not found"
        }), 404

    db.session.delete(url)
    db.session.commit()

    return jsonify({
        "message": "URL deleted successfully"
    })

if __name__ == "__main__":
    app.run(debug=True)
    
