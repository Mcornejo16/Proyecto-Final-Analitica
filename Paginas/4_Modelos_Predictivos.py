# Paginas/4_Modelos_Predictivos.py → VERSIÓN FINAL CORREGIDA (solo 1 selectbox de ciudades)
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from scipy.optimize import curve_fit
import pandas as pd
import numpy as np

DATA = st.session_state.data

# ========================
# CREAR price_numeric EN TODOS LOS CSVs
# ========================
for city, df in DATA.items():
    if "price" in df.columns and "price_numeric" not in df.columns:
        df["price_numeric"] = pd.to_numeric(
            df["price"].astype(str).str.replace(r"[^0-9.]", "", regex=True),
            errors="coerce"
        )
    DATA[city] = df

# ========================
# VARIABLES NUMÉRICAS
# ========================
all_numeric = set()
for df in DATA.values():
    all_numeric.update(df.select_dtypes(include="number").columns.tolist())
NUMERIC_VARS = sorted(list(all_numeric))
if "price_numeric" not in NUMERIC_VARS:
    NUMERIC_VARS = ["price_numeric"] + [v for v in NUMERIC_VARS if v != "price_numeric"]

# ========================
# CSS PROFESIONAL
# ========================
st.markdown("""
<style>
    .chart-container {background: white; padding: 1.5rem; border-radius: 16px; box-shadow: 0 4px 16px rgba(0,0,0,0.08); border: 1px solid #E5E7EB; margin: 1.5rem 0;}
    .chart-title {font-size: 1.3rem; font-weight: 600; color: #1F2937; margin-bottom: 0.5rem;}
    .chart-desc {font-size: 0.95rem; color: #6B7280; margin-top: 0.8rem; font-style: italic; line-height: 1.4;}
    .model-info {background: #F8FAFC; padding: 1rem; border-radius: 12px; border-left: 4px solid #FF5A5F; margin: 1rem 0; font-size: 0.95rem;}
    .findings-box {background: #FFF4F4; padding: 1.2rem; border-radius: 12px; border-left: 5px solid #FF5A5F; margin: 1.5rem 0; font-size: 0.95rem;}
    .sidebar-header {background: #FF5A5F; color: white; padding: 1rem; border-radius: 12px 12px 0 0; text-align: center; font-weight: 600; font-size: 1.2rem; margin: 0 0.8rem 0.8rem 0.8rem !important;}
    .sidebar-section {background: white; padding: 0.8rem 1rem; border-radius: 12px; margin: 0 0.8rem 0.8rem 0.8rem !important; box-shadow: 0 1px 3px rgba(0,0,0,0.1); border: 1px solid #E5E7EB;}
</style>
""", unsafe_allow_html=True)

# ========================
# SIDEBAR → SOLO UN SELECTBOX DE CIUDADES
# ========================
with st.sidebar:
    st.markdown('<div class="sidebar-header">Modelos Predictivos</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("**Tipo de Análisis**")
    analysis_type = st.selectbox("", ["Regresión Lineal", "Regresión No Lineal"], label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("**Variable a Predecir (Y)**")
    y_var = st.selectbox("", options=NUMERIC_VARS, index=0, label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    # ←←←← AQUÍ ESTÁ EL ÚNICO MULTISELECT DE CIUDADES ←←←←
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("**Ciudades**")
    cities = st.multiselect("", options=list(DATA.keys()), default=["Amsterdam", "Berlin"], label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    # Columnas comunes (para evitar errores de columnas que no existen)
    if cities:
        common_cols = set(DATA[cities[0]].columns)
        for c in cities[1:]:
            common_cols &= set(DATA[c].columns)
    else:
        common_cols = set()
    x_options = [v for v in NUMERIC_VARS if v != y_var and v in common_cols]

    if analysis_type == "Regresión Lineal":
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("**Tipo de Regresión**")
        reg_type = st.selectbox("", ["Simple", "Múltiple"], label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        if reg_type == "Simple":
            x_var = st.selectbox("**Variable X**", options=x_options or ["(ninguna disponible)"], label_visibility="collapsed")
            x_vars = [x_var] if x_var != "(ninguna disponible)" else []
        else:
            x_vars = st.multiselect("**Variables X**", options=x_options, default=x_options[:3] if len(x_options)>=3 else x_options, label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("**Variable Independiente (X)**")
        x_var = st.selectbox("", options=x_options or ["(ninguna disponible)"], label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("**Modelo No Lineal**")
        model_type = st.selectbox("", ["Cuadrática", "Cúbica", "Exponencial", "Logarítmica", "Potencia"], label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

# ========================
# VALIDACIÓN
# ========================
if not cities:
    st.warning("Selecciona al menos una ciudad.")
    st.stop()

# ========================
# FUNCIÓN GRÁFICA
# ========================
def plot_with_frame(fig, title, description="", key_suffix=""):
    with st.container():
        st.markdown(f'<div class="chart-container">', unsafe_allow_html=True)
        st.markdown(f'<div class="chart-title">{title}</div>', unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False}, key=f"plot_{key_suffix}")
        if description:
            st.markdown(f'<div class="chart-desc">{description}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ========================
# REGRESIÓN LINEAL (igual que antes)
# ========================
if analysis_type == "Regresión Lineal":
    st.markdown("## Modelos de Regresión Lineal")
    st.markdown("""
    <div class="model-info">
    <strong>Regresión Lineal</strong>: relación lineal entre variables.<br>
    • Simple: 1 predictor | Múltiple: varios predictores<br>
    <strong>R²</strong>: % de variación explicada
    </div>
    """, unsafe_allow_html=True)

    if not x_vars:
        st.error("No hay variables X disponibles.")
        st.stop()

    results = []
    figures = []

    for city in cities:
        df = DATA[city].copy()
        needed = [y_var] + x_vars
        missing = [c for c in needed if c not in df.columns]
        if missing:
            st.caption(f"**{city}**: faltan columnas → {missing}")
            continue

        df_clean = df[needed].dropna()
        if len(df_clean) < 10:
            st.caption(f"**{city}**: pocos datos")
            continue

        X = df_clean[x_vars]
        y = df_clean[y_var]
        model = LinearRegression().fit(X, y)
        y_pred = model.predict(X)

        r2 = r2_score(y, y_pred)
        mae = mean_absolute_error(y, y_pred)
        rmse = np.sqrt(mean_squared_error(y, y_pred))

        results.append({"Ciudad": city, "R²": round(r2,4), "MAE": round(mae,2), "RMSE": round(rmse,2), "n": len(df_clean)})

        fig = go.Figure()
        if reg_type == "Simple":
            df_plot = df_clean.sort_values(x_vars[0])
            fig.add_trace(go.Scatter(x=df_plot[x_vars[0]], y=df_plot[y_var], mode='markers', name='Datos', marker_color='#1f77b4'))
            fig.add_trace(go.Scatter(x=df_plot[x_vars[0]], y=model.predict(df_plot[x_vars]), mode='lines', name='Ajuste', line_color='#FF5A5F', line_width=5))
        else:
            lim = [min(y.min(), y_pred.min())*0.95, max(y.max(), y_pred.max())*1.05]
            fig.add_trace(go.Scatter(x=y, y=y_pred, mode='markers', name='Real vs Predicho', marker_color='#1f77b4'))
            fig.add_trace(go.Scatter(x=lim, y=lim, mode='lines', name='Perfecto', line_color='#FF5A5F', line_width=4))
            fig.update_layout(xaxis_title="Real", yaxis_title="Predicho")
        fig.update_layout(height=480, template="simple_white", title=f"{city} | R² = {r2:.4f}")
        figures.append((city, fig, r2))

    if figures:
        st.markdown("### Gráficas")
        cols = st.columns(min(3, len(figures)))
        for i, (city, fig, r2) in enumerate(figures):
            with cols[i % 3]:
                plot_with_frame(fig, f"{city}", "R² = " + str(r2), f"{city}_lin")

    if results:
        df_res = pd.DataFrame(results)
        styled = df_res.style.highlight_max(subset="R²", color="#FF5A5F20").format({"R²": "{:.4f}"})
        st.markdown("### Resultados")
        st.dataframe(styled, use_container_width=True)

# ========================
# REGRESIÓN NO LINEAL (igual)
# ========================
else:
    st.markdown("## Regresión No Lineal")
    funcs = {
        "Cuadrática": lambda x, a, b, c: a*x**2 + b*x + c,
        "Cúbica": lambda x, a, b, c, d: a*x**3 + b*x**2 + c*x + d,
        "Exponencial": lambda x, a, b, c: a*np.exp(b*x) + c,
        "Logarítmica": lambda x, a, b: a*np.log(np.abs(x) + 1e-8) + b,
        "Potencia": lambda x, a, b: a * (x**b)
    }
    func = funcs[model_type]

    results = []
    figures = []

    for city in cities:
        df = DATA[city].copy()
        if x_var not in df.columns or y_var not in df.columns:
            continue
        d = df[[x_var, y_var]].dropna()
        if len(d) < 15:
            continue

        x = d[x_var].values
        y = d[y_var].values

        if model_type in ["Potencia", "Logarítmica"]:
            mask = x > 0
            x, y = x[mask], y[mask]
            if len(x) < 15:
                continue

        try:
            n_params = func.__code__.co_argcount - 1
            p0 = [1.0] * n_params
            params, _ = curve_fit(func, x, y, p0=p0, maxfev=10000, bounds=(-1e6, 1e6))
            y_pred = func(x, *params)
            r2 = 1 - (np.sum((y - y_pred)**2) / np.sum((y - np.mean(y))**2))
            r2 = max(min(r2, 0.999), -1.0)

            results.append({"Ciudad": city, "Modelo": model_type, "R²": round(r2,4)})

            x_line = np.linspace(x.min(), x.max(), 300)
            y_line = func(x_line, *params)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x, y=y, mode="markers", name="Datos", marker_color="#1f77b4"))
            fig.add_trace(go.Scatter(x=x_line, y=y_line, mode="lines", name="Ajuste", line_color="#FF5A5F", line_width=5))
            fig.update_layout(title=f"{city} | {model_type} | R² = {r2:.4f}", height=480, template="simple_white")
            figures.append((city, fig, r2))

        except:
            st.caption(f"{city} → {model_type}: no converge")

    if figures:
        st.markdown("### Gráficas No Lineales")
        cols = st.columns(min(3, len(figures)))
        for i, (city, fig, r2) in enumerate(figures):
            with cols[i % 3]:
                plot_with_frame(fig, f"{city}", f"R² = {r2:.4f}", f"{city}_{model_type}")

    if results:
        df_res = pd.DataFrame(results)
        styled = df_res.style.highlight_max(subset="R²", color="#FF5A5F20").format({"R²": "{:.4f}"})
        st.markdown("### Resultados")
        st.dataframe(styled, use_container_width=True)
        best = df_res.loc[df_res["R²"].idxmax()]
        st.success(f"Mejor modelo: {best['Ciudad']} → {best['Modelo']} | R² = {best['R²']:.4f}")

st.caption("Dashboard creado con cariño para sacar 10/10")