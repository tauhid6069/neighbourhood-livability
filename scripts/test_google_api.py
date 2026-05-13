from utils.google_api import fetch_google_places

if __name__ == "__main__":
    results = fetch_google_places("cafe in Bondi")
    print(f"Number of results: {len(results)}")

    for place in results[:3]:
        print(place.get("name"), "-", place.get("formatted_address"))