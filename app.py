import os

from flask import Flask

from database.db import DB_PATH, init_db
from routes.pages import pages


def create_app(db_path=DB_PATH):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path
    app.config["SECRET_KEY"] = os.urandom(24)
    init_db(db_path)
    app.register_blueprint(pages)
    return app


if __name__ == "__main__":
    create_app().run(debug=True)