
import json
from pathlib import Path
from typing import List, Dict, Any

DIFFICULTY_ORDER = ["easy", "moderate", "hard"]


def load_trails(path: str = "trails.json") -> List[Dict[str, Any]]:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def difficulty_match(user_pref: str, trail_diff: str) -> float:
    user_pref = user_pref.lower()
    trail_diff = trail_diff.lower()
    if user_pref not in DIFFICULTY_ORDER or trail_diff not in DIFFICULTY_ORDER:
        return 0.5
    user_idx = DIFFICULTY_ORDER.index(user_pref)
    trail_idx = DIFFICULTY_ORDER.index(trail_diff)
    diff = abs(user_idx - trail_idx)
    if diff == 0:
        return 1.0
    elif diff == 1:
        return 0.7
    else:
        return 0.3


def duration_match(user_min: float, user_max: float, trail_duration: float) -> float:
    if user_min <= trail_duration <= user_max:
        return 1.0
    if trail_duration < user_min:
        diff = user_min - trail_duration
    else:
        diff = trail_duration - user_max
    score = max(0.1, 1.0 - diff / max(user_max, 1.0))
    return score


def tag_match_score(user_tags: List[str], trail_tags: List[str]) -> float:
    if not user_tags:
        return 0.5
    user_set = {t.lower() for t in user_tags}
    trail_set = {t.lower() for t in trail_tags}
    matches = user_set.intersection(trail_set)
    if not matches:
        return 0.2
    return len(matches) / len(user_set)


def base_trail_score(
    trail: Dict[str, Any],
    difficulty_pref: str,
    min_hours: float,
    max_hours: float,
    preferred_tags: List[str],
) -> float:
    d_score = difficulty_match(difficulty_pref, trail.get("difficulty", ""))
    dur_score = duration_match(min_hours, max_hours, trail.get("duration_hours", 0))
    tag_score = tag_match_score(preferred_tags, trail.get("tags", []))
    return 0.4 * d_score + 0.3 * dur_score + 0.3 * tag_score


def recommend_trails(
    trails: List[Dict[str, Any]],
    weather_scores: Dict[int, Dict[str, float]],
    difficulty_pref: str,
    min_hours: float,
    max_hours: float,
    preferred_tags: List[str],
    top_k: int = 5,
) -> List[Dict[str, Any]]:
    results = []
    for trail in trails:
        trail_id = trail.get("id")
        base_score = base_trail_score(trail, difficulty_pref, min_hours, max_hours, preferred_tags)
        w_info = weather_scores.get(trail_id, {})
        weather_score = w_info.get("score", 0.5)
        final_score = 0.6 * base_score + 0.4 * weather_score
        results.append({
            "trail": trail,
            "base_score": base_score,
            "weather_score": weather_score,
            "final_score": final_score,
            "weather_info": w_info,
        })
    results.sort(key=lambda x: x["final_score"], reverse=True)
    return results[:top_k]
