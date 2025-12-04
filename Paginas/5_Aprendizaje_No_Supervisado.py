import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import plotly.express as px
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

# ============================
# PALETA AIRBNB
# ============================
airbnb_palette = [
    "#FF5A5F", "#00A699", "#FC642D",
    "#484848", "#767676", "#F2F2F2"
]

# ============================
# CARGA DE DATOS
# ============================
@st.cache_data(show_spinner=True)
def load_numeric_city_data():
    # SUBE UN NIVEL PARA ENCONTRAR LA CARPETA /data
    base_path = Path(__file__).resolve().parents[1] / "data"

    city_files = {
        "Amsterdam": "amsterdam_numero.csv",
        "Bergamo": "bergamo_numero.csv",
    }

    data = {}
    for city, fname in city_files.items():
        fp = base_path / fname

        if fp.exists():
            df = pd.read_csv(fp)
            df = df.select_dtypes(include="number").dropna()
            data[city] = df
        else:
            st.warning(f"No se encontró el archivo: {fp}")

    return data


data_num = load_numeric_city_data()
if not data_num:
    st.error("No se encontraron los archivos numéricos.")
    st.stop()


# ============================
# UI PRINCIPAL
# ============================
st.title("Aprendizaje no supervisado")

col1, col2, col3 = st.columns(3)

with col1:
    city = st.selectbox("Ciudad", list(data_num.keys()))

with col2:
    k_max = st.slider("K máximo (K-Means)", 3, 15, 8)

with col3:
    eps_slider = st.slider("eps base (DBSCAN)", 0.2, 3.0, 0.8)

min_samples_slider = st.slider("min_samples (DBSCAN)", 3, 50, 20)

# Datos
df = data_num[city].sample(n=min(2500, len(data_num[city])), random_state=42)
X = StandardScaler().fit_transform(df)

n_instancias = X.shape[0]

# ============================
# EVALUACIÓN K-MEANS (GLOBAL)
# ============================
k_values = list(range(2, k_max + 1))
sil_scores = []
inertia = []

for k in k_values:
    km = KMeans(n_clusters=k, n_init=10, random_state=42)
    labels_k = km.fit_predict(X)
    sil_scores.append(silhouette_score(X, labels_k))
    inertia.append(km.inertia_)

best_k_sil = k_values[int(np.argmax(sil_scores))]

# método del codo (cambio más fuerte en la inercia)
if len(k_values) >= 3:
    deltas = np.diff(inertia)
    best_k_codo = k_values[int(np.argmin(deltas) + 1)]  # +1 por diff
else:
    best_k_codo = best_k_sil

# labels de K-Means con K óptimo por Silhouette (para visualizar)
labels_kmeans_best = KMeans(
    n_clusters=best_k_sil, n_init=10, random_state=42
).fit_predict(X)

# ============================
# EVALUACIÓN DBSCAN (GLOBAL)
# ============================
factores = [0.5, 0.75, 1.0, 1.25, 1.5]
eps_list = sorted({round(eps_slider * f, 2) for f in factores})

sil_vals = []
n_clusters_list = []
ruido_list = []

for eps in eps_list:
    db = DBSCAN(eps=eps, min_samples=min_samples_slider)
    labels = db.fit_predict(X)

    unique_lab = set(labels)
    n_clusters = len([c for c in unique_lab if c != -1])
    n_clusters_list.append(n_clusters)

    ruido = int(np.sum(labels == -1))
    ruido_list.append(ruido)

    mask = labels != -1
    if n_clusters >= 2 and mask.sum() >= 2:
        sil_vals.append(silhouette_score(X[mask], labels[mask]))
    else:
        sil_vals.append(np.nan)

resumen_db = pd.DataFrame({
    "eps": eps_list,
    "clusters_validos": n_clusters_list,
    "ruido": ruido_list,
    "silhouette": sil_vals
})

if resumen_db["silhouette"].notna().sum() > 0:
    idx_best_db = resumen_db["silhouette"].idxmax()
    eps_best = resumen_db.loc[idx_best_db, "eps"]
    sil_best = resumen_db.loc[idx_best_db, "silhouette"]
    ruido_best = int(resumen_db.loc[idx_best_db, "ruido"])
    inst_en_clusters_best = n_instancias - ruido_best

    labels_dbscan_best = DBSCAN(
        eps=eps_best, min_samples=min_samples_slider
    ).fit_predict(X)
else:
    eps_best = None
    sil_best = None
    ruido_best = None
    inst_en_clusters_best = None
    labels_dbscan_best = None

# ============================
# PCA PARA VISUALIZACIÓN 2D
# ============================
pca = PCA(n_components=2)
xy = pca.fit_transform(X)
df_pca_base = pd.DataFrame({"PC1": xy[:, 0], "PC2": xy[:, 1]})

# tabs
tab_kmeans, tab_dbscan, tab_disp = st.tabs(["K-Means", "DBSCAN", "Dispersión"])

# ============================
# TAB K-MEANS
# ============================
with tab_kmeans:
    fig_sil = px.bar(
        x=k_values,
        y=sil_scores,
        title="Silhouette por número de clusters (K)",
        labels={"x": "K", "y": "Silhouette"},
        color_discrete_sequence=airbnb_palette
    )
    st.plotly_chart(fig_sil, use_container_width=True)

    st.success(f"⭐ K óptimo según Silhouette: {best_k_sil}")

    fig_elbow = px.line(
        x=k_values,
        y=inertia,
        markers=True,
        title="Método del Codo (Inercia vs K)",
        labels={"x": "K", "y": "Inercia"},
        color_discrete_sequence=[airbnb_palette[0]]
    )
    st.plotly_chart(fig_elbow, use_container_width=True)

    st.success(f"⭐ K óptimo según Método del Codo: {best_k_codo}")

# ============================
# TAB DBSCAN
# ============================
with tab_dbscan:
    st.subheader("Evaluación DBSCAN (Silhouette vs eps)")

    st.write("### Resultados por eps")
    st.dataframe(resumen_db)

    fig_eps = px.bar(
        resumen_db,
        x="eps",
        y="silhouette",
        title=f"Silhouette por eps (min_samples={min_samples_slider})",
        labels={"eps": "eps", "silhouette": "Silhouette"},
        color_discrete_sequence=[airbnb_palette[0]]
    )
    st.plotly_chart(fig_eps, use_container_width=True)

    if eps_best is not None:
        st.success(
            f"⭐ Mejor eps según Silhouette: {eps_best} "
            f"(Silhouette = {sil_best:.3f})"
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Instancias totales", n_instancias)
        c2.metric("Ruido (mejor eps)", ruido_best)
        c3.metric("En clusters", inst_en_clusters_best)

        # Scatter PCA 2D para DBSCAN
        df_pca_db = df_pca_base.copy()
        df_pca_db["cluster"] = labels_dbscan_best
        df_pca_db["cluster"] = df_pca_db["cluster"].replace({-1: "Ruido"}).astype(str)

        colores_db = {"Ruido": "#B0B0B0"}
        i_color = 0
        for c in df_pca_db["cluster"].unique():
            if c != "Ruido":
                colores_db[c] = airbnb_palette[i_color % len(airbnb_palette)]
                i_color += 1

        fig_scatter_db = px.scatter(
            df_pca_db,
            x="PC1",
            y="PC2",
            color="cluster",
            title=f"DBSCAN (PCA 2D) con eps={eps_best}, min_samples={min_samples_slider}",
            color_discrete_map=colores_db
        )
        st.plotly_chart(fig_scatter_db, use_container_width=True)
    else:
        st.warning("Ningún eps generó 2 clusters válidos para calcular Silhouette.")

# ============================
# TAB DISPERSIÓN (COMPARA 2 MODELOS)
# ============================
with tab_disp:
    st.subheader("Dispersión de datos por modelo (PCA 2D)")

    col_left, col_right = st.columns(2)

    # --- K-MEANS ---
    with col_left:
        st.markdown("### K-Means (K óptimo por Silhouette)")
        df_pca_km = df_pca_base.copy()
        df_pca_km["cluster"] = labels_kmeans_best.astype(str)

        colores_km = {}
        for i, c in enumerate(sorted(df_pca_km["cluster"].unique())):
            colores_km[c] = airbnb_palette[i % len(airbnb_palette)]

        fig_scatter_km = px.scatter(
            df_pca_km,
            x="PC1",
            y="PC2",
            color="cluster",
            title=f"K-Means con K={best_k_sil}",
            color_discrete_map=colores_km
        )
        st.plotly_chart(fig_scatter_km, use_container_width=True)

    # --- DBSCAN ---
    with col_right:
        st.markdown("### DBSCAN (eps óptimo por Silhouette)")
        if labels_dbscan_best is not None:
            df_pca_db2 = df_pca_base.copy()
            df_pca_db2["cluster"] = labels_dbscan_best
            df_pca_db2["cluster"] = df_pca_db2["cluster"].replace({-1: "Ruido"}).astype(str)

            colores_db2 = {"Ruido": "#B0B0B0"}
            i_color = 0
            for c in df_pca_db2["cluster"].unique():
                if c != "Ruido":
                    colores_db2[c] = airbnb_palette[i_color % len(airbnb_palette)]
                    i_color += 1

            fig_scatter_db2 = px.scatter(
                df_pca_db2,
                x="PC1",
                y="PC2",
                color="cluster",
                title=f"DBSCAN con eps={eps_best}",
                color_discrete_map=colores_db2
            )
            st.plotly_chart(fig_scatter_db2, use_container_width=True)
        else:
            st.warning(
                "DBSCAN no generó suficientes clusters válidos; "
                "no se puede mostrar dispersión."
            )