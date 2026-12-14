import os
import pandas as pd

# Ajuste de formato para Edge Impulse, requiere que los archivos CSV tengan columnas "timestamp" y "valor_adc".
carpeta_origen = "datos_sujetos"
carpeta_salida = "datos_edge_impulse"
fs = 200

# Definición de nombres de gestos para los archivos de salida
nombres = {
    0: "reposo",
    1: "pinza_suave",
    2: "puno_cerrado"
}

# Crear carpeta de salida si no existe
if not os.path.exists(carpeta_salida):
    os.makedirs(carpeta_salida)

for archivo in os.listdir(carpeta_origen):
    if archivo.endswith(".csv"):
        ruta = os.path.join(carpeta_origen, archivo)
        df = pd.read_csv(ruta)
        sujeto = df["sujeto_id"].iloc[0]

        for c in [0, 1, 2]:
            etiqueta = nombres[c]
            sub_clase = df[df["clase"] == c]

            for r in range(1, 21):
                rep_df = sub_clase[sub_clase["repeticion"] == r]
                tiempo = rep_df["muestra_idx"].values * (1000.0 / fs)

                salida = pd.DataFrame({
                    "timestamp": tiempo,
                    "valor_adc": rep_df["valor_adc"].values
                })

                nombre_csv = f"{etiqueta}.{sujeto}_rep{r}.csv"
                salida.to_csv(os.path.join(carpeta_salida, nombre_csv), index=False)

print("Listo, archivos guardados en:", carpeta_salida)
