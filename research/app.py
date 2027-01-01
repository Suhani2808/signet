from flask import Flask, jsonify, request, send_from_directory

from thugcheck.engine import campaigns, model, scan


def create_app():
    app = Flask(__name__, static_folder="static")
    app.config["MAX_CONTENT_LENGTH"] = 200_000
    model()  # train once at start, about a second

    def data():
        d = request.get_json(silent=True)
        return d if isinstance(d, dict) else {}

    @app.get("/")
    def home():
        return send_from_directory("static", "index.html")

    @app.post("/api/scan")
    def one():
        t = data().get("text")
        if not isinstance(t, str) or not t.strip() or len(t) > 4000:
            return jsonify(error="Send text of 1 to 4,000 characters."), 400
        return jsonify(scan(t))

    @app.post("/api/campaigns")
    def many():
        m = data().get("messages")
        if not isinstance(m, list) or not 1 <= len(m) <= 200 or not all(isinstance(t, str) and t.strip() and len(t) <= 1000 for t in m):
            return jsonify(error="Send 1 to 200 messages, each up to 1,000 characters."), 400
        return jsonify(campaigns(m))

    return app


if __name__ == "__main__":
    create_app().run(port=5004)
