from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify(message="Week 10 Backend")

@app.route("/health")
def health():
    return jsonify(status="healthy"), 200
