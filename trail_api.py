
import requests
from typing import List, Dict, Any


BASE_URL = "https://prescriptiontrails.org/api/filter/"


def _difficulty_label(level: int) -> str:
    try:
        level = int(level)
    except (TypeError, ValueError):
        level = 2
    if level <= 1:
        return "easy"
    if level == 2:
        return "moderate"
    return "hard"


def _estimate_distance_km(trail: Dict[str, Any]) -> float:
    loops = trail.get("loops") or {}
    miles = 0.0
    for _, loop in loops.items():
        try:
            d = float(loop.get("distance", 0) or 0)
        except (TypeError, ValueError):
            d = 0.0
        miles = max(miles, d)
    if miles == 0.0:
        miles = 1.0
    return round(miles * 1.60934, 2)


def fetch_trails_by_city(
    city: str,
    offset: int = 0,
    count: int = 20,
) -> List[Dict[str, Any]]:
    params = {
        "by": "city",
        "city": city,
        "offset": offset,
        "count": count,
    }
    resp = requests.get(BASE_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    trails_raw = data.get("trails", [])
    normalized: List[Dict[str, Any]] = []

    for t in trails_raw:
        t_id = t["id"]
        name = t["name"]
        lat = float(t["lat"])
        lon = float(t["lng"])
        diff_level = t.get("difficulty", 2)

        distance_km = _estimate_distance_km(t)
        duration_hours = max(0.5, distance_km / 4.0)

        tags = []
        desc = (t.get("desc") or "").lower()
        if "view" in desc:
            tags.append("views")
        if "park" in desc:
            tags.append("park")
        if "dog" in desc:
            tags.append("dog-friendly")

        normalized.append(
            {
                "id": t_id,
                "name": name,
                "latitude": lat,
                "longitude": lon,
                "distance_km": distance_km,
                "elevation_m": 0,
                "difficulty": _difficulty_label(diff_level),
                "duration_hours": round(duration_hours, 1),
                "tags": tags,
            }
        )

    return normalized
