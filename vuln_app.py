import hashlib
import os
import pickle
import sqlite3

from flask import Flask, request

app = Flask(__name__)
SECRET_KEY = "super-secret-key-123"


@app.route("/ping")
def ping():
    host = request.args.get("host")
    os.system("ping -c 1 " + host)
    return "done"


@app.route("/user")
def get_user():
    name = request.args.get("name")
    db = sqlite3.connect("app.db")
    query = "SELECT * FROM users WHERE name = '" + name + "'"
    return str(db.execute(query).fetchall())


@app.route("/calc")
def calc():
    expr = request.args.get("expr")
    return str(eval(expr))


@app.route("/load", methods=["POST"])
def load():
    return str(pickle.loads(request.data))


def store_password(password):
    return hashlib.md5(password.encode()).hexdigest()


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)

