# app.py
import streamlit as st
from pathlib import Path
import pandas as pd
import numpy as np

# CONFIGURACIÓN DE PÁGINA
st.set_page_config(
    page_title="Airbnb Analytics Pro",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS
st.markdown("""
<style>
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #FF5A5F 0%, #FF385C 100%);
        color: white;
        padding: 1rem;
    }
    .sidebar-header {text-align: center; margin-bottom: 1.5rem;}
    .sidebar-title {font-size: 1.8rem; font-weight: 700; color: white; margin: 0.5rem 0;}
    .sidebar-subtitle {font-size: 1rem; color: #FFF0F0; font-weight: 300;}
    .sidebar-img {border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.2); margin: 1rem 0;}
</style>
""", unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <img src="https://lauranoesta.com/wp-content/uploads/2019/09/airbnb-logo.png" 
             width="180" class="sidebar-img">
        <h1 class="sidebar-title">Airbnb Analytics</h1>
        <p class="sidebar-subtitle">Análisis Inteligente de Alojamientos</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Ciudades analizadas**")
    st.markdown("- Ámsterdam\n- Bérgamo\n- Oporto\n- Albany\n- Berlín")
    st.markdown("**Datos**")
    st.markdown("Inside Airbnb • 2023-2024")
    st.markdown("---")

# CARPETA DATA
def find_data_folder():
    current_dir = Path(__file__).parent
    for p in [current_dir / "data", Path.cwd() / "data"]:
        if p.exists():
            return p
    st.warning("Carpeta `data/` no encontrada.")
    return current_dir / "data"

data_dir = find_data_folder()
st.sidebar.success(f"Datos desde: `{data_dir.name}`")

@st.cache_resource
def load_all_data():
    files = {
        "Ámsterdam": "Amsterdam.csv",
        "Bérgamo": "Bergamo.csv",
        "Oporto": "oporto.csv",
        "Albany": "albany.csv",
        "Berlín": "berlin.csv"
    }
    data = {}
    for city, file in files.items():
        path = data_dir / file
        if not path.exists():
            st.error(f"Falta archivo: {file}")
            st.stop()
        df = pd.read_csv(path, encoding="utf-8", on_bad_lines='skip')
        if "price" in df.columns:
            df["price_numeric"] = df["price"].astype(str).str.extract(r'(\d+\.?\d*)').astype(float)
        data[city] = df
    return data

DATA = load_all_data()
st.session_state.data = DATA

# VARIABLES NUMÉRICAS
def get_numeric_vars():
    nums = set()
    for df in DATA.values():
        nums.update(df.select_dtypes(include=[np.number]).columns)
    return sorted(nums)

st.session_state.numeric_vars = get_numeric_vars()

# VARIABLES BINARIAS
def get_binary_vars():
    bins = set()
    for df in DATA.values():
        for col in df.columns:
            if df[col].dropna().nunique() == 2:
                bins.add(col)
    return sorted(bins)

st.session_state.binary_vars = get_binary_vars()

# NAVEGACIÓN CORREGIDA (¡NOMBRES EXACTOS!)
home     = st.Page("Paginas/1_Home.py", title="Inicio")
visual   = st.Page("Paginas/2_Visualizaciones.py", title="Visualizaciones")           # CORREGIDO
tests    = st.Page("Paginas/3_Pruebas_Estadísticas.py", title="Pruebas Estadísticas")
models   = st.Page("Paginas/4_Modelos_Predictivos.py", title="Modelos Predictivos")
corr     = st.Page("Paginas/5_Correlaciones.py", title="Correlaciones")
export   = st.Page("Paginas/6_Exportar.py", title="Exportar")
logistic = st.Page("Paginas/7_Regresion_Logistica.py", title="Regresión Logística")   # NUEVA

pg = st.navigation(
    {
        "Principal": [home],
        "Análisis": [visual, tests, models, corr, logistic, export]
    }
)

pg.run()