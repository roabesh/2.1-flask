import functools

from flask import Flask, jsonify, request, g

import config
from models import Advertisement, User, bcrypt, db

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = config.SQLALCHEMY_DATABASE_URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
bcrypt.init_app(app)


def get_advertisement_or_404(ad_id: int) -> Advertisement:
    ad = db.session.get(Advertisement, ad_id)
    if ad is None:
        raise HttpError(404, "Advertisement not found")
    return ad


class HttpError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message


@app.errorhandler(HttpError)
def handle_http_error(error: HttpError):
    return jsonify({"error": error.message}), error.status_code


def login_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not auth.username or not auth.password:
            raise HttpError(401, "Authentication required")
        user = User.query.filter_by(email=auth.username).first()
        if user is None or not user.check_password(auth.password):
            raise HttpError(401, "Invalid credentials")
        g.current_user = user
        return f(*args, **kwargs)

    return decorated


# --- User routes ---

@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()
    if not data or "email" not in data or "password" not in data:
        raise HttpError(400, "email and password are required")

    if User.query.filter_by(email=data["email"]).first():
        raise HttpError(409, "User with this email already exists")

    user = User(email=data["email"])
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


# --- Advertisement routes ---

@app.route("/advertisements", methods=["POST"])
@login_required
def create_advertisement():
    data = request.get_json()
    if not data or "title" not in data or "description" not in data:
        raise HttpError(400, "title and description are required")

    ad = Advertisement(
        title=data["title"],
        description=data["description"],
        owner_id=g.current_user.id,
    )
    db.session.add(ad)
    db.session.commit()
    return jsonify(ad.to_dict()), 201


@app.route("/advertisements/<int:ad_id>", methods=["GET"])
def get_advertisement(ad_id: int):
    ad = get_advertisement_or_404(ad_id)
    return jsonify(ad.to_dict())


@app.route("/advertisements/<int:ad_id>", methods=["PATCH"])
@login_required
def update_advertisement(ad_id: int):
    ad = get_advertisement_or_404(ad_id)
    if ad.owner_id != g.current_user.id:
        raise HttpError(403, "You are not the owner of this advertisement")

    data = request.get_json()
    if not data:
        raise HttpError(400, "No data provided")

    if "title" in data:
        ad.title = data["title"]
    if "description" in data:
        ad.description = data["description"]

    db.session.commit()
    return jsonify(ad.to_dict())


@app.route("/advertisements/<int:ad_id>", methods=["DELETE"])
@login_required
def delete_advertisement(ad_id: int):
    ad = get_advertisement_or_404(ad_id)
    if ad.owner_id != g.current_user.id:
        raise HttpError(403, "You are not the owner of this advertisement")

    db.session.delete(ad)
    db.session.commit()
    return jsonify({"status": "deleted"})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
