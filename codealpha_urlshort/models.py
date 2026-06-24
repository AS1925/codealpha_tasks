from database import db

class URLMap(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    original_url = db.Column(db.String(500), nullable=False)

    short_code = db.Column(db.String(10), unique=True, nullable=False)

    clicks = db.Column(db.Integer, default=0)

    def __repr__(self):
        return f"<URL {self.short_code}>"