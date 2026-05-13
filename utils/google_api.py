import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")

def fetch_google_places(search_query):
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"

    params = {
        "query": search_query,
        "key": API_KEY
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    print("API KEY LOADED:", "Yes" if API_KEY else "No")
    print("SEARCH QUERY:", search_query)
    print("GOOGLE STATUS:", data.get("status"))
    print("ERROR MESSAGE:", data.get("error_message"))
    print("FULL RESPONSE:", data)

    return data.get("results", [])