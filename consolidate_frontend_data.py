"""
Consolidate frontend_data into documents.csv and technology_scores.csv.
- Patents from patents_T001_sample.json through patents_T005_sample.json
- Patents from patents_broad_sample.json, patents_infrastructure_sample.json
- Real news from REAL_NEWS_DOCUMENTS (NSF, STAT, KPMG, IBM, etc.)
"""

import json
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path(__file__).parent
FRONTEND_DATA = BASE / "frontend_data"
DOCUMENTS_CSV = BASE / "documents.csv"
TECHNOLOGY_SCORES_CSV = BASE / "technology_scores.csv"

# Topic mapping: file prefix or key -> CrystalBall technology_topic
TOPIC_MAPPING = {
    "T001": "Infrastructure Digital Twin",
    "T002": "AI Water Leak Detection",
    "T003": "V2G",
    "T004": "Automated Drone Inspection",
    "T005": "Urban Flood Forecasting",
    "infrastructure": "Infrastructure Digital Twin",
    "broad": "Broad Digital Twin",
}

# Raw topic text per technology
RAW_TOPIC_TEXT = {
    "Infrastructure Digital Twin": "digital twin",
    "Broad Digital Twin": "digital twin",
    "AI Water Leak Detection": "leakage detection",
    "V2G": "vehicle to grid",
    "Automated Drone Inspection": "drone inspection",
    "Urban Flood Forecasting": "flood forecasting",
}

# Real news from verified sources (NSF, STAT, KPMG, IBM, etc.)
REAL_NEWS_DOCUMENTS = [
    {"technology_topic": "Broad Digital Twin", "source_type": "official", "source_title": "Digital twins: Virtual models with real-world impacts", "source_org": "NSF", "year": 2026, "date": "2026-02-20", "url": "https://www.nsf.gov/science-matters/digital-twins-virtual-models-real-world-impacts", "stage": "deployment", "city_relevance": 5, "evidence_summary": "NSF: Digital twins are virtual replicas of real-world objects (buildings, traffic networks, organs) enabling low-risk exploration. Applications include city planning, energy distribution, manufacturing, healthcare, and disaster preparedness. NSF investments in mathematics and computing underpin modern digital twin technology."},
    {"technology_topic": "Broad Digital Twin", "source_type": "news", "source_title": "Digital twins in health care: Promising technology still years away", "source_org": "STAT", "year": 2026, "date": "2026-02-24", "url": "https://www.statnews.com/2026/02/24/digital-twins-health-care-hype-reality/", "stage": "research", "city_relevance": 3, "evidence_summary": "STAT: Digital twins for personalized medicine remain a 'Frankensteinian proof of principle.' True implementation in healthcare is years or decades away despite early adopters. AI and new data are pushing the concept closer to reality."},
    {"technology_topic": "Broad Digital Twin", "source_type": "news", "source_title": "NEI Scientists Develop Digital Twin of Eye Cells for AMD Research", "source_org": "Newswise/NIH", "year": 2026, "date": "2026-02-26", "url": "https://www.newswise.com/articles/nei-scientists-develop-digital-twin-of-eye-cells-to-understand-and-treat-age-related-macular-degeneration", "stage": "research", "city_relevance": 3, "evidence_summary": "NIH/NEI: First subcellular-resolution digital twin of retinal pigment epithelial cells. AI-driven atlas enables study of cell polarity in age-related macular degeneration. Platform could transform therapeutic discovery for blinding diseases."},
    {"technology_topic": "Infrastructure Digital Twin", "source_type": "report", "source_title": "Digital twins: Catalyst for transformative infrastructure", "source_org": "KPMG", "year": 2024, "date": "2024-03-01", "url": "https://kpmg.com/ca/en/insights/2024/03/digital-twins.html", "stage": "deployment", "city_relevance": 5, "evidence_summary": "KPMG: Governments achieve ~US$9 ROI per US$1 on digital twins. UK NUAR reports 30:1. Can reduce design costs 50%, cut permitting in half. Digital Twin Victoria, Ontario BBFA show path to maturity. Governments must lead ecosystem."},
    {"technology_topic": "Broad Digital Twin", "source_type": "company", "source_title": "What Is a Digital Twin?", "source_org": "IBM", "year": 2025, "date": "2025-10-17", "url": "https://www.ibm.com/think/topics/digital-twin", "stage": "commercialization", "city_relevance": 4, "evidence_summary": "IBM: Market expected to grow from $24.5B (2025) to $259.3B by 2032. 75% of businesses use digital twins; 92% report >10% ROI. Applications in urban planning, manufacturing, healthcare. Siemens, GE, Nvidia, Bentley, Microsoft offer full suites."},
    {"technology_topic": "Broad Digital Twin", "source_type": "news", "source_title": "Hanshow Showcases Store Digital Twin Solutions at EuroShop 2026", "source_org": "MarTech Cube", "year": 2026, "date": "2026-02-24", "url": "https://www.martechcube.com/hanshow-showcases-its-store-digital-twin-solutions-at-euroshop-2026/", "stage": "commercialization", "city_relevance": 3, "evidence_summary": "Hanshow's NexShelf and Smart Cart create Store Digital Twin for retail. Real-time shelf intelligence, planogram compliance, location-based promotions. Transforms physical stores into digitally mirrored, AI-driven environments."},
    {"technology_topic": "Broad Digital Twin", "source_type": "news", "source_title": "Rohde & Schwarz, NVIDIA Unveil Digital Twin Testbed for AI-RAN at MWC 2026", "source_org": "SatNews", "year": 2026, "date": "2026-02-24", "url": "https://satnews.com/2026/02/24/rohde-schwarz-nvidia-unveil-digital-twin-testbed-for-ai-ran-at-mwc-2026/", "stage": "deployment", "city_relevance": 3, "evidence_summary": "Hardware-in-the-loop digital twin for 5G-Advanced and 6G. Integrates site-specific channel emulation with NVIDIA Sionna. Enables high-fidelity testing of AI-RAN without field deployment. Ray tracing simulates real-world propagation."},
    {"technology_topic": "Broad Digital Twin", "source_type": "company", "source_title": "Samsung to Transition Global Manufacturing Into AI-Driven Factories by 2030", "source_org": "Samsung", "year": 2026, "date": "2026-03-01", "url": "https://samsungmobilepress.com/articles/samsung-electronics-global-manufacturing-ai-driven-factories-2030", "stage": "deployment", "city_relevance": 3, "evidence_summary": "Samsung will implement digital twin-based simulations across manufacturing. Agentic AI for quality control, production, logistics. Humanoid and task-specialized robotics. Digital twin-integrated Environmental Safety Robots. To present at MWC 2026."},
    {"technology_topic": "Broad Digital Twin", "source_type": "news", "source_title": "More than a mirror: How a digital twin turns dynamic data into real-life decisions", "source_org": "UW-Madison Engineering", "year": 2026, "date": "2026-02-16", "url": "https://engineering.wisc.edu/news/more-than-a-mirror-how-a-digital-twin-turns-dynamic-data-into-a-real-life-decision/", "stage": "research", "city_relevance": 4, "evidence_summary": "Harsh Sharma: Digital twins enable predictive maintenance, optimization. NASA used concept in Apollo 13. GE/Rolls-Royce use for engines. BMW for manufacturing. Grand challenge: making them truly predictive beyond training data. Combines data-driven and physics-based methods."},
    {"technology_topic": "Broad Digital Twin", "source_type": "company", "source_title": "Nokia launches Nokia RAN Digital Twin to turbo-charge AI-native 6G", "source_org": "Nokia", "year": 2026, "date": "2026-02-01", "url": "https://www.nokia.com/blog/nokia-launches-nokia-ran-digital-twin-to-turbo-charge-ai-native-6g-powered-by-nvidia-aerial-omniverse-digital-twin/", "stage": "deployment", "city_relevance": 3, "evidence_summary": "Nokia RAN Digital Twin powered by NVIDIA Aerial and Omniverse for AI-native 6G. Enables virtual testing and optimization of radio access networks before physical deployment."},
]


def parse_year(date_str: str) -> str:
    if not date_str:
        return ""
    parts = str(date_str).split("-")
    return parts[0] if parts else ""


def patent_to_document(patent: dict, technology_topic: str, doc_id: str) -> dict:
    title = patent.get("title", "") or ""
    abstract = patent.get("abstract", "") or ""
    date_str = patent.get("date", "") or ""
    year = parse_year(date_str)
    raw_text = RAW_TOPIC_TEXT.get(technology_topic, patent.get("matched_core_terms", "")) or "digital twin"

    summary = title
    if abstract and len(abstract) > 20:
        trunc = abstract[:150].strip() + "..." if len(abstract) > 150 else abstract
        summary = f"{title}. {trunc}"

    stage = "research"
    try:
        y = int(year)
        if y >= 2023:
            stage = "deployment"
        elif y >= 2021:
            stage = "pilot"
    except (ValueError, TypeError):
        pass

    city_rel = 5  # All urban tech
    return {
        "doc_id": doc_id,
        "technology_topic": technology_topic,
        "raw_topic_text": raw_text,
        "case_type": "current",
        "source_type": "patent",
        "source_title": title[:200] if title else "",
        "source_org": "USPTO",
        "year": year,
        "date": date_str,
        "url": "",
        "stage": stage,
        "signal_type": "growth",
        "readiness_signal": 1,
        "city_relevance": city_rel,
        "evidence_summary": summary[:500] if summary else "",
        "evidence_strength": 3,
        "citation_count": "",
        "notes": patent.get("matched_strong_anchors", "") or patent.get("matched_core_terms", ""),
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

        total = W["growth"] * growth + W["cross_source"] * cross + W["underattention"] * min(underattention, 5) + W["persistence"] * min(persistence, 5) + W["city_relevance"] * min(city_rel, 5)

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
    documents = []
    doc_counter = 0
    seen_patent_ids = set()

    # 1. Load patents from T001-T005
    for tid, tech_name in TOPIC_MAPPING.items():
        if tid.startswith("T"):
            path = FRONTEND_DATA / f"patents_{tid}_sample.json"
        else:
            continue
        if not path.exists():
            continue
        with open(path, "r", encoding="utf-8") as f:
            patents = json.load(f)
        for p in patents:
            pid = p.get("patent_id", "")
            if pid and pid in seen_patent_ids:
                continue
            seen_patent_ids.add(pid)
            doc = patent_to_document(p, tech_name, f"DOC_{doc_counter:05d}")
            documents.append(doc)
            doc_counter += 1

    # 2. Load patents_broad_sample and patents_infrastructure_sample (if not fully covered by T001)
    for key, tech_name in [("infrastructure", "Infrastructure Digital Twin"), ("broad", "Broad Digital Twin")]:
        path = FRONTEND_DATA / f"patents_{key}_sample.json"
        if not path.exists():
            continue
        with open(path, "r", encoding="utf-8") as f:
            patents = json.load(f)
        for p in patents:
            pid = p.get("patent_id", "")
            if pid and pid in seen_patent_ids:
                continue
            seen_patent_ids.add(pid)
            doc = patent_to_document(p, tech_name, f"DOC_{doc_counter:05d}")
            documents.append(doc)
            doc_counter += 1

    # 3. Add real news documents
    for r in REAL_NEWS_DOCUMENTS:
        doc = {
            "doc_id": f"DOC_{doc_counter:05d}",
            "technology_topic": r["technology_topic"],
            "raw_topic_text": "digital twin",
            "case_type": "current",
            "source_type": r["source_type"],
            "source_title": f"{r['source_title']} - {r['year']}",
            "source_org": r["source_org"],
            "year": r["year"],
            "date": r["date"],
            "url": r.get("url", ""),
            "stage": r["stage"],
            "signal_type": "growth",
            "readiness_signal": 1,
            "city_relevance": r["city_relevance"],
            "evidence_summary": r["evidence_summary"],
            "evidence_strength": 3,
            "citation_count": "",
            "notes": "",
        }
        documents.append(doc)
        doc_counter += 1

    if not documents:
        print("No documents to write. Check frontend_data/*.json")
        return

    cols = list(documents[0].keys())
    with open(DOCUMENTS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(documents)

    scores = aggregate_scores(documents)
    score_cols = ["technology_topic", "case_type", "doc_count", "source_diversity",
                  "growth_score", "cross_source_score", "readiness_score", "city_relevance_score",
                  "impact_proxy_score", "underattention_score", "persistence_score",
                  "total_score", "one_line_reason"]
    for row in scores:
        row["impact_proxy_score"] = ""
    with open(TECHNOLOGY_SCORES_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=score_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(scores)

    techs = {d["technology_topic"] for d in documents}
    sources = {d["source_type"] for d in documents}

    print(f"Wrote {len(documents)} documents -> {DOCUMENTS_CSV}")
    print(f"Technologies: {len(techs)} ({', '.join(sorted(techs))})")
    print(f"Source types: {len(sources)} ({', '.join(sorted(sources))})")
    print(f"\nAggregated scores -> {TECHNOLOGY_SCORES_CSV}")
    for row in scores:
        print(f"  {row['technology_topic']}: {row['total_score']:.2f} (docs: {row['doc_count']})")


if __name__ == "__main__":
    main()
