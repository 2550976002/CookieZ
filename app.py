"""
CrystalBall for Cities
Detecting overlooked technologies before they go mainstream.
"""

import pandas as pd
from pathlib import Path
from flask import Flask, render_template, jsonify

from prompts import TECHNOLOGY_CONTENT, get_radar_level

app = Flask(__name__)
BASE = Path(__file__).parent


def load_data():
    """Load documents and technology scores."""
    docs_path = BASE / "documents.csv"
    scores_path = BASE / "technology_scores.csv"

    documents = pd.read_csv(docs_path) if docs_path.exists() else pd.DataFrame()
    scores = pd.read_csv(scores_path) if scores_path.exists() else pd.DataFrame()

    return documents, scores


@app.route("/")
def index():
    documents, scores = load_data()
    tech_list = scores.to_dict("records") if not scores.empty else []

    # Merge with content (why_now, suggested_action) and radar level
    for tech in tech_list:
        topic = tech.get("technology_topic", "")
        if topic in TECHNOLOGY_CONTENT:
            tech["why_now"] = TECHNOLOGY_CONTENT[topic]["why_now"]
            tech["suggested_action"] = TECHNOLOGY_CONTENT[topic]["suggested_action"]
        tech["radar_level"] = get_radar_level(tech.get("total_score"))

    docs_list = documents.to_dict("records") if not documents.empty else []
    return render_template(
        "index.html",
        technologies=tech_list,
        documents=docs_list,
    )


@app.route("/api/technologies")
def api_technologies():
    _, scores = load_data()
    return jsonify(scores.to_dict("records"))


@app.route("/api/documents")
def api_documents():
    documents, _ = load_data()
    return jsonify(documents.to_dict("records"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
