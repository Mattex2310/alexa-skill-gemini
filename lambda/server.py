from flask import Flask, request, jsonify
from lambda_function import lambda_handler

app = Flask(__name__)

@app.route("/", methods=["POST"])
def alexa_endpoint():
    event = request.get_json()
    response = lambda_handler(event, None)
    return jsonify(response)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
