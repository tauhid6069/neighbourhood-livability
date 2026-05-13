import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium

from utils.database import get_connection, suburb_exists
from scripts.populate_google_data import insert_google_data_for_suburb
from utils.transformations import refresh_suburb_metrics

st.set_page_config(
    page_title="Neighbourhood Livability Index",
    layout="wide"
)

st.title("Neighbourhood Livability Index")
st.write("Compare suburbs based on lifestyle infrastructure")

if "metrics_df" not in st.session_state:
    st.session_state.metrics_df = None

if "places_df" not in st.session_state:
    st.session_state.places_df = None

if "selected_state" not in st.session_state:
    st.session_state.selected_state = "NSW"

if "selected_suburb1" not in st.session_state:
    st.session_state.selected_suburb1 = ""

if "selected_suburb2" not in st.session_state:
    st.session_state.selected_suburb2 = ""

states = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "ACT", "NT"]

with st.form("filter_form"):
    selected_state = st.selectbox(
        "Select State",
        states,
        index=states.index(st.session_state.selected_state)
    )

    col1, col2 = st.columns(2)

    with col1:
        suburb1 = st.text_input(
            "Suburb 1",
            value=st.session_state.selected_suburb1
        ).strip()

    with col2:
        suburb2 = st.text_input(
            "Suburb 2",
            value=st.session_state.selected_suburb2
        ).strip()

    submitted = st.form_submit_button("Compare Suburbs")

if submitted:
    if not suburb1 or not suburb2:
        st.warning("Please enter both suburbs.")
    elif suburb1.lower() == suburb2.lower():
        st.warning("Please enter two different suburbs.")
    else:
        with st.spinner("Checking database and preparing comparison..."):
            if not suburb_exists(selected_state, suburb1):
                st.info(f"Fetching Google Places data for {suburb1}, {selected_state}...")
                insert_google_data_for_suburb(selected_state, suburb1)

            if not suburb_exists(selected_state, suburb2):
                st.info(f"Fetching Google Places data for {suburb2}, {selected_state}...")
                insert_google_data_for_suburb(selected_state, suburb2)

            refresh_suburb_metrics()

            conn = get_connection()

            metrics_query = """
                SELECT state, suburb_name, area_km2,
                       cafes_count, parks_count, wellness_count,
                       childcare_count, transport_count, healthcare_count,
                       education_count, supermarket_count,
                       cafes_density, parks_density, wellness_density,
                       childcare_density, transport_density, healthcare_density,
                       education_density, supermarket_density,
                       livability_score
                FROM suburb_metrics
                WHERE LOWER(state) = LOWER(%s)
                AND LOWER(suburb_name) IN (LOWER(%s), LOWER(%s))
            """

            places_query = """
                SELECT state, suburb_name, place_type, raw_json
                FROM raw_places
                WHERE LOWER(state) = LOWER(%s)
                AND LOWER(suburb_name) IN (LOWER(%s), LOWER(%s))
            """

            metrics_df = pd.read_sql(
                metrics_query,
                conn,
                params=(selected_state, suburb1, suburb2)
            )

            places_df = pd.read_sql(
                places_query,
                conn,
                params=(selected_state, suburb1, suburb2)
            )

            conn.close()

            st.session_state.metrics_df = metrics_df
            st.session_state.places_df = places_df
            st.session_state.selected_state = selected_state
            st.session_state.selected_suburb1 = suburb1
            st.session_state.selected_suburb2 = suburb2

df = st.session_state.metrics_df
places_df = st.session_state.places_df

metric_density_cols = [
    "cafes_density",
    "parks_density",
    "wellness_density",
    "childcare_density",
    "transport_density",
    "healthcare_density",
    "education_density",
    "supermarket_density"
]

metric_count_cols = [
    "cafes_count",
    "parks_count",
    "wellness_count",
    "childcare_count",
    "transport_count",
    "healthcare_count",
    "education_count",
    "supermarket_count"
]

metric_label_map = {
    "cafes_density": "Cafes / km²",
    "parks_density": "Parks / km²",
    "wellness_density": "Wellness / km²",
    "childcare_density": "Childcare / km²",
    "transport_density": "Transport / km²",
    "healthcare_density": "Healthcare / km²",
    "education_density": "Education / km²",
    "supermarket_density": "Supermarkets / km²",
    "cafes_count": "Cafes",
    "parks_count": "Parks",
    "wellness_count": "Wellness",
    "childcare_count": "Childcare",
    "transport_count": "Transport",
    "healthcare_count": "Healthcare",
    "education_count": "Education",
    "supermarket_count": "Supermarkets"
}

if df is not None:
    if df.empty:
        st.warning("No data found.")
    else:
        tab1, tab2, tab3, tab4 = st.tabs([
            "Overview",
            "Metric Comparison",
            "Amenity Mix",
            "Map"
        ])

        with tab1:
            st.subheader("Livability Index Summary")

            gauge_cols = st.columns(len(df))

            for i, (_, row) in enumerate(df.iterrows()):
                with gauge_cols[i]:
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=float(row["livability_score"]),
                        title={"text": f"{row['suburb_name']} Livability Index"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "royalblue"}
                        }
                    ))

                    fig_gauge.update_layout(height=280)
                    st.plotly_chart(fig_gauge, use_container_width=True)

                    total_amenities = int(row[metric_count_cols].sum())
                    st.metric(
                        label="Total Amenities",
                        value=total_amenities
                    )

            if len(df) == 2:
                winner = df.sort_values("livability_score", ascending=False).iloc[0]
                loser = df.sort_values("livability_score", ascending=False).iloc[1]

                st.success(
                    f"Top performing suburb: **{winner['suburb_name']}** "
                    f"with a livability score of **{winner['livability_score']:.2f} / 100**"
                )

                st.write(
                    f"**{winner['suburb_name']}** performs better overall than "
                    f"**{loser['suburb_name']}** based on density-weighted amenity access."
                )

            st.subheader("Winner by Metric")

            winner_rows = []

            for metric in metric_density_cols:
                winner_row = df.loc[df[metric].idxmax()]
                winner_rows.append({
                    "Metric": metric_label_map[metric],
                    "Winner": winner_row["suburb_name"],
                    "Value": round(float(winner_row[metric]), 2)
                })

            winner_df = pd.DataFrame(winner_rows)
            st.dataframe(winner_df, use_container_width=True)

            st.subheader("Comparison Table")
            st.dataframe(df, use_container_width=True)

        with tab2:
            st.subheader("Grouped Bar Chart")

            chart_df = df.melt(
                id_vars="suburb_name",
                value_vars=metric_density_cols,
                var_name="metric",
                value_name="value"
            )

            chart_df["metric"] = chart_df["metric"].map(metric_label_map)

            fig_bar = px.bar(
                chart_df,
                x="metric",
                y="value",
                color="suburb_name",
                barmode="group",
                title="Suburb Comparison by Amenity Density"
            )

            st.plotly_chart(fig_bar, use_container_width=True)

            st.subheader("Radar Chart")

            fig_radar = go.Figure()

            radar_labels = [metric_label_map[m] for m in metric_density_cols]

            for _, row in df.iterrows():
                fig_radar.add_trace(go.Scatterpolar(
                    r=[row[m] for m in metric_density_cols],
                    theta=radar_labels,
                    fill="toself",
                    name=row["suburb_name"]
                ))

            fig_radar.update_layout(
                polar=dict(radialaxis=dict(visible=True)),
                showlegend=True
            )

            st.plotly_chart(fig_radar, use_container_width=True)

        with tab3:
            st.subheader("Amenity Composition")

            donut_cols = st.columns(len(df))

            for i, (_, row) in enumerate(df.iterrows()):
                donut_df = pd.DataFrame({
                    "Amenity": [metric_label_map[m] for m in metric_count_cols],
                    "Count": [row[m] for m in metric_count_cols]
                })

                fig_donut = px.pie(
                    donut_df,
                    names="Amenity",
                    values="Count",
                    hole=0.5,
                    title=f"{row['suburb_name']} Amenity Mix"
                )

                donut_cols[i].plotly_chart(fig_donut, use_container_width=True)

        with tab4:
            st.subheader("Interactive Map of Amenities")

            m = folium.Map(location=[-33.8688, 151.2093], zoom_start=10)

            color_map = {
                "cafe": "blue",
                "park": "green",
                "wellness": "purple",
                "childcare": "orange",
                "transport": "red",
                "healthcare": "darkred",
                "education": "cadetblue",
                "supermarket": "pink"
            }

            if places_df is not None and not places_df.empty:
                for _, row in places_df.iterrows():
                    raw_json = row["raw_json"]

                    if isinstance(raw_json, str):
                        continue

                    geometry = raw_json.get("geometry", {})
                    location = geometry.get("location", {})
                    lat = location.get("lat")
                    lng = location.get("lng")

                    if lat is not None and lng is not None:
                        popup_text = f"""
                        <b>{raw_json.get('name', 'Unknown')}</b><br>
                        Type: {row['place_type']}<br>
                        Suburb: {row['suburb_name']}<br>
                        State: {row['state']}
                        """

                        folium.Marker(
                            location=[lat, lng],
                            popup=popup_text,
                            icon=folium.Icon(
                                color=color_map.get(row["place_type"], "gray")
                            )
                        ).add_to(m)

            st_folium(m, width=1100, height=550)