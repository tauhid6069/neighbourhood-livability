from utils.database import get_connection

def refresh_suburb_metrics():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM suburb_metrics")

    cur.execute("""
        INSERT INTO suburb_metrics (
            state,
            suburb_name,
            cafes_count,
            parks_count,
            wellness_count,
            childcare_count,
            transport_count,
            healthcare_count,
            education_count,
            supermarket_count,
            area_km2,
            cafes_density,
            parks_density,
            wellness_density,
            childcare_density,
            transport_density,
            healthcare_density,
            education_density,
            supermarket_density,
            livability_score
        )

        WITH base AS (
            SELECT
                rp.state,
                rp.suburb_name,

                COUNT(CASE WHEN rp.place_type = 'cafe' THEN 1 END) AS cafes_count,
                COUNT(CASE WHEN rp.place_type = 'park' THEN 1 END) AS parks_count,
                COUNT(CASE WHEN rp.place_type = 'wellness' THEN 1 END) AS wellness_count,
                COUNT(CASE WHEN rp.place_type = 'childcare' THEN 1 END) AS childcare_count,
                COUNT(CASE WHEN rp.place_type = 'transport' THEN 1 END) AS transport_count,
                COUNT(CASE WHEN rp.place_type = 'healthcare' THEN 1 END) AS healthcare_count,
                COUNT(CASE WHEN rp.place_type = 'education' THEN 1 END) AS education_count,
                COUNT(CASE WHEN rp.place_type = 'supermarket' THEN 1 END) AS supermarket_count,

                COALESCE(sr.area_km2, 1) AS area_km2

            FROM raw_places rp
            LEFT JOIN suburb_reference sr
                ON LOWER(rp.state) = LOWER(sr.state)
                AND LOWER(rp.suburb_name) = LOWER(sr.suburb_name)

            GROUP BY rp.state, rp.suburb_name, sr.area_km2
        ),

        density AS (
            SELECT
                *,
                cafes_count::numeric / NULLIF(area_km2, 0) AS cafes_density,
                parks_count::numeric / NULLIF(area_km2, 0) AS parks_density,
                wellness_count::numeric / NULLIF(area_km2, 0) AS wellness_density,
                childcare_count::numeric / NULLIF(area_km2, 0) AS childcare_density,
                transport_count::numeric / NULLIF(area_km2, 0) AS transport_density,
                healthcare_count::numeric / NULLIF(area_km2, 0) AS healthcare_density,
                education_count::numeric / NULLIF(area_km2, 0) AS education_density,
                supermarket_count::numeric / NULLIF(area_km2, 0) AS supermarket_density
            FROM base
        ),

        averages AS (
            SELECT
                AVG(cafes_density) AS avg_cafes,
                AVG(parks_density) AS avg_parks,
                AVG(wellness_density) AS avg_wellness,
                AVG(childcare_density) AS avg_childcare,
                AVG(transport_density) AS avg_transport,
                AVG(healthcare_density) AS avg_healthcare,
                AVG(education_density) AS avg_education,
                AVG(supermarket_density) AS avg_supermarket
            FROM density
        )

        SELECT
            d.state,
            d.suburb_name,
            d.cafes_count,
            d.parks_count,
            d.wellness_count,
            d.childcare_count,
            d.transport_count,
            d.healthcare_count,
            d.education_count,
            d.supermarket_count,
            d.area_km2,

            ROUND(d.cafes_density, 2),
            ROUND(d.parks_density, 2),
            ROUND(d.wellness_density, 2),
            ROUND(d.childcare_density, 2),
            ROUND(d.transport_density, 2),
            ROUND(d.healthcare_density, 2),
            ROUND(d.education_density, 2),
            ROUND(d.supermarket_density, 2),

            ROUND((
                (
                    COALESCE(d.cafes_density / NULLIF(d.cafes_density + a.avg_cafes, 0), 0) * 0.15 +
                    COALESCE(d.parks_density / NULLIF(d.parks_density + a.avg_parks, 0), 0) * 0.15 +
                    COALESCE(d.wellness_density / NULLIF(d.wellness_density + a.avg_wellness, 0), 0) * 0.15 +
                    COALESCE(d.childcare_density / NULLIF(d.childcare_density + a.avg_childcare, 0), 0) * 0.15 +
                    COALESCE(d.transport_density / NULLIF(d.transport_density + a.avg_transport, 0), 0) * 0.15 +
                    COALESCE(d.healthcare_density / NULLIF(d.healthcare_density + a.avg_healthcare, 0), 0) * 0.10 +
                    COALESCE(d.education_density / NULLIF(d.education_density + a.avg_education, 0), 0) * 0.10 +
                    COALESCE(d.supermarket_density / NULLIF(d.supermarket_density + a.avg_supermarket, 0), 0) * 0.05
                ) * 100
            )::numeric, 2) AS livability_score

        FROM density d
        CROSS JOIN averages a
    """)

    conn.commit()
    conn.close()