import ast
import hashlib
import ipaddress
import os
import sqlite3
# subprocess is needed for ping and is used without a shell
import subprocess  # nosec B404

from flask import Flask, jsonify, request

app = Flask(__name__)
# FIX CWE-798: secret comes from the environment, not from source code
SECRET_KEY = os.environ["SECRET_KEY"]


@app.route("/ping")
def ping():
    # FIX CWE-78: input must be an IP address, command runs without a shell
    try:
        host = str(ipaddress.ip_address(request.args.get("host", "")))
    except ValueError:
        return "invalid host", 400
    # false positive: fixed command, host is a validated IP address
    result = subprocess.run(["ping", "-c", "1", host], check=False)  # nosec B603 B607
    return "done" if result.returncode == 0 else "host unreachable"


@app.route("/user")
def get_user():
    name = request.args.get("name", "")
    db = sqlite3.connect("app.db")
    # FIX CWE-89: parameterised query, name is passed as data
    rows = db.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall()
    db.close()
    # FIX CWE-79: JSON response is not rendered as HTML
    return jsonify(rows)


@app.route("/calc")
def calc():
    # FIX CWE-95: literal_eval accepts only literals and never runs code
    try:
        value = ast.literal_eval(request.args.get("expr", ""))
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return "invalid expression", 400
    return jsonify(result=str(value))


@app.route("/load", methods=["POST"])
def load():
    # FIX CWE-502: JSON instead of pickle, parsing cannot execute code
    return jsonify(request.get_json())


def store_password(password):
    # FIX CWE-327: slow salted scrypt instead of MD5, salt is kept with the hash
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + ":" + digest.hex()


if __name__ == "__main__":
    # FIX CWE-489, CWE-668: no debug mode, local interface only
    app.run(host="127.0.0.1", debug=False)
