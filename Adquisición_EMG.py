import os
import csv
import time
import serial
import numpy as np

# Configuración del puerto para la comunicación serial con el ESP32
puerto = 'COM5'
baudios = 115200
fs = 200          # Frecuencia de muestreo (Hz)
duracion = 2      # Segundos por repeticion
reps = 20         # Repeticiones por gesto
carpeta = "datos_sujetos"

# Definición de los gestos a registrar
gestos = {
    0: "Reposo (mano relajada)",
    1: "Pinza suave (pulgar e indice)",
    2: "Puño cerrado (fuerza firme)"
}

# Crear carpeta de salida si no existe
if not os.path.exists(carpeta):
    os.makedirs(carpeta)

def capturar_muestras(conexion, total_muestras):
    lecturas = []
    while len(lecturas) < total_muestras:
        linea = conexion.readline().decode('utf-8', errors='ignore').strip()
        if "EMG:" in linea:
            dato = linea.split("EMG:")[1].strip()
            if dato.isdigit():
                lecturas.append(int(dato))
        elif linea.isdigit():
            lecturas.append(int(linea))
    return lecturas

# Generación de ID consecutivo (S01, S02, ...) según los CSV ya guardados
existentes = [f for f in os.listdir(carpeta) if f.endswith(".csv")]
id_sugerido = f"S{len(existentes) + 1:02d}"

sujeto = input(f"ID del sujeto (Enter para {id_sugerido}): ").strip()
if sujeto == "":
    sujeto = id_sugerido

archivo_salida = os.path.join(carpeta, f"{sujeto}.csv")

# Abrir conexión serial con el ESP32
esp = serial.Serial(puerto, baudios, timeout=1)
time.sleep(2)
esp.reset_input_buffer()

muestras_por_rep = fs * duracion
print(f"\nIniciando registro sEMG para {sujeto}...")

with open(archivo_salida, mode='w', newline='') as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow(["sujeto_id", "clase", "repeticion", "muestra_idx", "valor_adc"])

    # Etapa 1: Calibración MVC (3 segundos)
    input("\nPaso 1: Calibracion MVC (3 s). Preparate y presiona Enter...")
    print("Listo en 1.5 s...", flush=True)
    time.sleep(1.5)
    esp.reset_input_buffer()
    print("\n>>> ¡HAZ EL GESTO AHORA: PUÑO CERRADO (3 SEGUNDOS)! <<<", flush=True)

    datos_mvc = capturar_muestras(esp, fs * 3)
    for idx, val in enumerate(datos_mvc):
        escritor.writerow([sujeto, -1, 1, idx, val])

    print(f"--- RELAJA --- | MVC listo -> Max: {np.max(datos_mvc)}, Promedio: {np.mean(datos_mvc):.1f}")
    if np.max(datos_mvc) < 300:
        print("Advertencia: Señal muy baja.")

    # Etapa 2: Registro de gestos (20 repeticiones cada uno)
    for clase_id, descripcion in gestos.items():
        input(f"\n========================================\nSiguiente clase ({clase_id}): {descripcion}.\nPresiona Enter para empezar...\n========================================")

        for rep in range(1, reps + 1):
            print(f"\n[Rep {rep}/{reps}] Relaja y preparate (1.5 s)...", flush=True)
            time.sleep(1.5)
            esp.reset_input_buffer()
            print(f">>> ¡HAZ EL GESTO AHORA ({descripcion.upper()})! <<<", flush=True)

            datos_rep = capturar_muestras(esp, muestras_por_rep)
            for idx, val in enumerate(datos_rep):
                escritor.writerow([sujeto, clase_id, rep, idx, val])

            aviso = ""
            if np.max(datos_rep) == 0 and clase_id != 0:
                aviso = " (Advertencia: Lectura en ceros)"
            elif np.max(datos_rep) >= 4090:
                aviso = " (Advertencia: Señal saturada)"

            print(f"--- RELAJA --- | Min: {np.min(datos_rep)} | Prom: {np.mean(datos_rep):.1f} | Max: {np.max(datos_rep)}{aviso}", flush=True)

esp.close()
print(f"\nListo, archivo guardado en {archivo_salida}")