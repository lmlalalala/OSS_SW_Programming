from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify(message="Week 10 Backend v1.0.1")

@app.route("/health")
def health():
    return jsonify(status="healthy"), 200
