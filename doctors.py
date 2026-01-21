# backend/doctors.py

"""
Doctor platform link provider for India.

IMPORTANT:
- This module does NOT recommend doctors.
- It only provides links to trusted platforms
  for consultation based on location.
- No medical decision-making is done here.
"""

from typing import List, Dict


# Supported locations (extendable)
STATE_CITY_MAP = {
    "telangana": {
        "hyderabad": "https://www.practo.com/hyderabad/general-physician"
    },
    "andhra pradesh": {
        "vijayawada": "https://www.practo.com/vijayawada/general-physician",
        "visakhapatnam": "https://www.practo.com/visakhapatnam/general-physician"
    },
    "tamil nadu": {
        "chennai": "https://www.practo.com/chennai/general-physician",
        "coimbatore": "https://www.practo.com/coimbatore/general-physician"
    },
    "karnataka": {
        "bangalore": "https://www.practo.com/bangalore/general-physician",
        "bengaluru": "https://www.practo.com/bangalore/general-physician"
    },
    "kerala": {
        "kochi": "https://www.practo.com/kochi/general-physician",
        "trivandrum": "https://www.practo.com/thiruvananthapuram/general-physician"
    },
    "maharashtra": {
        "mumbai": "https://www.practo.com/mumbai/general-physician",
        "pune": "https://www.practo.com/pune/general-physician"
    }
}


def detect_location(query: str):
    """
    Detects city/state keywords from user query.
    Returns (state, city) or (None, None)
    """
    q = query.lower()

    for state, cities in STATE_CITY_MAP.items():
        if state in q:
            return state, None
        for city in cities:
            if city in q:
                return state, city

    return None, None


def get_doctor_links(query: str) -> List[Dict]:
    """
    Returns doctor platform links based on detected location.
    """
    state, city = detect_location(query)
    links = []

    # City-specific links
    if state and city:
        links.append({
            "platform": "Practo",
            "title": f"General Physicians in {city.title()}",
            "url": STATE_CITY_MAP[state][city]
        })

        links.append({
            "platform": "Apollo 24/7",
            "title": f"Doctors in {state.title()}",
            "url": "https://www.apollo247.com/specialties/general-physician"
        })

    # State-only links
    elif state:
        links.append({
            "platform": "Practo",
            "title": f"General Physicians in {state.title()}",
            "url": f"https://www.practo.com/{state.replace(' ', '-')}/general-physician"
        })

        links.append({
            "platform": "Apollo 24/7",
            "title": f"Doctors in {state.title()}",
            "url": "https://www.apollo247.com/specialties/general-physician"
        })

    # Fallback: India-wide
    else:
        links.append({
            "platform": "Practo",
            "title": "General Physicians in India",
            "url": "https://www.practo.com/general-physician"
        })

        links.append({
            "platform": "Apollo 24/7",
            "title": "Consult Doctors Online (India)",
            "url": "https://www.apollo247.com/specialties/general-physician"
        })

    return links
