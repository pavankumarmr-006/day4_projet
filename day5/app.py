
from flask import Flask, render_template, request, jsonify
from agent import run_agent

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/run", methods=["POST"])
def run():
    data = request.json

    result = run_agent(
        data.get("goal", ""),
        approved=None,
        budget=1000
    )

    return jsonify(result)

@app.route("/approve", methods=["POST"])
def approve():
    data = request.json

    result = run_agent(
        data.get("goal", ""),
        approved=data.get("approved"),
        budget=1000
    )

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
