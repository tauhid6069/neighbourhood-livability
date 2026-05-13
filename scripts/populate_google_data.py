import json
from utils.database import get_connection
from utils.google_api import fetch_google_places

METRIC_QUERIES = {
    "cafe": [
        "cafe in {suburb} {state} Australia",
        "coffee shop in {suburb} {state} Australia"
    ],
    "park": [
        "park in {suburb} {state} Australia",
        "garden in {suburb} {state} Australia"
    ],
    "wellness": [
        "gym in {suburb} {state} Australia",
        "yoga studio in {suburb} {state} Australia",
        "sports complex in {suburb} {state} Australia"
    ],
    "childcare": [
        "child care in {suburb} {state} Australia",
        "preschool in {suburb} {state} Australia"
    ],
    "transport": [
        "train station in {suburb} {state} Australia",
        "tram stop in {suburb} {state} Australia",
        "bus stop in {suburb} {state} Australia",
        "transit station in {suburb} {state} Australia"
    ],
    "healthcare": [
        "hospital in {suburb} {state} Australia",
        "medical clinic in {suburb} {state} Australia",
        "pharmacy in {suburb} {state} Australia"
    ],
    "education": [
        "primary school in {suburb} {state} Australia",
        "high school in {suburb} {state} Australia",
        "library in {suburb} {state} Australia"
    ],
    "supermarket": [
        "supermarket in {suburb} {state} Australia",
        "grocery store in {suburb} {state} Australia"
    ]
}

def insert_google_data_for_suburb(state, suburb):
    conn = get_connection()
    cur = conn.cursor()

    for metric_type, queries in METRIC_QUERIES.items():
        for query_template in queries:
            search_query = query_template.format(suburb=suburb, state=state)
            results = fetch_google_places(search_query)

            print(f"Query: {search_query} -> {len(results)} results")

            for place in results:
                place_id = place.get("place_id")
                if not place_id:
                    continue

                cur.execute(
                    """
                    INSERT INTO raw_places (state, suburb_name, place_id, place_type, raw_json)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT ON CONSTRAINT raw_places_unique DO NOTHING
                    """,
                    (state, suburb, place_id, metric_type, json.dumps(place))
                )

    conn.commit()
    conn.close()
    print(f"Inserted Google Places data for {suburb}, {state}")

if __name__ == "__main__":
    insert_google_data_for_suburb("NSW", "Bondi")
    insert_google_data_for_suburb("NSW", "Parramatta")