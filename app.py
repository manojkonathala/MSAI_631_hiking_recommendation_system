
import streamlit as st

from recommender import recommend_trails
from weather import WeatherClient
from trail_api import fetch_trails_by_city


st.set_page_config(
    page_title="Hiking Recommender",
    page_icon="🥾",
    layout="wide",
)

st.title("🥾 Hiking Recommendation System with Weather Forecast")
st.write(
    "This app recommends walking/hiking trails based on your preferences, "
    "using live trail data from the PrescriptionTrails API (New Mexico) "
    "and weather from the free Open-Meteo API."
)

st.sidebar.header("Location")
city = st.sidebar.text_input(
    "City (New Mexico areas work best, e.g., Albuquerque, Rio Rancho):",
    value="Albuquerque",
)

st.sidebar.header("Trail Preferences")

difficulty = st.sidebar.selectbox(
    "Preferred difficulty",
    options=["easy", "moderate", "hard"],
    index=1,
)

min_hours = st.sidebar.slider(
    "Minimum hiking time (hours)",
    min_value=0.5,
    max_value=10.0,
    value=1.0,
    step=0.5,
)

max_hours = st.sidebar.slider(
    "Maximum hiking time (hours)",
    min_value=min_hours,
    max_value=12.0,
    value=3.0,
    step=0.5,
)

default_tags = ["views", "park", "dog-friendly"]
preferred_tags = st.sidebar.multiselect(
    "Preferred features (optional)",
    options=default_tags,
    default=["views"],
)

top_k = st.sidebar.slider(
    "Number of recommendations",
    min_value=1,
    max_value=10,
    value=5,
)

st.sidebar.write("---")
fetch_button = st.sidebar.button("🔍 Find Hikes")

if fetch_button:
    if not city.strip():
        st.error("Please enter a city name.")
    else:
        with st.spinner("Fetching trails and weather..."):
            try:
                trails = fetch_trails_by_city(city.strip(), count=50)
            except Exception as e:
                st.error(f"Error fetching trails from PrescriptionTrails API: {e}")
                trails = []

            if not trails:
                st.warning(
                    "No trails found for this city. "
                    "Try another New Mexico city or check your spelling."
                )
            else:
                weather_client = WeatherClient()
                weather_scores = {}
                for trail in trails:
                    t_id = trail["id"]
                    w_info = weather_client.get_weather_for_trail(
                        trail["latitude"], trail["longitude"]
                    )
                    weather_scores[t_id] = w_info

                results = recommend_trails(
                    trails=trails,
                    weather_scores=weather_scores,
                    difficulty_pref=difficulty,
                    min_hours=min_hours,
                    max_hours=max_hours,
                    preferred_tags=preferred_tags,
                    top_k=top_k,
                )

        st.subheader("Recommended Hikes")
        if not trails:
            st.stop()

        if not results:
            st.info(
                "Trails were found, but none matched your time/difficulty filters. "
                "Try relaxing them."
            )
        else:
            for item in results:
                trail = item["trail"]
                w = item["weather_info"]

                base_score = item["base_score"]
                weather_score = item["weather_score"]
                final_score = item["final_score"]

                with st.container():
                    st.markdown(f"### {trail['name']}")
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.write(f"**Difficulty:** {trail['difficulty'].title()}")
                        st.write(f"**Distance:** {trail['distance_km']} km")
                        st.write(f"**Estimated duration:** {trail['duration_hours']} h")
                        st.write(f"**Elevation gain:** {trail['elevation_m']} m (not provided by API)")

                    with col2:
                        st.write("**Trail features:**")
                        st.write(", ".join(trail.get("tags", [])) or "_None listed_")
                        st.write("**Scores:**")
                        st.write(f"- Base score: `{base_score:.2f}`")
                        st.write(f"- Weather score: `{weather_score:.2f}`")
                        st.write(f"- Final score: `{final_score:.2f}`")

                    with col3:
                        st.write("**Weather (next ~12h)**")
                        if w.get("temp_avg") is not None:
                            st.write(f"- Avg temp: {w['temp_avg']:.1f} °C")
                            st.write(f"- Max precip prob: {w['precip_prob_max']} %")
                            st.write(f"- Avg wind: {w['wind_avg']:.1f} km/h")
                        else:
                            st.write("_Weather data unavailable_")
                        st.caption(w.get("note", ""))

                    st.write("---")
else:
    st.info(
        "Enter a city in New Mexico (e.g., Albuquerque), adjust your preferences in the sidebar, "
        "then click **“🔍 Find Hikes”** to see recommendations."
    )
