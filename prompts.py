"""
LLM Extraction and Topic Normalization Prompts
Based on the technology forecasting data schema
"""

EXTRACTION_PROMPT = """You are an information extraction assistant for technology forecasting.
Your task is to read one document snippet and extract structured signals about a technology topic.

Return a JSON object with the following fields:
{
  "technology_topic": "",
  "raw_topic_text": "",
  "source_type": "",
  "stage": "",
  "signal_type": "",
  "readiness_signal": 0,
  "city_relevance": 1,
  "evidence_summary": "",
  "evidence_strength": 1
}

Definitions:
- technology_topic: normalized topic name, e.g., "Broad Digital Twin", "Infrastructure Digital Twin"
- raw_topic_text: the exact phrase or closest phrase in the text
- source_type: choose one from ["paper", "patent", "news", "official", "company", "report", "forum", "hiring"]
- stage: choose one from ["research", "pilot", "deployment", "policy", "standardization", "commercialization"]
- signal_type: choose one from ["novelty", "growth", "readiness", "impact", "adoption", "policy"]
- readiness_signal: 1 if the text indicates movement toward real-world adoption, such as pilot, standard, policy support, deployment, or commercialization; otherwise 0
- city_relevance: integer from 1 to 5, where 5 means highly relevant to smart city / urban infrastructure / public services
- evidence_summary: 1-2 sentences summarizing what this document suggests about the technology
- evidence_strength: integer from 1 to 3, where 3 means strong evidence of important progress or adoption

Important rules:
1. Be conservative. Do not overstate readiness.
2. If the text is only conceptual or exploratory, mark stage as "research" and readiness_signal as 0.
3. If the text mentions a city pilot, utility deployment, standard, government support, or product launch, readiness_signal should usually be 1.
4. Return valid JSON only.

Document text:
[PASTE TEXT HERE]
"""

TOPIC_NORMALIZATION_PROMPT = """You are helping normalize different names for the same technology topic.
Given a technology phrase, map it to one standardized technology topic name.

Choose the closest standardized topic from this list:
- EV Charging
- Telemedicine
- Digital Twin
- Broad Digital Twin
- Infrastructure Digital Twin
- AI Water Leak Detection
- V2G
- Automated Drone Inspection
- Urban Flood Forecasting

Return only the standardized topic name, nothing else.

Input phrase: [PHRASE]
"""

# Domain options for demo flow (CrystalBall theme)
DEMO_DOMAINS = [
    "Energy",
    "Water",
    "Mobility",
    "Infrastructure",
    "Climate Resilience",
]

# Radar Levels (CrystalBall style) - score thresholds on 0-1 scale
RADAR_LEVELS = {
    "Invest": (0.80, 1.00),      # score >= 0.80
    "Pilot": (0.60, 0.80),       # 0.60 <= score < 0.80
    "Watch Closely": (0.40, 0.60),  # 0.40 <= score < 0.60
    "Monitor": (0.00, 0.40),     # score < 0.40
}

# Technology descriptions for the UI
TECHNOLOGY_CONTENT = {
    "EV Charging": {
        "why_now": "Benchmark topic: 2,290 patents (2001–2025), peak 294 in 2024. Patents & policy first, then media & market surge.",
        "suggested_action": "Monitor charging infrastructure pilots; align with utility and fleet partners.",
    },
    "Telemedicine": {
        "why_now": "Benchmark topic: 275 patents (2001–2025), peak 39 in 2022. Patents, pilots, policy before pandemic surge.",
        "suggested_action": "Assess telehealth integration with municipal health services.",
    },
    "Digital Twin": {
        "why_now": "Benchmark topic: 421 patents (2018–2025), peak 131 in 2024. Industry adoption before smart city adoption.",
        "suggested_action": "Pilot digital twin for one asset (building, utility, or transport corridor).",
    },
    "Broad Digital Twin": {
        "why_now": "Patent activity in digital twin technologies has surged (393 patents 2018–2025, peak 123 in 2024). Broad applications span manufacturing, healthcare, and industrial systems.",
        "suggested_action": "Monitor cross-sector adoption; identify use cases relevant to city operations.",
    },
    "Infrastructure Digital Twin": {
        "why_now": "Infrastructure-specific digital twin patents are growing (39 patents, 2021–2025). Focus on roads, tunnels, buildings, and utility networks—directly relevant to smart cities.",
        "suggested_action": "Pilot in one infrastructure asset (bridge, utility tunnel, or building) with measurable ROI.",
    },
    "AI Water Leak Detection": {
        "why_now": "AI-based water leak detection patents grew strongly (1,398 total, peak 120 in 2024). Sensors, flow monitoring, and ML for pipe networks—critical for municipal water utilities.",
        "suggested_action": "Evaluate AI leak detection pilots with water utilities; compare ROI vs. traditional acoustic surveys.",
    },
    "V2G": {
        "why_now": "Vehicle-to-grid (V2G) patents span 2003–2025 (76 total). EV batteries as grid assets for demand response and renewables integration—high relevance for city energy planning.",
        "suggested_action": "Monitor V2G pilots and standards; assess grid readiness for bidirectional charging.",
    },
    "Automated Drone Inspection": {
        "why_now": "Drone-based infrastructure inspection patents (12, 2014–2025). Bridges, pipelines, rooftops—reduces costs and risk vs. manual inspection.",
        "suggested_action": "Pilot drone inspection for bridges or critical infrastructure; align with aviation regulations.",
    },
    "Urban Flood Forecasting": {
        "why_now": "Urban flood forecasting patents (19, 2004–2024). Real-time sensors, runoff models, and early warning—direct climate resilience application for cities.",
        "suggested_action": "Integrate flood forecasting into emergency response and urban planning; link with drainage assets.",
    },
}

# Recommendation actions for cities (CrystalBall Action Panel)
RECOMMENDATION_ACTIONS = ["Monitor", "Watch Closely", "Pilot", "Invest"]


def get_radar_level(total_score: float) -> str:
    """Map total_score (1-5 scale) to CrystalBall Radar Level."""
    if total_score is None or (isinstance(total_score, float) and total_score != total_score):
        return "Monitor"
    # Normalize 1-5 to 0-1 (1->0, 5->1)
    norm = min(1.0, max(0.0, (float(total_score) - 1) / 4))
    if norm >= 0.80:
        return "Invest"
    if norm >= 0.60:
        return "Pilot"
    if norm >= 0.40:
        return "Watch Closely"
    return "Monitor"

# Tech -> domain mapping for demo flow
TECH_TO_DOMAIN = {
    "EV Charging": "Energy",
    "Telemedicine": "Infrastructure",
    "Digital Twin": "Infrastructure",
    "Broad Digital Twin": "Infrastructure",
    "Infrastructure Digital Twin": "Infrastructure",
    "AI Water Leak Detection": "Water",
    "V2G": "Energy",
    "Automated Drone Inspection": "Infrastructure",
    "Urban Flood Forecasting": "Climate Resilience",
}

# Historical backtest examples (from advanced doc)
BACKTEST_EXAMPLES = [
    {"tech": "EV Charging", "pattern": "Patents & policy first, then media & market surge"},
    {"tech": "Telemedicine", "pattern": "Patents, pilots, policy before pandemic surge"},
    {"tech": "Generative AI", "pattern": "Papers, open source, hiring before mainstream hype"},
    {"tech": "Digital Twin", "pattern": "Industry adoption before smart city adoption"},
]
