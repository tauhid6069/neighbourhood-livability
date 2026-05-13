CREATE TABLE IF NOT EXISTS raw_places (
    id SERIAL PRIMARY KEY,
    suburb_name TEXT NOT NULL,
    place_id TEXT,
    place_type TEXT NOT NULL,
    raw_json JSONB,
    inserted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS suburb_metrics (
    id SERIAL PRIMARY KEY,
    suburb_name TEXT UNIQUE NOT NULL,
    cafes_count INTEGER DEFAULT 0,
    parks_count INTEGER DEFAULT 0,
    wellness_count INTEGER DEFAULT 0,
    childcare_count INTEGER DEFAULT 0,
    transport_count INTEGER DEFAULT 0,
    livability_score NUMERIC,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);