# Criminalidad en Chicago 2015-2016

Dashboard del examen de Taller de Visualización de la Información (UDD, 2026-2). Usa los mismos datos y el mismo análisis del Certamen 2, pero con gráficos interactivos.

La idea es ver dónde, cuándo y qué tipo de delitos se concentran en Chicago, y cómo cambió el arresto en 2016. Está pensado para quienes planifican el patrullaje.

App: https://criminalidad-chicago-tvi.streamlit.app

Versión final 3.0.0 (Hito 2). La beta que presentamos en el Hito 1 quedó en el release v2.1.0-beta.

![Captura de la app](docs/captura_final.png)

## Qué tiene

- Filtros por año, tipo de delito y hora
- 4 KPIs
- Cuatro pestañas: qué delitos, cuándo, dónde y relaciones
- Treemap de arresto dentro de cada tipo de delito
- Radar con el reparto de los delitos por hora
- Mapa de puntos y mapa de densidad, cada uno con su lectura
- Categorías paralelas: tipo, lugar, violencia doméstica y arresto
- Tabla con los datos filtrados

## Cambios desde la beta

- Foto de Chicago y un párrafo de contexto al inicio, que fue lo que nos pidió el profesor en el Hito 1
- Categorías paralelas con color continuo
- Radar por hora con line_close=True
- hover_data en los gráficos que no lo tenían
- Una lectura escrita junto a cada mapa
- Las coordenadas fuera de Chicago también se filtran

## Datos

Crimes in Chicago, de Kaggle: https://www.kaggle.com/datasets/currie32/crimes-in-chicago

Usamos el archivo limpio del Certamen 2 (años 2015 y 2016, 528.455 delitos), que está en la carpeta data. Pesa 7 MB, así que no hizo falta trabajar con una muestra. Solo el mapa de puntos y las categorías paralelas usan 30.000 delitos elegidos al azar (random_state=42) para que carguen rápido. La limpieza está en preparar_datos.py.

La foto del encabezado es "Chicago from North Avenue Beach June 2015 panorama 2", de King of Hearts, en Wikimedia Commons (CC BY-SA 3.0).

## Cómo ejecutarla

```
pip install -r requirements.txt
streamlit run app.py
```

## Integrantes

Diego Sabando, Julio Cerda y Cristóbal Gacitúa
