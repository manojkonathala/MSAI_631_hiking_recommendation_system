
import requests
from typing import Dict, Any


class WeatherClient:
    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    def get_weather_for_trail(self, lat: float, lon: float) -> Dict[str, Any]:
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": "temperature_2m,precipitation_probability,wind_speed_10m",
            "forecast_days": 1,
            "timezone": "auto",
        }
        try:
            resp = requests.get(self.BASE_URL, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            return {
                "score": 0.5,
                "temp_avg": None,
                "precip_prob_max": None,
                "wind_avg": None,
                "note": f"Weather API error: {exc}",
            }

        hourly = data.get("hourly", {})
        temps = hourly.get("temperature_2m", [])
        precip_probs = hourly.get("precipitation_probability", [])
        winds = hourly.get("wind_speed_10m", [])

        if not temps or not precip_probs or not winds:
            return {
                "score": 0.5,
                "temp_avg": None,
                "precip_prob_max": None,
                "wind_avg": None,
                "note": "Incomplete weather data",
            }

        n = min(12, len(temps), len(precip_probs), len(winds))
        temp_avg = sum(temps[:n]) / n
        precip_prob_max = max(precip_probs[:n])
        wind_avg = sum(winds[:n]) / n

        score = self._compute_weather_score(temp_avg, precip_prob_max, wind_avg)
        return {
            "score": score,
            "temp_avg": temp_avg,
            "precip_prob_max": precip_prob_max,
            "wind_avg": wind_avg,
            "note": "OK",
        }

    @staticmethod
    def _compute_weather_score(temp: float, precip_prob: float, wind: float) -> float:
        if 10 <= temp <= 22:
            temp_factor = 1.0
        elif 0 <= temp < 10 or 22 < temp <= 28:
            temp_factor = 0.7
        else:
            temp_factor = 0.4

        if precip_prob <= 10:
            precip_factor = 1.0
        elif precip_prob <= 40:
            precip_factor = 0.7
        elif precip_prob <= 70:
            precip_factor = 0.4
        else:
            precip_factor = 0.1

        if wind <= 15:
            wind_factor = 1.0
        elif wind <= 30:
            wind_factor = 0.7
        elif wind <= 45:
            wind_factor = 0.4
        else:
            wind_factor = 0.1

        score = 0.4 * temp_factor + 0.4 * precip_factor + 0.2 * wind_factor
        return score
