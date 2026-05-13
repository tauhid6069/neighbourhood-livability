import json

from utils.database import get_connection

# List of sample suburbs
suburbs = ["Bondi", "Parramatta"]

# Sample place types for testing
place_types = ["cafe", "park", "wellness", "childcare", "transport"]

conn = get_connection()
cur = conn.cursor()

for suburb in suburbs:
    for place_type in place_types:
        # Insert 1-3 sample places for each type
        for i in range(2):
            sample_place = {"name": f"{place_type} {i+1} in {suburb}"}
            cur.execute("""
                INSERT INTO raw_places (suburb_name, place_type, raw_json)
                VALUES (%s, %s, %s)
            """, (suburb, place_type, json.dumps(sample_place)))

conn.commit()
conn.close()
print("Sample data inserted successfully!")