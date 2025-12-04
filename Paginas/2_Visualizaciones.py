# ================================================================
# 2_Visualizaciones.py — Dashboard Airbnb Final sin errores
# ================================================================

import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------------
# FIX DE ANCHO — EVITA COMPRESIÓN DEL DASHBOARD
# ---------------------------------------------------------------
st.markdown("""
<style>
/* Forzar que el contenedor principal use todo el ancho */
.main > div {
    max-width: 100% !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* Evitar que las columnas se aplasten en layouts de 2 columnas */
[data-testid="column"] {
    min-width: 360px !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# PALETA AIRBNB PREMIUM
# ---------------------------------------------------------------
AIRBNB_RED = "#FF5A5F"
AIRBNB_CORAL = "#FC6D6D"
AIRBNB_PEACH = "#FFB4A2"
AIRBNB_BLUE = "#009A9A"
AIRBNB_MIDNIGHT = "#003049"

COLOR_SEQ = [
    AIRBNB_RED,
    AIRBNB_CORAL,
    AIRBNB_PEACH,
    AIRBNB_BLUE,
    AIRBNB_MIDNIGHT,
]

PALETA_TIPOS = {
    "Entire home/apt": "#FF5A5F",
    "Private room": "#F28D8D",
    "Hotel room": "#EFBF70",
    "Shared room": "#003049",
}

# ---------------------------------------------------------------
# FUNCIÓN TÍTULO SOMBREADO
# ---------------------------------------------------------------
def shaded_title(text: str):
    st.markdown(
        f"""
        <div style="
            background-color: #f2f2f2;
            padding: 10px 16px;
            border-radius: 6px;
            font-weight: 700;
            margin-top: 5px;
            margin-bottom: 12px;
            font-size: 18px;
        ">
            {text}
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------
# TÍTULO PRINCIPAL
# ---------------------------------------------------------------
st.title("Visualización del Mercado Airbnb")

# DATA cargada desde app.py
DATA = st.session_state.data

# ---------------------------------------------------------------
# SIDEBAR — SELECCIÓN DE CIUDADES
# ---------------------------------------------------------------
selected_cities = st.sidebar.multiselect(
    "Selecciona ciudades",
    options=list(DATA.keys()),
    default=list(DATA.keys())[:2],
)

if not selected_cities:
    st.warning("Selecciona al menos una ciudad.")
    st.stop()

# Unificar datos
df_all = pd.concat(
    [df.assign(city=city) for city, df in DATA.items() if city in selected_cities],
    ignore_index=True,
)

df_all["price_clean"] = pd.to_numeric(
    df_all["price"].astype(str).str.replace(r"[^0-9.]", "", regex=True),
    errors="coerce",
)

# ---------------------------------------------------------------
# Tabs por ciudad + comparativa
# ---------------------------------------------------------------
tabs = st.tabs(selected_cities + ["Comparativa en tabla"])

# ================================================================
# 1) PESTAÑAS POR CIUDAD
# ================================================================
for tab, city in zip(tabs[:-1], selected_cities):

    with tab:
        df_city = df_all[df_all["city"] == city].copy()

        st.markdown(f"## {city}")

        # ---------------- KPIs ----------------
        shaded_title("Indicadores clave")

        c1, c2, c3, c4 = st.columns(4)

        # KPI 1 — Precio promedio
        with c1:
            st.markdown(
                f"""
                <div style="border:1px solid #ddd; padding:10px; border-radius:6px; background:#fafafa;">
                    <div style="font-size:14px; color:#555; font-weight:600;">Precio promedio</div>
                    <div style="font-size:20px; font-weight:700; color:#333; margin-top:4px;">
                        ${df_city['price_clean'].mean():,.0f}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # KPI 2 — Reseñas promedio
        with c2:
            st.markdown(
                f"""
                <div style="border:1px solid #ddd; padding:10px; border-radius:6px; background:#fafafa;">
                    <div style="font-size:14px; color:#555; font-weight:600;">Reseñas promedio</div>
                    <div style="font-size:20px; font-weight:700; color:#333; margin-top:4px;">
                        {df_city['number_of_reviews'].mean():.1f}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # KPI 3 — Alojamientos
        with c3:
            st.markdown(
                f"""
                <div style="border:1px solid #ddd; padding:10px; border-radius:6px; background:#fafafa;">
                    <div style="font-size:14px; color:#555; font-weight:600;">Alojamientos</div>
                    <div style="font-size:20px; font-weight:700; color:#333; margin-top:4px;">
                        {len(df_city):,}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # KPI 4 — Tipo dominante
        tipo = df_city["room_type"].value_counts().idxmax()

        with c4:
            st.markdown(
                f"""
                <div style="border:1px solid #ddd; padding:10px; border-radius:6px; background:#fafafa;">
                    <div style="font-size:14px; color:#555; font-weight:600;">Tipo dominante</div>
                    <div style="font-size:16px; font-weight:700; color:#333; margin-top:4px;">
                        {tipo}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # ======================================================
        # FILA 1 — BARRIOS + ALOJAMIENTOS
        # ======================================================
        colA, colB = st.columns(2)

        # ---------- BARRIOS ----------
        with colA:

            shaded_title("Barrios")

            filtro_barrios = st.selectbox(
                "Modo de visualización",
                [
                    "Precios más altos",
                    "Precios más accesibles",
                    "Precios moderados",
                    "Mediana por barrio",
                ],
                key=f"filtro_barrios_{city}",
            )

            if filtro_barrios == "Precios más altos":
                df_barrios_plot = (
                    df_city.groupby("neighbourhood_cleansed")["price_clean"]
                    .median()
                    .sort_values(ascending=False)
                    .head(10)
                    .reset_index()
                )

            elif filtro_barrios == "Precios más accesibles":
                df_barrios_plot = (
                    df_city.groupby("neighbourhood_cleansed")["price_clean"]
                    .median()
                    .sort_values(ascending=True)
                    .head(10)
                    .reset_index()
                )

            elif filtro_barrios == "Precios moderados":
                q1 = df_city["price_clean"].quantile(0.40)
                q3 = df_city["price_clean"].quantile(0.60)

                df_barrios_plot = (
                    df_city.groupby("neighbourhood_cleansed")["price_clean"]
                    .median()
                    .reset_index()
                )

                df_barrios_plot = df_barrios_plot[
                    df_barrios_plot["price_clean"].between(q1, q3)
                ].sort_values("price_clean").head(10)

            else:
                df_barrios_plot = (
                    df_city.groupby("neighbourhood_cleansed")["price_clean"]
                    .median()
                    .reset_index()
                    .sort_values("price_clean")
                    .head(10)
                )

            fig = px.bar(
                df_barrios_plot,
                x="neighbourhood_cleansed",
                y="price_clean",
                color="price_clean",
                color_continuous_scale=COLOR_SEQ,
            )
            fig.update_layout(xaxis_tickangle=-45)

            st.plotly_chart(
                fig,
                use_container_width=True,
                key=f"{city}_barrios_{filtro_barrios}",
            )

        # ---------- ALOJAMIENTOS ----------
        with colB:

            shaded_title("Alojamientos")

            modo_aloj = st.selectbox(
                "Modo de visualización",
                [
                    "Más caros",
                    "Más baratos",
                    "Accesibles (zona media)",
                    "Mediana por alojamiento",
                ],
                key=f"modo_aloj_{city}",
            )

            if modo_aloj == "Más caros":
                df_aloj = df_city.sort_values("price_clean", ascending=False).head(10)

            elif modo_aloj == "Más baratos":
                df_aloj = df_city[df_city["price_clean"] > 0].sort_values("price_clean").head(10)

            elif modo_aloj == "Accesibles (zona media)":
                q1 = df_city["price_clean"].quantile(0.40)
                q3 = df_city["price_clean"].quantile(0.60)

                df_aloj = (
                    df_city[df_city["price_clean"].between(q1, q3)]
                    .sort_values("price_clean")
                    .head(10)
                )

            else:
                df_aloj = (
                    df_city.groupby("name")["price_clean"]
                    .median()
                    .reset_index()
                    .sort_values("price_clean")
                    .head(10)
                )

            fig = px.bar(
                df_aloj,
                x="name",
                y="price_clean",
                color="price_clean",
                color_continuous_scale=COLOR_SEQ,
            )
            fig.update_layout(xaxis_tickangle=-45)

            st.plotly_chart(
                fig,
                use_container_width=True,
                key=f"{city}_aloj_{modo_aloj}",
            )

        st.markdown("---")

        # ======================================================
        # FILA 2 — DONUT TIPOS / POPULARIDAD
        # ======================================================
        colC, colD = st.columns(2)

        # ---------- DONUT ----------
        with colC:
            shaded_title("Distribución de tipos de alojamiento")

            type_counts = df_city["room_type"].value_counts().reset_index()
            type_counts.columns = ["Tipo", "Cantidad"]

            fig = px.pie(
                type_counts,
                names="Tipo",
                values="Cantidad",
                hole=0.50,
                color="Tipo",
                color_discrete_map=PALETA_TIPOS,
            )

            fig.update_traces(textinfo="percent+label")

            st.plotly_chart(fig, use_container_width=True, key=f"{city}_donut_tipos")

        # ---------- POPULARIDAD ----------
        with colD:
            shaded_title("Alojamientos más populares")

            top_reviews = df_city.sort_values("number_of_reviews", ascending=False).head(10)

            fig = px.bar(
                top_reviews,
                x="name",
                y="number_of_reviews",
                color="number_of_reviews",
                color_continuous_scale=COLOR_SEQ,
            )
            fig.update_layout(xaxis_tickangle=-45)

            st.plotly_chart(fig, use_container_width=True, key=f"{city}_populares")

        st.markdown("---")

        # ======================================================
        # FILA 3 — HISTOGRAMA DE PRECIOS
        # ======================================================
        shaded_title("Distribución de precios")

        fig = px.histogram(
            df_city[df_city["price_clean"].between(20, 500)],
            x="price_clean",
            nbins=40,
            color_discrete_sequence=[AIRBNB_RED],
        )

        st.plotly_chart(fig, use_container_width=True, key=f"{city}_histogram_precios")

# ================================================================
# 2) PESTAÑA DE COMPARATIVA ENTRE CIUDADES
# ================================================================
with tabs[-1]:

    st.markdown("## Comparativa entre ciudades")

    comp_df = pd.DataFrame(
        {
            "Ciudad": selected_cities,
            "Precio promedio": [
                df_all[df_all.city == c]["price_clean"].mean()
                for c in selected_cities
            ],
            "Precio mediano": [
                df_all[df_all.city == c]["price_clean"].median()
                for c in selected_cities
            ],
            "Reseñas promedio": [
                df_all[df_all.city == c]["number_of_reviews"].mean()
                for c in selected_cities
            ],
            "Total alojamientos": [
                len(df_all[df_all.city == c]) for c in selected_cities
            ],
            "Tipo dominante": [
                df_all[df_all.city == c]["room_type"].value_counts().idxmax()
                for c in selected_cities
            ],
        }
    )

    st.dataframe(comp_df, use_container_width=True)

    st.markdown("---")
    st.markdown("## Comparaciones gráficas entre ciudades")

    def donut_chart(df, col, title, key):
        fig = px.pie(
            df,
            names="Ciudad",
            values=col,
            hole=0.55,
            color="Ciudad",
            color_discrete_sequence=[
                "#FF5A5F",
                "#FFB4A2",
                "#FFCDB2",
                "#B5838D",
                "#6D6875",
            ],
            title=title,
        )
        fig.update_traces(textinfo="percent+label")
        st.plotly_chart(fig, use_container_width=True, key=key)

    # ------ FILA 1 ------
    c1, c2 = st.columns(2)
    with c1:
        shaded_title("Precio promedio")
        donut_chart(comp_df, "Precio promedio", "", "donut_prom")
    with c2:
        shaded_title("Precio mediano")
        donut_chart(comp_df, "Precio mediano", "", "donut_median")

    # ------ FILA 2 ------
    c3, c4 = st.columns(2)
    with c3:
        shaded_title("Reseñas promedio")
        donut_chart(comp_df, "Reseñas promedio", "", "donut_reseñas")
    with c4:
        shaded_title("Total alojamientos")
        donut_chart(comp_df, "Total alojamientos", "", "donut_aloj")

    # ------ FILA 3 ------
    shaded_title("Tipo dominante entre ciudades")

    tipo_counts_df = pd.DataFrame(
        {
            "Tipo": comp_df["Tipo dominante"].value_counts().index,
            "Cantidad": comp_df["Tipo dominante"].value_counts().values,
        }
    )

    fig = px.pie(
        tipo_counts_df,
        names="Tipo",
        values="Cantidad",
        hole=0.55,
        color="Tipo",
        color_discrete_sequence=["#FF5A5F", "#FFB4A2", "#FFCDB2", "#B5838D"],
    )
    fig.update_traces(textinfo="percent+label")

    st.plotly_chart(fig, use_container_width=True, key="donut_tipo_dom")
