# Dashboard: Patrones de criminalidad en Chicago (2015-2016)
# Taller de Visualizacion de la Informacion 2026-2 - Version 3.0.0

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Criminalidad en Chicago", layout="wide")

ROJO = "#B0262E"
GRIS = "#8E939A"
COLORES_ANIO = {"2015": GRIS, "2016": ROJO}
DIAS = ["Lun", "Mar", "Mie", "Jue", "Vie", "Sab", "Dom"]
MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
# Mismos colores para las mismas categorias en todos los graficos
COLORES_CAT = {"Con arresto": ROJO, "Sin arresto": GRIS, "Doméstico": ROJO, "No doméstico": GRIS, "OTRO": "#C9C3B8"}

# Nombres de las 77 Community Areas de Chicago
AREAS = {
    1: "Rogers Park", 2: "West Ridge", 3: "Uptown", 4: "Lincoln Square", 5: "North Center",
    6: "Lake View", 7: "Lincoln Park", 8: "Near North Side", 9: "Edison Park", 10: "Norwood Park",
    11: "Jefferson Park", 12: "Forest Glen", 13: "North Park", 14: "Albany Park", 15: "Portage Park",
    16: "Irving Park", 17: "Dunning", 18: "Montclare", 19: "Belmont Cragin", 20: "Hermosa",
    21: "Avondale", 22: "Logan Square", 23: "Humboldt Park", 24: "West Town", 25: "Austin",
    26: "West Garfield Park", 27: "East Garfield Park", 28: "Near West Side", 29: "North Lawndale",
    30: "South Lawndale", 31: "Lower West Side", 32: "Loop", 33: "Near South Side", 34: "Armour Square",
    35: "Douglas", 36: "Oakland", 37: "Fuller Park", 38: "Grand Boulevard", 39: "Kenwood",
    40: "Washington Park", 41: "Hyde Park", 42: "Woodlawn", 43: "South Shore", 44: "Chatham",
    45: "Avalon Park", 46: "South Chicago", 47: "Burnside", 48: "Calumet Heights", 49: "Roseland",
    50: "Pullman", 51: "South Deering", 52: "East Side", 53: "West Pullman", 54: "Riverdale",
    55: "Hegewisch", 56: "Garfield Ridge", 57: "Archer Heights", 58: "Brighton Park", 59: "McKinley Park",
    60: "Bridgeport", 61: "New City", 62: "West Elsdon", 63: "Gage Park", 64: "Clearing",
    65: "West Lawn", 66: "Chicago Lawn", 67: "West Englewood", 68: "Englewood",
    69: "Greater Grand Crossing", 70: "Ashburn", 71: "Auburn Gresham", 72: "Beverly",
    73: "Washington Heights", 74: "Mount Greenwood", 75: "Morgan Park", 76: "O'Hare", 77: "Edgewater",
}


def numero(n):
    return f"{n:,}".replace(",", ".")


def pct(x):
    return f"{x:.1f} %".replace(".", ",")


# Carga de datos (datos limpios del Certamen 2)
@st.cache_data
def cargar_datos():
    df = pd.read_csv("data/chicago_2015_2016_limpio.csv.gz", parse_dates=["Date"])
    df["Anio"] = df["Year"].astype(str)
    df["Mes"] = df["Date"].dt.month
    df["Hora"] = df["Date"].dt.hour
    df["Dia"] = df["Date"].dt.dayofweek.map(dict(enumerate(DIAS)))
    df["Area"] = df["Community Area"].map(AREAS)
    df["Arresto"] = df["Arrest"].map({True: "Con arresto", False: "Sin arresto"})
    df["Domestico"] = df["Domestic"].map({True: "Doméstico", False: "No doméstico"})
    return df


df = cargar_datos()

# Encabezado
# Foto de Chicago para dar contexto (Wikimedia Commons, CC BY-SA 3.0)
FOTO_CHICAGO = ("https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/"
                "Chicago_from_North_Avenue_Beach_June_2015_panorama_2.jpg/"
                "1920px-Chicago_from_North_Avenue_Beach_June_2015_panorama_2.jpg")
st.image(FOTO_CHICAGO, width="stretch",
         caption="Chicago desde North Avenue Beach, junio de 2015. Foto: King of Hearts, Wikimedia Commons (CC BY-SA 3.0).")

st.title("Patrones de criminalidad en Chicago, 2015-2016")
st.markdown(
    "**Pregunta del dashboard:** ¿dónde, cuándo y qué tipo de delitos se concentran en Chicago, "
    "y cómo cambió el arresto en 2016?"
)
st.markdown(
    "**Contexto.** Chicago (Illinois) es la tercera ciudad más poblada de Estados Unidos, con cerca de "
    "2,7 millones de habitantes repartidos en 77 áreas comunitarias (Community Areas). Cada delito que "
    "registra la policía de Chicago queda con su tipo, lugar, fecha, hora, ubicación y si hubo arresto. "
    "Aquí se usan los registros de 2015 y 2016: el total de delitos casi no cambió entre esos años, "
    "pero los homicidios subieron y el arresto bajó."
)
st.caption(
    "Para equipos de planificación de patrullaje. Datos: Crimes in Chicago (Kaggle), "
    "528.455 delitos limpios del Certamen 2. Versión 3.0.0."
)

# Sidebar: filtros globales (afectan a todo el dashboard)
with st.sidebar:
    st.header("Filtros")
    anios = st.multiselect("Año", ["2015", "2016"], default=["2015", "2016"])
    lista_tipos = df["Primary Type"].value_counts().index.tolist()
    tipos = st.multiselect(
        "Tipo de delito", lista_tipos, placeholder="Todos los tipos",
        help="Si lo dejas vacío se muestran todos los tipos."
    )
    hora_min, hora_max = st.slider("Hora del día", min_value=0, max_value=23, value=(0, 23))

# Aplicar los filtros con una mascara
mask = df["Anio"].isin(anios) & df["Hora"].between(hora_min, hora_max)
if tipos:
    mask &= df["Primary Type"].isin(tipos)

dff = df[mask]

if dff.empty:
    st.warning("No hay delitos con esos filtros. Cambia la selección en el panel lateral.")
    st.stop()

st.sidebar.caption(f"{numero(len(dff))} delitos seleccionados de {numero(len(df))}.")

# KPIs
arresto_total = df["Arrest"].mean() * 100
domestico_total = df["Domestic"].mean() * 100
arresto_f = dff["Arrest"].mean() * 100
domestico_f = dff["Domestic"].mean() * 100

k1, k2, k3, k4 = st.columns(4)
k1.metric("Delitos", numero(len(dff)), delta=f"{pct(len(dff) / len(df) * 100)} del total", delta_color="off")
k2.metric("Con arresto", pct(arresto_f), delta=f"{arresto_f - arresto_total:+.1f} pp frente al total".replace(".", ","))
k3.metric("Violencia doméstica", pct(domestico_f),
          delta=f"{domestico_f - domestico_total:+.1f} pp frente al total".replace(".", ","), delta_color="inverse")
k4.metric("Tipo más frecuente", dff["Primary Type"].mode()[0])

tab1, tab2, tab3, tab4 = st.tabs(["Qué delitos", "Cuándo", "Dónde", "Relaciones"])

# ---------------- Que delitos ----------------
with tab1:
    c1, c2 = st.columns([3, 2])
    with c1:
        # Control local: solo afecta a este grafico
        ver_por = st.selectbox("Ver el top 10 por", ["Tipo de delito", "Lugar del delito"], key="sel_top")
        col = "Primary Type" if ver_por == "Tipo de delito" else "Location Description"
        top = dff[col].value_counts().head(10).reset_index()
        top.columns = [ver_por, "Delitos"]
        top["Porcentaje"] = (top["Delitos"] / len(dff) * 100).round(2)
        fig = px.bar(top, x="Delitos", y=ver_por, orientation="h", text="Delitos",
                     hover_data={"Porcentaje": ":.2f"}, color_discrete_sequence=[ROJO],
                     title=f"Top 10 por {ver_por.lower()}")
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_title="Cantidad de delitos", yaxis_title="")
        st.plotly_chart(fig, width="stretch")
    with c2:
        top8 = dff["Primary Type"].value_counts().head(8).index
        d8 = dff[dff["Primary Type"].isin(top8)]
        arbol = d8.groupby(["Primary Type", "Arresto"]).size().reset_index(name="Delitos")
        # Datos de cada tipo para el tooltip (son iguales en sus dos hojas, por eso tambien salen en el tipo)
        por_tipo = d8.groupby("Primary Type").agg(Total=("Arrest", "size"), Pct_arresto=("Arrest", "mean")).reset_index()
        por_tipo["Pct_arresto"] = (por_tipo["Pct_arresto"] * 100).round(1)
        arbol = arbol.merge(por_tipo, on="Primary Type")
        fig = px.treemap(arbol, path=["Primary Type", "Arresto"], values="Delitos", color="Arresto",
                         color_discrete_map={"Con arresto": ROJO, "Sin arresto": "#D9D5CF", "(?)": "#F4F2EE"},
                         hover_name="Primary Type",
                         hover_data={"Total": True, "Pct_arresto": True, "Arresto": False},
                         labels={"labels": "Grupo", "parent": "Tipo", "id": "Ruta", "Total": "Delitos del tipo",
                                 "Pct_arresto": "Arresto del tipo (%)"},
                         title="Arresto dentro de los 8 tipos más frecuentes")
        st.plotly_chart(fig, width="stretch")

# ---------------- Cuando ----------------
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        por_mes = dff.groupby(["Anio", "Mes"]).agg(Delitos=("Arrest", "size"), Arrestos=("Arrest", "sum")).reset_index()
        por_mes["Nombre mes"] = por_mes["Mes"].map(dict(enumerate(MESES, start=1)))
        fig = px.line(por_mes, x="Mes", y="Delitos", color="Anio", markers=True, color_discrete_map=COLORES_ANIO,
                      hover_name="Nombre mes", hover_data={"Arrestos": True, "Mes": False},
                      labels={"Anio": "Año", "Mes": "Mes (1 = enero)", "Delitos": "Cantidad de delitos",
                              "Arrestos": "Delitos con arresto"},
                      title="Delitos por mes")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, width="stretch")
    with c2:
        arresto_mes = dff.groupby(["Anio", "Mes"]).agg(Arresto=("Arrest", "mean"), Delitos=("Arrest", "size")).reset_index()
        arresto_mes["Arresto"] = (arresto_mes["Arresto"] * 100).round(2)
        arresto_mes["Nombre mes"] = arresto_mes["Mes"].map(dict(enumerate(MESES, start=1)))
        fig = px.line(arresto_mes, x="Mes", y="Arresto", color="Anio", markers=True, color_discrete_map=COLORES_ANIO,
                      hover_name="Nombre mes", hover_data={"Delitos": True, "Mes": False},
                      labels={"Anio": "Año", "Mes": "Mes (1 = enero)", "Arresto": "Delitos con arresto (%)",
                              "Delitos": "Delitos del mes"},
                      title="Porcentaje de delitos con arresto por mes")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, width="stretch")

    c3, c4 = st.columns([2, 3])
    with c3:
        # Radar: como se reparten los delitos de cada año entre las 24 horas
        radar = dff.groupby(["Anio", "Hora"]).size().reset_index(name="Delitos")
        radar["Porcentaje"] = (radar["Delitos"] / radar.groupby("Anio")["Delitos"].transform("sum") * 100).round(2)
        radar["Hora del día"] = radar["Hora"].astype(str).str.zfill(2) + " h"
        fig = px.line_polar(radar, r="Porcentaje", theta="Hora del día", color="Anio", line_close=True, markers=True,
                            color_discrete_map=COLORES_ANIO, hover_name="Hora del día",
                            hover_data={"Delitos": True, "Hora del día": False},
                            labels={"Anio": "Año", "Porcentaje": "Delitos del año (%)", "Delitos": "Cantidad de delitos"},
                            title="Reparto de los delitos por hora del día (%)")
        fig.update_layout(margin={"l": 60, "r": 40})
        st.plotly_chart(fig, width="stretch")
        st.caption("Con todos los datos las dos líneas casi se superponen: el mínimo es a las 05 h (1,5 % de los delitos) "
                   "y el máximo a las 18 h (5,8 %). El horario no cambió entre 2015 y 2016.")
    with c4:
        tabla = pd.crosstab(dff["Dia"], dff["Hora"]).reindex(DIAS).fillna(0)
        fig = px.imshow(tabla, color_continuous_scale="Reds", aspect="auto",
                        labels={"x": "Hora del día (0 a 23)", "y": "Día de la semana", "color": "Cantidad de delitos"},
                        title="Delitos por día de la semana y hora")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, width="stretch")

# ---------------- Donde ----------------
with tab3:
    # Coordenadas validas: dentro del rectangulo de Chicago (descarta nulos, ceros y puntos fuera de la ciudad)
    validas = dff["Latitude"].between(41.6, 42.1) & dff["Longitude"].between(-88, -87.5)
    nulos = dff["Latitude"].isnull().sum()
    ceros = ((dff["Latitude"] == 0) | (dff["Longitude"] == 0)).sum()
    fuera = len(dff) - validas.sum() - nulos - ceros
    df_mapa = dff[validas]
    st.caption(
        f"Coordenadas inválidas: {numero(nulos)} sin ubicación, {numero(ceros)} en cero y {numero(fuera)} fuera de Chicago. "
        f"Se excluyen solo de los mapas; quedan {numero(len(df_mapa))} delitos con ubicación."
    )

    if df_mapa.empty:
        st.info("Con estos filtros no quedan delitos con ubicación para dibujar en el mapa.")
    else:
        centro = {"lat": 41.835, "lon": -87.70}
        # Control local: color de los puntos
        color_por = st.selectbox("Color de los puntos", ["Tipo de delito", "Arresto", "Violencia doméstica"], key="sel_color")
        muestra = df_mapa.sample(min(30000, len(df_mapa)), random_state=42).copy()
        top8_mapa = df_mapa["Primary Type"].value_counts().head(8).index
        muestra["Tipo de delito"] = muestra["Primary Type"].where(muestra["Primary Type"].isin(top8_mapa), "OTRO")
        muestra["Violencia doméstica"] = muestra["Domestico"]
        orden = {"Tipo de delito": list(top8_mapa) + ["OTRO"], "Arresto": ["Con arresto", "Sin arresto"],
                 "Violencia doméstica": ["Doméstico", "No doméstico"]}
        fig = px.scatter_map(muestra, lat="Latitude", lon="Longitude", color=color_por,
                             category_orders=orden, color_discrete_map=COLORES_CAT, hover_name="Primary Type",
                             hover_data={"Area": True, "Location Description": True, "Date": "|%d-%m-%Y %H:%M",
                                         "Arresto": True, "Latitude": False, "Longitude": False, color_por: False},
                             labels={"Area": "Community Area", "Location Description": "Lugar", "Date": "Fecha"},
                             center=centro, zoom=9.5, height=750, opacity=0.5, map_style="carto-positron",
                             title=f"Mapa de puntos (muestra de {numero(len(muestra))}, random_state=42)")
        fig.update_traces(marker={"size": 4})
        st.plotly_chart(fig, width="stretch")

        top_areas = df_mapa["Area"].value_counts().head(3)
        st.markdown(
            "**Lectura del mapa de puntos (con todos los datos).** Los puntos se juntan en el centro (Loop y Near North Side) "
            "y en el oeste (Austin, Humboldt Park y los Garfield Park). Al colorear por tipo, el centro es sobre todo hurto "
            "(THEFT) y el oeste mezcla agresiones (BATTERY) y narcóticos. Al colorear por arresto, los puntos con arresto "
            "aparecen más en el oeste, donde están los casos de drogas. El extremo norte y O'Hare casi no tienen puntos. "
            "Esto implica que no basta con poner más patrullas: el tipo de respuesta tiene que cambiar según la zona."
        )
        st.caption("Con los filtros actuales, las áreas con más delitos son: "
                   + ", ".join(f"{a} ({numero(n)})" for a, n in top_areas.items()) + ".")

        # Se agrupan los delitos en celdas de 0,001 grados para no dibujar medio millon de puntos
        grilla = df_mapa.assign(Latitud=df_mapa["Latitude"].round(3), Longitud=df_mapa["Longitude"].round(3))
        grilla = grilla.groupby(["Latitud", "Longitud"]).size().reset_index(name="Delitos")
        fig = px.density_map(grilla, lat="Latitud", lon="Longitud", z="Delitos", radius=8,
                             hover_data={"Delitos": True, "Latitud": ":.3f", "Longitud": ":.3f"},
                             labels={"Delitos": "Delitos en la celda"},
                             center=centro, zoom=9.5, height=750, map_style="carto-positron",
                             color_continuous_scale="Reds",
                             title="Mapa de densidad (delitos por celda de 0,001 grados)")
        st.plotly_chart(fig, width="stretch")

        st.markdown(
            "**Lectura del mapa de densidad (con todos los datos).** La zona más intensa es el Loop, cerca de la latitud 41,88. "
            "La segunda mancha es el oeste, más extensa pero menos concentrada. En el sur hay focos más débiles entre 41,74 "
            "y 41,80 (Englewood, Greater Grand Crossing y South Shore). El norte se ve casi vacío y O'Hare aparece como un "
            "punto aislado al noroeste. Esto sugiere reforzar el centro en los horarios de hurto y mantener patrullaje "
            "constante en el oeste y el sur."
        )

# ---------------- Relaciones ----------------
with tab4:
    # Categorias paralelas: como se combinan tipo, lugar, violencia domestica y arresto
    paralelas = dff.sample(min(30000, len(dff)), random_state=42).copy()
    top_tipos = dff["Primary Type"].value_counts().head(6).index
    top_lugares = dff["Location Description"].value_counts().head(4).index
    paralelas["Tipo"] = paralelas["Primary Type"].where(paralelas["Primary Type"].isin(top_tipos), "OTRO")
    paralelas["Lugar"] = paralelas["Location Description"].where(paralelas["Location Description"].isin(top_lugares), "OTRO")
    # Color continuo: % de arresto del tipo de delito de cada fila
    paralelas["Arresto del tipo"] = (paralelas.groupby("Tipo")["Arrest"].transform("mean") * 100).round(1)
    fig = px.parallel_categories(paralelas, dimensions=["Tipo", "Lugar", "Domestico", "Arresto"],
                                 color="Arresto del tipo", color_continuous_scale="Reds",
                                 labels={"Tipo": "Tipo de delito", "Lugar": "Lugar", "Domestico": "Violencia doméstica",
                                         "Arresto": "Arresto", "Arresto del tipo": "Arresto del tipo (%)"},
                                 title=f"Cómo se combinan tipo, lugar, violencia doméstica y arresto "
                                       f"(muestra de {numero(len(paralelas))}, random_state=42)", height=560)
    fig.update_layout(margin={"l": 150})
    st.plotly_chart(fig, width="stretch")
    st.caption("El color de cada banda es el % de arresto de su tipo de delito: las bandas rojas (narcóticos) terminan casi "
               "todas en «Con arresto» y las claras (hurto, daño) en «Sin arresto». Al pasar el cursor por una categoría "
               "se ve cuántos delitos tiene y qué parte de la muestra representa.")

    areas = dff.groupby("Area").agg(
        Delitos=("Primary Type", "size"),
        Arresto=("Arrest", "mean"),
        Narcoticos=("Primary Type", lambda s: (s == "NARCOTICS").mean()),
        Domestico=("Domestic", "mean"),
    ).reset_index()
    for c in ["Arresto", "Narcoticos", "Domestico"]:
        areas[c] = (areas[c] * 100).round(1)
    fig = px.scatter(areas, x="Narcoticos", y="Arresto", size="Delitos", color="Domestico",
                     hover_name="Area", hover_data={"Delitos": ":,", "Domestico": ":.1f"},
                     color_continuous_scale="Reds", size_max=40,
                     labels={"Narcoticos": "Delitos de narcóticos en el área (%)",
                             "Arresto": "Delitos con arresto en el área (%)",
                             "Domestico": "Domésticos (%)"},
                     title="Arresto y narcóticos en las 77 Community Areas (tamaño = cantidad de delitos)")
    st.plotly_chart(fig, width="stretch")
    # La correlacion solo tiene sentido si las dos columnas varian entre areas
    if len(areas) > 2 and areas["Narcoticos"].std() > 0 and areas["Arresto"].std() > 0:
        r = areas["Narcoticos"].corr(areas["Arresto"])
        st.caption(f"Correlación de Pearson entre % de narcóticos y % de arresto con los filtros actuales: {r:.2f}".replace(".", ","))
    st.caption("Si filtras por tipo de delito, los porcentajes se calculan dentro de los tipos elegidos.")

# Hallazgos
st.subheader("Hallazgos principales (Certamen 2)")
h1, h2, h3 = st.columns(3)
h1.markdown("**Dos perfiles de ciudad.** El centro y el norte concentran hurtos (53,4 % en el Loop); "
            "el oeste y el sur, violencia, casos domésticos y narcóticos.")
h2.markdown("**El quiebre de 2016.** El total casi no cambia (+0,9 %), pero los homicidios suben 55,3 % "
            "y el arresto baja de 26,4 % a 19,0 %.")
h3.markdown("**El arresto depende del delito.** Narcóticos tiene 99,9 % de arresto y robo a vivienda 4,4 %. "
            "El % de arresto de un área refleja sus casos de drogas.")

# Datos filtrados
with st.expander("Ver datos filtrados"):
    st.dataframe(dff[["Date", "Primary Type", "Location Description", "Arresto", "Domestico", "District",
                       "Area", "Latitude", "Longitude"]].head(1000), width="stretch", hide_index=True)
    st.caption(f"Primeras 1.000 filas de {numero(len(dff))}.")
