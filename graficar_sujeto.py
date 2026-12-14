import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Ruta del archivo a revisar
archivo = "datos_sujetos/S15.csv" # Cambiar por el archivo que se desee graficar para análisis  (S01, S02, S03, ..., S15)
fs = 200.0

# Lectura del archivo CSV
df = pd.read_csv(archivo)
sujeto = df['sujeto_id'].iloc[0]

# Creación de subplots para las 4 gráficas
fig, axes = plt.subplots(2, 2, figsize=(13, 8))

colores = {-1: 'purple', 0: 'green', 1: 'blue', 2: 'orange'}
nombres = {
    -1: 'MVC (3s)',
    0: 'Reposo',
    1: 'Pinza suave',
    2: 'Puno cerrado'
}

# 1. Calibracion MVC
mvc = df[df['clase'] == -1]
t_mvc = mvc['muestra_idx'] / fs
mvc_max = mvc['valor_adc'].max()

axes[0, 0].plot(t_mvc, mvc['valor_adc'], color=colores[-1], linewidth=1)
axes[0, 0].axhline(mvc_max, color='red', linestyle='--', label=f"Max MVC: {mvc_max}")
axes[0, 0].set_title(f"Calibracion MVC - {sujeto}")
axes[0, 0].set_xlabel("Tiempo (s)")
axes[0, 0].set_ylabel("Valor ADC")
axes[0, 0].grid(True)
axes[0, 0].legend()

# 2. Ejemplo de señales en el tiempo para la repeticion 5
for c in [0, 1, 2]:
    sub = df[(df['clase'] == c) & (df['repeticion'] == 5)]
    t = sub['muestra_idx'] / fs
    axes[0, 1].plot(t, sub['valor_adc'], color=colores[c], label=nombres[c], alpha=0.8)

axes[0, 1].set_title("Senales sEMG (Repeticion 5)")
axes[0, 1].set_xlabel("Tiempo (s)")
axes[0, 1].set_ylabel("Valor ADC")
axes[0, 1].grid(True)
axes[0, 1].legend()

# 3. Promedio por repeticion (1 a 20)
for c in [0, 1, 2]:
    sub_clase = df[df['clase'] == c]
    promedios = sub_clase.groupby('repeticion')['valor_adc'].mean()
    axes[1, 0].plot(promedios.index, promedios.values, marker='o', color=colores[c], label=nombres[c])

axes[1, 0].set_title("Promedio ADC por repeticion")
axes[1, 0].set_xlabel("Repeticion")
axes[1, 0].set_ylabel("Promedio ADC")
axes[1, 0].set_xticks(range(1, 21, 2))
axes[1, 0].grid(True)
axes[1, 0].legend()

# 4. Caracteristicas MAV y RMS (ventanas de 200 ms = 40 muestras)
for c in [0, 1, 2]:
    mav_lista = []
    rms_lista = []
    sub_clase = df[df['clase'] == c]
    
    for r in range(1, 21):
        senal = sub_clase[sub_clase['repeticion'] == r]['valor_adc'].values / mvc_max
        for inicio in range(0, len(senal) - 40 + 1, 20):
            ventana = senal[inicio:inicio + 40]
            mav_lista.append(np.mean(np.abs(ventana)))
            rms_lista.append(np.sqrt(np.mean(ventana**2)))
            
    axes[1, 1].scatter(mav_lista, rms_lista, color=colores[c], label=nombres[c], alpha=0.6, s=25)

axes[1, 1].set_title("MAV vs RMS normalizados (ventanas 200 ms)")
axes[1, 1].set_xlabel("MAV / MVC")
axes[1, 1].set_ylabel("RMS / MVC")
axes[1, 1].grid(True)
axes[1, 1].legend()

plt.tight_layout()
plt.savefig(f"graficas_{sujeto}_emg.png", dpi=150)
plt.show()