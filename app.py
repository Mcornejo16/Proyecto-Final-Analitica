import streamlit as st
from pathlib import Path
import pandas as pd

# ======================================================
# CARGA GLOBAL DE DATOS
# ======================================================
DATA_PATH = Path(__file__).parent / "data"

CITY_FILES = {
    "Amsterdam": "Amsterdam.csv",
    "Albany": "albany.csv",
    "Bergamo": "Bergamo.csv",
    "Berlin": "berlin.csv",
    "Oporto": "oporto.csv",
}

# ---- Cargar data una sola vez ----
if "data" not in st.session_state:

    st.session_state.data = {}

    for city, file in CITY_FILES.items():
        file_path = DATA_PATH / file
        try:
            df = pd.read_csv(file_path)
            st.session_state.data[city] = df
        except Exception as e:
            st.warning(f"No se pudo cargar {city}: {e}")

# ---- Asegurar numeric_vars SIEMPRE ----
if "numeric_vars" not in st.session_state:
    try:
        first_city_df = next(iter(st.session_state.data.values()))
        numeric_cols = first_city_df.select_dtypes(
            include=["int64", "float64"]
        ).columns.tolist()
        st.session_state.numeric_vars = numeric_cols
    except Exception as e:
        st.warning(f"No se pudieron detectar columnas numéricas: {e}")
        st.session_state.numeric_vars = []

# ======================================================
# ESTILOS DEL SIDEBAR + FIX DE ESPACIADO
# ======================================================
st.markdown("""
<style>

/* Hack para que el main container USE TODO EL ANCHO DISPONIBLE DE VERDAD */
.block-container {
    padding-left: 3rem !important;
    padding-right: 3rem !important;
    max-width: 1800px !important;
}

/* Asegurar que las columnas no se colapsen aunque el sidebar sea ancho */
div[data-testid="column"] {
    min-width: 380px !important;
}

/* Evitar que las gráficas se encojan */
.plotly-graph-div {
    width: 100% !important;
    max-width: 100% !important;
}

</style>
""", unsafe_allow_html=True)


# ======================================================
# SIDEBAR
# ======================================================
with st.sidebar:
    st.markdown("<h1 style='text-align:center;'>Airbnb</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;'>Extracción de características</p>", unsafe_allow_html=True)
    st.markdown("---")


# ======================================================
# NAVEGACIÓN (ACTUALIZADA)
# ======================================================

pg_visualizaciones = st.Page(
    "Paginas/2_Visualizaciones.py",
    title="Visualizaciones",
    icon="📊",
    default=True
)

pg_modelos = st.Page(
    "Paginas/4_Modelos_Predictivos.py",
    title="Modelos Predictivos",
    icon="🧠"
)

pg_no_supervisado = st.Page(
    "Paginas/5_Aprendizaje_No_Supervisado.py",
    title="Segmentacion",
    icon="🌀"   # icono bonito estilo clustering
)

nav = st.navigation({
    "Análisis": [pg_visualizaciones],
    "Predicción": [pg_modelos, pg_no_supervisado],   # ← AHÍ SE AGREGA
})

nav.run()
