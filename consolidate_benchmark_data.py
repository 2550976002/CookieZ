"""
Generate documents.csv and technology_scores.csv from benchmark_topics.
Benchmark topics: EV Charging (B001), Telemedicine (B002), Digital Twin (B003).
Uses yearly patent counts to create synthetic document rows for backtesting/calibration.
"""

import json
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path(__file__).parent
BENCHMARK_DIR = BASE / "benchmark_topics"
DOCUMENTS_CSV = BASE / "documents.csv"
TECHNOLOGY_SCORES_CSV = BASE / "technology_scores.csv"

RAW_TOPIC_TEXT = {
    "EV Charging": "EV charging",
    "Telemedicine": "telemedicine",
    "Digital Twin": "digital twin",
}

# Placeholder titles per topic for synthetic docs
TITLE_TEMPLATES = {
    "EV Charging": [
        "EV charging station and method for electric vehicles",
        "Charging system for battery electric vehicles",
        "Smart charging infrastructure for electric vehicle fleet",
        "Vehicle-to-grid charging and discharge control",
        "Charging network management for electric vehicles",
        "Fast charging apparatus for electric vehicles",
        "Charging station with dynamic load management",
        "Electric vehicle charging and payment system",
    ],
    "Telemedicine": [
        "Telemedicine system for remote patient consultation",
        "Remote diagnosis and treatment platform",
        "Video consultation system for healthcare",
        "Telemedicine monitoring and data collection",
        "Remote patient monitoring apparatus",
        "Healthcare delivery via telecommunication",
        "Virtual clinic and telehealth platform",
        "Telemedicine scheduling and coordination system",
    ],
    "Digital Twin": [
        "Digital twin for asset monitoring and simulation",
        "Virtual representation of physical system",
        "Digital twin for predictive maintenance",
        "Real-time digital model of infrastructure",
        "Digital twin for industrial process optimization",
        "Simulation and digital twin platform",
        "Digital twin for building management",
        "IoT and digital twin integration",
    ],
}


def make_synthetic_doc(doc_id: str, topic: str, year: int, idx: int) -> dict:
    templates = TITLE_TEMPLATES.get(topic, ["Patent related to " + topic])
    title = templates[idx % len(templates)]
    raw = RAW_TOPIC_TEXT.get(topic, topic.lower())
    summary = f"{title}. Patent evidence for {topic} in {year}."

    stage = "research"
    if year >= 2023:
        stage = "deployment"
    elif year >= 2021:
        stage = "pilot"

    return {
        "doc_id": doc_id,
        "technology_topic": topic,
        "raw_topic_text": raw,
        "case_type": "current",
        "source_type": "patent",
        "source_title": title,
        "source_org": "USPTO",
        "year": year,
        "date": f"{year}-06-15",
        "url": "",
        "stage": stage,
        "signal_type": "growth",
        "readiness_signal": 1,
        "city_relevance": 5,
        "evidence_summary": summary,
        "evidence_strength": 3,
        "citation_count": "",
        "notes": "",
    }


def aggregate_scores(docs: list) -> list:
    by_topic = defaultdict(list)
    for d in docs:
        by_topic[d["technology_topic"]].append(d)

    W = {"growth": 0.30, "cross_source": 0.20, "underattention": 0.20, "persistence": 0.15, "city_relevance": 0.15}
    results = []

    for topic, group in sorted(by_topic.items()):
        n = len(group)
        sources = [d["source_type"] for d in group]
        source_diversity = len(set(sources))
        cross = min(5, 1 + (source_diversity - 1) * 1.25) if source_diversity else 1

        years = [int(d["year"]) for d in group if str(d.get("year", "")).isdigit()]
        year_span = max(years) - min(years) + 1 if years else 0
        persistence = min(5, 1 + year_span * 0.5) if year_span else 3

        recent = sum(1 for y in years if y >= 2023)
        older = sum(1 for y in years if y < 2023)
        growth = 4.5 if older == 0 and recent >= 2 else min(5, 1 + (recent / (older + 0.01)) * 1.5) if years else 3.5

        foundation = sum(1 for s in sources if s in ["patent", "company", "hiring", "report", "official"])
        hype = sum(1 for s in sources if s in ["news", "forum"])
        underattention = min(5, (foundation + 1) / (hype + 1)) if n else 3

        def _num(v):
            try:
                return float(v) if v not in (None, "") else 3
            except (ValueError, TypeError):
                return 3

        city_rel = sum(_num(d.get("city_relevance")) for d in group) / n if n else 3
        city_rel = min(5, max(1, city_rel))

        readiness_ones = sum(1 for d in group if d.get("readiness_signal") in (1, "1", True))
        deploy_stages = ["deployment", "policy", "standardization", "commercialization"]
        deploy_count = sum(1 for d in group if str(d.get("stage", "")).lower() in deploy_stages)
        readiness = min(5, 1 + (readiness_ones / n) * 2 + (deploy_count / n) * 2) if n else 3.5

        total = (
            W["growth"] * growth
            + W["cross_source"] * cross
            + W["underattention"] * min(underattention, 5)
            + W["persistence"] * min(persistence, 5)
            + W["city_relevance"] * min(city_rel, 5)
        )

        results.append({
            "technology_topic": topic,
            "case_type": "current",
            "doc_count": n,
            "source_diversity": source_diversity,
            "growth_score": round(growth, 1),
            "cross_source_score": round(cross, 1),
            "readiness_score": round(readiness, 1),
            "city_relevance_score": round(city_rel, 1),
            "underattention_score": round(min(5, underattention), 1),
            "persistence_score": round(min(5, persistence), 1),
            "total_score": round(total, 2),
            "one_line_reason": f"{n} docs, {source_diversity} source types",
        })

    results.sort(key=lambda r: r["total_score"], reverse=True)
    return results


def main():
    path = BENCHMARK_DIR / "benchmark_topics_api_data.json"
    if not path.exists():
        print(f"Missing {path}")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    documents = []
    doc_counter = 0

    for topic_data in data.get("topics", []):
        topic_name = topic_data["topic_name"]
        trends = topic_data.get("trends", {})
        years = trends.get("years", [])
        counts = trends.get("counts", [])

        for year, count in zip(years, counts):
            for i in range(count):
                doc = make_synthetic_doc(f"DOC_{doc_counter:05d}", topic_name, year, i)
                documents.append(doc)
                doc_counter += 1

    if not documents:
        print("No documents generated. Check benchmark_topics_api_data.json")
        return

    cols = list(documents[0].keys())
    with open(DOCUMENTS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(documents)

    scores = aggregate_scores(documents)
    score_cols = [
        "technology_topic", "case_type", "doc_count", "source_diversity",
        "growth_score", "cross_source_score", "readiness_score", "city_relevance_score",
        "impact_proxy_score", "underattention_score", "persistence_score",
        "total_score", "one_line_reason",
    ]
    for row in scores:
        row["impact_proxy_score"] = ""
    with open(TECHNOLOGY_SCORES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=score_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(scores)

    techs = {d["technology_topic"] for d in documents}
    print(f"Wrote {len(documents)} documents -> {DOCUMENTS_CSV}")
    print(f"Technologies: {len(techs)} ({', '.join(sorted(techs))})")
    print(f"\nAggregated scores -> {TECHNOLOGY_SCORES_CSV}")
    for row in scores:
        print(f"  {row['technology_topic']}: {row['total_score']:.2f} (docs: {row['doc_count']})")


if __name__ == "__main__":
    main()
