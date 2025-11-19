# Paginas/7_Regresion_Logistica.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, accuracy_score, precision_score, recall_score, f1_score

# ========================
# ESTILO PROFESIONAL
# ========================
st.markdown("""
<style>
    .big-title {font-size: 2.8rem !important; font-weight: 700; color: #1F2937; text-align: center;}
    .subtitle {font-size: 1.3rem; color: #6B7280; text-align: center; margin-bottom: 2rem;}
    .metric-box {background: #FFF5F5; padding: 1.5rem; border-radius: 12px; border-left: 6px solid #FF385C; margin: 1rem 0;}
    .label-header {font-weight: 600; color: #4B5563;}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="big-title">Regresión Logística Binaria</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Clasificación inteligente de alojamientos Airbnb</p>', unsafe_allow_html=True)

# ========================
# CARGAR Y LIMPIAR DATOS
# ========================
df_all = pd.concat(st.session_state.data.values(), ignore_index=True)

# Limpieza robusta de precio
def clean_price(x):
    if pd.isna(x): return np.nan
    return float(''.join(c for c in str(x) if c.isdigit() or c == '.') or np.nan)

df_all['price_clean'] = df_all['price'].apply(clean_price)

# Convertir cualquier binaria a 0/1
def to_binary(series):
    s = series.astype(str).str.lower()
    mapping = {'t':1, 'true':1, 'yes':1, '1':1, 'f':0, 'false':0, 'no':0, '0':0}
    return s.map(mapping).fillna(0).astype(int)

# Crear precio alto
threshold = 180
df_all['precio_alto'] = (df_all['price_clean'] > threshold).astype(int)
if 'host_is_superhost' in df_all.columns:
    df_all['host_is_superhost'] = to_binary(df_all['host_is_superhost'])
if 'instant_bookable' in df_all.columns:
    df_all['instant_bookable'] = to_binary(df_all['instant_bookable'])

# ========================
# SIDEBAR - SEGÚN TU PEDIDO
# ========================
with st.sidebar:
    st.image("https://lauranoesta.com/wp-content/uploads/2019/09/airbnb-logo.png", width=140)
    st.markdown("### Configuración del Modelo Logístico")
    
    # Variable dependiente (Y)
    target_options = []
    labels = []
    if 'precio_alto' in df_all.columns:
        target_options.append('precio_alto')
        labels.append(f"Precio > ${threshold} (Precio Alto)")
    if 'host_is_superhost' in df_all.columns:
        target_options.append('host_is_superhost')
        labels.append("Es Superhost")
    if 'instant_bookable' in df_all.columns:
        target_options.append('instant_bookable')
        labels.append("Reserva Instantánea")
    
    target = st.selectbox(
        "Variable dependiente (Y)",
        options=target_options,
        format_func=lambda x: labels[target_options.index(x)]
    )
    
    # Variables independientes (X)
    numeric_cols = df_all.select_dtypes(include=[np.number]).columns.tolist()
    default_x = ['accommodates', 'bedrooms', 'number_of_reviews', 'review_scores_rating']
    default_x = [x for x in default_x if x in numeric_cols]
    
    predictors = st.multiselect(
        "Variables independientes del modelo logístico (X)",
        options=numeric_cols,
        default=default_x or numeric_cols[:4]
    )

if not predictors:
    st.warning("Selecciona al menos una variable independiente.")
    st.stop()

# ========================
# ENTRENAMIENTO
# ========================
X = df_all[predictors].select_dtypes(include=[np.number])
y = df_all[target]

data = pd.concat([X, y], axis=1).dropna()
if len(data) < 50:
    st.error("Datos insuficientes tras limpieza.")
    st.stop()

X_clean = data[predictors]
y_clean = data[target]

X_train, X_test, y_train, y_test = train_test_split(X_clean, y_clean, test_size=0.3, random_state=42, stratify=y_clean)
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

model = LogisticRegression(max_iter=1000)
model.fit(X_train_s, y_train)
y_pred = model.predict(X_test_s)

# ========================
# MATRIZ DE CONFUSIÓN
# ========================
cm = confusion_matrix(y_test, y_pred)
fig = go.Figure(data=go.Heatmap(
    z=cm, colorscale="Reds", showscale=False,
    x=["Pred: No", "Pred: Sí"], y=["Real: No", "Real: Sí"],
    text=[[f"<b>TN</b><br>{cm[0,0]}", f"<b>FP</b><br>{cm[0,1]}"],
          [f"<b>FN</b><br>{cm[1,0]}", f"<b>TP</b><br>{cm[1,1]}"]],
    texttemplate="%{text}", textfont={"size":20, "color":"white"}
))
fig.update_layout(title="Matriz de Confusión", width=550, height=500)
st.plotly_chart(fig, use_container_width=True)

# ========================
# MÉTRICAS DEBAJO DE LA GRÁFICA (como pediste)
# ========================
st.markdown("<div class='metric-box'>", unsafe_allow_html=True)
st.markdown("### Métricas del Modelo Logístico")

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("<p class='label-header'>Exactitud del Modelo</p>", unsafe_allow_html=True)
    st.metric("", f"{accuracy_score(y_test, y_pred):.1%}")

with col2:
    st.markdown("<p class='label-header'>Precisión por Etiqueta</p>", unsafe_allow_html=True)
    prec_0 = precision_score(y_test, y_pred, pos_label=0, zero_division=0)
    prec_1 = precision_score(y_test, y_pred, pos_label=1, zero_division=0)
    st.write(f"• Clase 0 (No): **{prec_0:.1%}**")
    st.write(f"• Clase 1 (Sí): **{prec_1:.1%}**")

with col3:
    st.markdown("<p class='label-header'>Sensibilidad (Recall) por Etiqueta</p>", unsafe_allow_html=True)
    rec_0 = recall_score(y_test, y_pred, pos_label=0, zero_division=0)
    rec_1 = recall_score(y_test, y_pred, pos_label=1, zero_division=0)
    st.write(f"• Clase 0 (No): **{rec_0:.1%}**")
    st.write(f"• Clase 1 (Sí): **{rec_1:.1%}**")

st.markdown("</div>", unsafe_allow_html=True)

# ========================
# TABLA ODDS RATIO (opcional, queda bonito)
# ========================
st.markdown("### Impacto de las Variables (Odds Ratio)")
odds_df = pd.DataFrame({
    "Variable": predictors,
    "Odds Ratio": np.round(np.exp(model.coef_[0]), 3)
}).sort_values("Odds Ratio", ascending=False)

st.dataframe(
    odds_df.style.background_gradient(cmap="RdYlGn"),
    use_container_width=True
)

st.success(f"Modelo entrenado con {len(data):,} alojamientos • Exactitud general: {accuracy_score(y_test, y_pred):.1%}")