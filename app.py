from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Jaycrest Backend Running"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
