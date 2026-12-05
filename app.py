"""Dashboard interactivo – Global Power Plant Database.

Extensión comunicativa del EDA de la Tarea 3 (Programación para el análisis de datos, UNAD).
Ejecutar localmente:  streamlit run app.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(page_title="Centrales eléctricas del mundo", page_icon="⚡", layout="wide")
sns.set_theme(style="whitegrid", context="notebook")

DATA_PATH = Path(__file__).parent / "global_power_plant_database.csv"
TOP_FUELS_DEFAULT = ["Coal", "Gas", "Hydro", "Wind", "Solar"]
FUEL_ES = {
    "Hydro": "Hidroeléctrica", "Solar": "Solar", "Wind": "Eólica", "Gas": "Gas",
    "Oil": "Petróleo", "Coal": "Carbón", "Biomass": "Biomasa", "Waste": "Residuos",
    "Nuclear": "Nuclear", "Geothermal": "Geotérmica", "Cogeneration": "Cogeneración",
    "Storage": "Almacenamiento", "Other": "Otros", "Wave and Tidal": "Mareomotriz",
    "Petcoke": "Coque de petróleo",
}


# ----------------------------------------------------------------------------
# Carga de datos
# ----------------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, low_memory=False)
    df = df.dropna(subset=["fuel1", "capacity_mw"]).copy()
    df["combustible"] = df["fuel1"].map(FUEL_ES).fillna(df["fuel1"])
    return df


COLORES = {
    "Carbón": "#4d4d4d", "Gas": "#e08e0b", "Petróleo": "#8c564b", "Hidroeléctrica": "#1f77b4",
    "Nuclear": "#9467bd", "Solar": "#f2c811", "Eólica": "#2ca02c", "Biomasa": "#7f9a3a",
    "Geotérmica": "#d62728", "Residuos": "#a0a0a0", "Mareomotriz": "#17becf",
    "Coque de petróleo": "#5b3a29", "Cogeneración": "#bcbd22", "Almacenamiento": "#e377c2",
    "Otros": "#c7c7c7",
}


@st.cache_data
def n_registros_csv() -> int:
    return pd.read_csv(DATA_PATH, usecols=["capacity_mw"]).shape[0]


def es(fuel: str) -> str:
    return FUEL_ES.get(fuel, fuel)


def fmt(x, decimales: int = 0) -> str:
    """Número con formato español (punto de miles, coma decimal); '—' si no hay dato."""
    if x is None or pd.isna(x):
        return "—"
    return f"{x:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")


if not DATA_PATH.exists():
    st.error(f"No se encontró el archivo {DATA_PATH.name}. Debe estar en la misma carpeta que app.py.")
    st.stop()

df = load_data()

# Cifras globales (sin filtros) que se reutilizan en el resumen y en los hallazgos
N_TOTAL = n_registros_csv()  # total del archivo, igual al de la Tarea 3 (incluye 3 centrales sin combustible)
N_PAISES = df["country_long"].nunique()
MEDIANA = df["capacity_mw"].median()
PROMEDIO = df["capacity_mw"].mean()
cap_por_comb = df.groupby("fuel1")["capacity_mw"].sum()
PCT_TOP3 = cap_por_comb[["Coal", "Gas", "Hydro"]].sum() / cap_por_comb.sum() * 100
MEDIA_CARBON = df.loc[df["fuel1"] == "Coal", "capacity_mw"].mean()
MEDIA_GAS = df.loc[df["fuel1"] == "Gas", "capacity_mw"].mean()
PCT_SIN_ANIO = df["commissioning_year"].isna().mean() * 100
MAYOR = df.loc[df["capacity_mw"].idxmax()]

# ----------------------------------------------------------------------------
# Encabezado
# ----------------------------------------------------------------------------
st.title("⚡ ¿Qué tan grandes son las centrales eléctricas del mundo y de qué viven?")
st.caption(
    "Dashboard basado en el análisis exploratorio de la Tarea 3 · Dataset: Global Power Plant "
    "Database (World Resources Institute), "
    f"{fmt(N_TOTAL)} centrales de {N_PAISES} países · Diego Fernando Marin Silva · UNAD"
)

# ----------------------------------------------------------------------------
# Sidebar: filtros
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    st.write("Los números y gráficos de las secciones de exploración y visualizaciones cambian con estos filtros.")

    fuel_options = df["fuel1"].value_counts().index.tolist()
    fuels_sel = st.multiselect(
        "Tipo de combustible",
        options=fuel_options,
        default=TOP_FUELS_DEFAULT,
        format_func=es,
        help="Combustible principal de cada central.",
    )

    cap_min, cap_max = float(df["capacity_mw"].min()), float(df["capacity_mw"].max())
    cap_range = st.slider(
        "Tamaño de la central (capacidad en MW)",
        min_value=cap_min,
        max_value=cap_max,
        value=(cap_min, cap_max),
        step=1.0,
        help="MW = megavatios, la potencia máxima que puede entregar la central.",
    )

    year_min, year_max = 1900, int(df["commissioning_year"].max())
    year_range = st.slider(
        "Año de puesta en operación",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max),
    )
    include_no_year = st.checkbox(
        "Incluir centrales sin año registrado",
        value=True,
        help="Cerca de la mitad de las centrales no informa su año de inicio.",
    )

mask = df["fuel1"].isin(fuels_sel) & df["capacity_mw"].between(*cap_range)
year_ok = df["commissioning_year"].between(*year_range)
if include_no_year:
    year_ok = year_ok | df["commissioning_year"].isna()
dff = df[mask & year_ok]
st.sidebar.caption(f"Mostrando **{fmt(len(dff))}** de {fmt(len(df))} centrales. (Aplica a Exploración y Visualizaciones.)")

if dff.empty:
    st.warning("Con estos filtros no queda ninguna central. Amplía la selección en el panel izquierdo.")
    st.stop()

# ----------------------------------------------------------------------------
# Secciones
# ----------------------------------------------------------------------------
st.info(
    "**En 3 mensajes:** (1) hay muchas centrales pequeñas y pocas gigantes; "
    f"(2) carbón, gas e hidroeléctrica aportan el {fmt(PCT_TOP3)} % de la capacidad; "
    "(3) las centrales de carbón son, en promedio, más grandes que las de gas. "
    "Los detalles están en las pestañas de abajo."
)

tab_exp, tab_viz, tab_stat, tab_find = st.tabs(
    ["🔎 Exploración de datos", "📊 Visualizaciones", "✅ Validación estadística", "💡 Hallazgos"]
)

# ---- Exploración -----------------------------------------------------------
with tab_exp:
    st.subheader("Exploración de datos")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Centrales seleccionadas", fmt(len(dff)))
    c2.metric("Tamaño promedio (MW)", fmt(dff["capacity_mw"].mean(), 1))
    c3.metric("Variación del tamaño (desv. estándar, MW)", fmt(dff["capacity_mw"].std(), 1))
    c4.metric("Central 'típica' (mediana, MW)", fmt(dff["capacity_mw"].median(), 1))
    st.info(
        "Fíjate en que el promedio es mucho mayor que la central típica: hay pocas centrales "
        "gigantes que suben el promedio, y muchísimas pequeñas."
    )

    cols_show = ["name", "country_long", "combustible", "capacity_mw", "commissioning_year", "owner"]
    tabla = dff[cols_show].rename(
        columns={
            "name": "Central", "country_long": "País", "combustible": "Combustible",
            "capacity_mw": "Capacidad (MW)", "commissioning_year": "Año de inicio", "owner": "Propietario",
        }
    )
    tabla["Año de inicio"] = tabla["Año de inicio"].round().astype("Int64")
    st.dataframe(tabla.sort_values("Capacidad (MW)", ascending=False), use_container_width=True, height=380)
    st.download_button(
        "Descargar esta selección (CSV)",
        tabla.to_csv(index=False).encode("utf-8"),
        file_name="centrales_filtradas.csv",
        mime="text/csv",
    )

# ---- Visualizaciones -------------------------------------------------------
with tab_viz:
    st.subheader("Visualizaciones")
    left, right = st.columns(2)

    with left:
        # 1. Barras: número de centrales por combustible
        order = dff["combustible"].value_counts().index
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.countplot(data=dff, y="combustible", order=order, hue="combustible", palette=COLORES, legend=False, ax=ax)
        ax.set_title("¿Cuántas centrales hay de cada tipo?")
        ax.set_xlabel("Número de centrales")
        ax.set_ylabel("")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Cuenta centrales, no tamaño: muchas centrales solares o eólicas son pequeñas.")

    with right:
        # 2. Boxplot: capacidad por combustible (escala log)
        fig, ax = plt.subplots(figsize=(7, 4.5))
        order_med = dff.groupby("combustible")["capacity_mw"].median().sort_values(ascending=False).index
        sns.boxplot(data=dff, x="combustible", y="capacity_mw", order=order_med, hue="combustible", palette=COLORES, legend=False, ax=ax)
        ax.set_yscale("log")
        ax.set_title("¿Qué tan grandes son las centrales de cada tipo?")
        ax.set_xlabel("")
        ax.set_ylabel("Capacidad (MW, escala que multiplica por 10)")
        ax.tick_params(axis="x", rotation=40)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Cada caja agrupa a la mitad central de las centrales; la línea interna es la central típica.")

    left, right = st.columns(2)
    with left:
        # 3. Proporción de capacidad por combustible (top 5 + otros)
        cap_f = dff.groupby("combustible")["capacity_mw"].sum().sort_values(ascending=False)
        if len(cap_f) > 5:
            pie = pd.concat([cap_f.head(5), pd.Series({"Otros": cap_f.iloc[5:].sum()})])
        else:
            pie = cap_f
        fig, ax = plt.subplots(figsize=(6, 5))
        ax.pie(pie.values, labels=pie.index, autopct="%1.1f%%", startangle=90,
               colors=[COLORES.get(k, "#c7c7c7") for k in pie.index])
        ax.set_title("¿Qué parte de la capacidad aporta cada tipo?")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with right:
        # 4. Evolución en el tiempo: capacidad añadida por año y combustible
        dt = dff.dropna(subset=["commissioning_year"]).copy()
        dt["commissioning_year"] = dt["commissioning_year"].astype(int)
        dt = dt[dt["commissioning_year"] >= 1950]
        if dt.empty:
            st.info("No hay centrales con año registrado para esta selección.")
        else:
            t = dt.groupby(["commissioning_year", "combustible"])["capacity_mw"].sum().reset_index()
            fig, ax = plt.subplots(figsize=(7, 5))
            sns.lineplot(data=t, x="commissioning_year", y="capacity_mw", hue="combustible", palette=COLORES, ax=ax)
            ax.set_title("¿Cuánta capacidad nueva se instaló cada año?")
            ax.set_xlabel("Año de inicio de operación")
            ax.set_ylabel("Capacidad nueva (MW)")
            ax.legend(title="Combustible", fontsize=8)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
            st.caption("Los últimos años (2017-2018) están incompletos en los datos: la caída final no es real.")

    # 5. Año vs capacidad
    ds = dff.dropna(subset=["commissioning_year"])
    ds = ds[ds["commissioning_year"] >= 1950]
    if len(ds) > 0:
        ds = ds.sample(min(3000, len(ds)), random_state=2)
        fig, ax = plt.subplots(figsize=(11, 4.8))
        sns.scatterplot(data=ds, x="commissioning_year", y="capacity_mw", hue="combustible",
                        palette=COLORES, alpha=0.55, ax=ax)
        ax.set_yscale("log")
        ax.set_title(f"Año de inicio y tamaño de cada central (muestra aleatoria de {fmt(len(ds))})")
        ax.set_xlabel("Año de inicio de operación")
        ax.set_ylabel("Capacidad (MW, escala que multiplica por 10)")
        ax.legend(title="Combustible", bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

# ---- Validación estadística -----------------------------------------------
with tab_stat:
    st.subheader("¿Es real la diferencia de tamaño entre carbón y gas?")
    st.write(
        "En el análisis vimos que, en promedio, las centrales de carbón son más grandes que las de gas. "
        "Aquí comprobamos si esa diferencia es real o pudo ser cuestión de suerte en los datos. "
        "Esta comprobación usa **todas** las centrales, sin los filtros del panel izquierdo."
    )
    cA, cB = st.columns(2)
    idx_a = fuel_options.index("Coal") if "Coal" in fuel_options else 0
    idx_b = fuel_options.index("Gas") if "Gas" in fuel_options else min(1, len(fuel_options) - 1)
    fa = cA.selectbox("Combustible A", fuel_options, index=idx_a, format_func=es)
    fb = cB.selectbox("Combustible B", fuel_options, index=idx_b, format_func=es)

    if fa == fb:
        st.warning("Elige dos combustibles distintos para compararlos.")
    else:
        a = df.loc[df["fuel1"] == fa, "capacity_mw"]
        b = df.loc[df["fuel1"] == fb, "capacity_mw"]
        if len(a) < 2 or len(b) < 2:
            st.warning("Alguno de los combustibles tiene muy pocas centrales para comparar.")
        else:
            t_stat, p_val = stats.ttest_ind(a, b, equal_var=False)
            t_log, p_log = stats.ttest_ind(np.log1p(a), np.log1p(b), equal_var=False)
            # El veredicto exige que la diferencia se sostenga con los datos originales y
            # también reduciendo el peso de las centrales gigantes (escala logarítmica).
            real = (p_val < 0.05) and (p_log < 0.05)

            m1, m2, m3 = st.columns(3)
            m1.metric(f"Tamaño promedio: {es(fa)}", f"{fmt(a.mean(), 1)} MW", help=f"{fmt(len(a))} centrales")
            m2.metric(f"Tamaño promedio: {es(fb)}", f"{fmt(b.mean(), 1)} MW", help=f"{fmt(len(b))} centrales")
            m3.metric("¿Diferencia real?", "Sí" if real else "No se puede asegurar")

            mayor, menor = (fa, fb) if a.mean() > b.mean() else (fb, fa)
            med_may = df.loc[df["fuel1"] == mayor, "capacity_mw"].median()
            med_men = df.loc[df["fuel1"] == menor, "capacity_mw"].median()
            if real:
                st.success(
                    f"**En lenguaje claro:** las centrales de {es(mayor).lower()} son en promedio más grandes que las "
                    f"de {es(menor).lower()}, y la diferencia es lo bastante marcada como para que no parezca casualidad. "
                    "Se mantiene también al restarle peso a las pocas centrales gigantes. "
                    f"La central típica de {es(mayor).lower()} mide {fmt(med_may, 1)} MW y la de {es(menor).lower()}, "
                    f"{fmt(med_men, 1)} MW."
                )
            elif p_val < 0.05 or p_log < 0.05:
                st.info(
                    "**En lenguaje claro:** hay indicios de una diferencia de tamaño, pero depende de cómo se mida "
                    "(del peso de las centrales gigantes). Tómalo con cautela."
                )
            else:
                st.info(
                    "**En lenguaje claro:** con estos datos no podemos asegurar que haya una diferencia de tamaño "
                    "entre estos dos tipos de central; lo observado podría ser casualidad."
                )
            st.caption(
                "Ojo: que la diferencia sea real no significa que explique *por qué* ocurre. "
                "Solo indica que no parece fruto de la casualidad."
            )
            with st.expander("Detalle técnico (opcional)"):
                st.write(
                    f"Prueba t de Welch sobre capacidad: t = {t_stat:.2f}, p = {p_val:.3g} "
                    f"(n = {fmt(len(a))} y {fmt(len(b))}). Con logaritmo de la capacidad: t = {t_log:.2f}, "
                    f"p = {p_log:.3g}. Nivel de significancia: 0,05."
                )

# ---- Hallazgos -------------------------------------------------------------
with tab_find:
    st.subheader("Hallazgos: lo que los datos nos cuentan")
    st.caption("Esta sección resume el análisis completo (sin filtros) para quien no es experto en datos.")

    st.markdown("### 1. ¿Qué analicé?")
    st.markdown(
        f"Revisé una base de datos pública con **{fmt(N_TOTAL)} centrales eléctricas de {N_PAISES} países**. "
        "De cada una sabemos qué combustible usa, cuánta electricidad puede entregar como máximo (su "
        "*capacidad*, en megavatios) y, en cerca de la mitad de los casos, el año en que empezó a operar. "
        "Quise saber cómo se reparte esa capacidad entre los distintos combustibles y cómo ha cambiado con el tiempo."
    )

    st.markdown("### 2. ¿Qué encontré?")
    st.markdown(
        f"- Hay **muchas centrales pequeñas y pocas gigantes**. La central típica entrega unos {fmt(MEDIANA)} MW, "
        f"pero el promedio es de {fmt(PROMEDIO)} MW porque algunas, como {MAYOR['name']} en "
        f"{MAYOR['country_long']} ({fmt(MAYOR['capacity_mw'])} MW), son enormes.\n"
        "- Las centrales de **hidroeléctrica, solar y eólica son las más numerosas**, pero las de **carbón y gas "
        f"son más grandes**: en promedio, una central de carbón ({fmt(MEDIA_CARBON)} MW) mide "
        f"{fmt(MEDIA_CARBON / MEDIA_GAS, 1)} veces lo que una de gas ({fmt(MEDIA_GAS)} MW).\n"
        f"- **Carbón, gas e hidroeléctrica juntos aportan el {fmt(PCT_TOP3)} % de toda la capacidad**.\n"
        "- La capacidad instalada **crece con fuerza desde el año 2000**. La solar y la eólica empiezan "
        "tarde, algo que puedes ver en la pestaña *Visualizaciones* dejando solo esos dos combustibles."
    )

    # Dos visualizaciones de la narrativa (datos completos)
    g1, g2 = st.columns(2)
    with g1:
        resumen = df.groupby("combustible").agg(n=("capacity_mw", "size"), cap=("capacity_mw", "sum"))
        resumen["% de las centrales"] = resumen["n"] / resumen["n"].sum() * 100
        resumen["% de la capacidad"] = resumen["cap"] / resumen["cap"].sum() * 100
        top = resumen.sort_values("cap", ascending=False).head(6)[["% de las centrales", "% de la capacidad"]]
        fig, ax = plt.subplots(figsize=(7, 4.5))
        top.plot(kind="bar", ax=ax, color=["#9ecae1", "#08519c"])
        ax.set_title("Muchas centrales no siempre significan mucha capacidad")
        ax.set_xlabel("")
        ax.set_ylabel("Porcentaje del total (%)")
        ax.tick_params(axis="x", rotation=30)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    with g2:
        d = df.dropna(subset=["commissioning_year"]).copy()
        d["commissioning_year"] = d["commissioning_year"].astype(int)
        d = d[d["commissioning_year"].between(1900, 2018)]
        acum = d.groupby("commissioning_year")["capacity_mw"].sum().sort_index().cumsum() / 1000
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.plot(acum.index, acum.values, color="#08519c")
        ax.axvline(2000, color="gray", linestyle="--", linewidth=1)
        ax.annotate("Año 2000", xy=(2000, acum.max() * 0.05), xytext=(1960, acum.max() * 0.35),
                    arrowprops=dict(arrowstyle="->", color="gray"), color="gray")
        ax.set_title("La capacidad instalada se acelera desde el año 2000")
        ax.set_xlabel("Año de inicio de operación")
        ax.set_ylabel("Capacidad acumulada (miles de MW)")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            f"Solo incluye las centrales que informan su año de inicio (alrededor de {fmt(100 - PCT_SIN_ANIO)} %)."
        )

    st.markdown("### 3. ¿Qué significa?")
    st.markdown(
        "Contar centrales y medir capacidad cuentan historias distintas: la energía solar y eólica tiene "
        "muchísimas instalaciones, pero aporta una parte pequeña de la capacidad total de la base de datos, "
        "mientras que unas pocas plantas grandes de carbón, gas e hidroeléctrica sostienen la mayor parte. "
        "Además, la diferencia de tamaño entre carbón y gas **no parece casualidad**. Los datos describen "
        "*qué* hay, pero no explican *por qué*: no podemos afirmar, por ejemplo, que el tipo de combustible "
        "sea la causa del tamaño de una central."
    )

    corr_df = df[["capacity_mw", "estimated_generation_gwh"]].dropna()
    r_cap_gen = corr_df["capacity_mw"].corr(corr_df["estimated_generation_gwh"])
    pct_gen_medida = df["generation_gwh_2016"].notna().mean() * 100
    st.markdown("#### Tamaño de la central y electricidad que se espera que produzca")
    st.markdown(
        f"Las centrales más grandes tienen también una generación de electricidad estimada mayor: la relación es "
        f"muy fuerte (**{fmt(r_cap_gen, 2)}** en una escala de 0 a 1). Pero esa cifra de generación no se midió en "
        "cada central: se calcula a partir de su tamaño y del combustible que usa. Por eso es natural que ambas suban "
        "juntas, y este resultado **no demuestra** que el tamaño sea la causa de lo que realmente produce una central. "
        f"La generación realmente medida existe solo para cerca de {fmt(pct_gen_medida)} % de las centrales (año 2016)."
    )

    st.markdown("### 4. ¿Qué se recomendaría?")
    st.markdown(
        "- **Comparar combustibles por capacidad y no solo por número de centrales**, para no sobrestimar el "
        "peso de las fuentes con muchas instalaciones pequeñas.\n"
        "- **Usar la central típica (mediana) junto al promedio** al presentar tamaños, porque unas pocas "
        "centrales gigantes distorsionan el promedio.\n"
        "- **No usar la generación estimada para proyectar ingresos o producción**: conviene apoyarse en "
        "mediciones reales de generación, que hoy cubren una parte pequeña de las centrales.\n"
        "- **No tomar decisiones de planificación con esta base tal como está**: es de hacia 2017-2018, a "
        f"cerca de la mitad de las centrales ({fmt(PCT_SIN_ANIO)} %) le falta el año de inicio y hay unas pocas "
        "coordenadas erróneas. Convendría actualizarla.\n"
        "- **Seguir la evolución de solar y eólica** con datos recientes, porque en estos datos aparecen más "
        "tarde que el carbón o el gas."
    )

st.divider()
st.caption(
    "Fuente: Global Power Plant Database, World Resources Institute (versión de Kaggle). "
    "Trabajo académico – Programación para el análisis de datos, UNAD."
)
