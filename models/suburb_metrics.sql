SELECT
    suburb_name,
    COUNT(CASE WHEN place_type = 'cafe' THEN 1 END) AS cafes_count
FROM raw_places
GROUP BY suburb_name