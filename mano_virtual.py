import time
import serial
from math import cos, sin
from vpython import canvas, box, cylinder, sphere, vector, color, label, rate, radians

# Configuracion de puerto serial y modo de prueba
puerto = 'COM5' # Puerto serial para comunicacion con ESP32
baudios = 115200 # Velocidad de comunicacion serial
usar_teclado = True # True para usar teclado (0, 1, 2) en lugar de datos reales del ESP32; False para usar datos reales del ESP32



# Ventana 3D y vista de camara
escena = canvas(
    title="<b>Simulador de mano derecha 3D</b>",
    width=1100,
    height=680,
    background=vector(0.09, 0.11, 0.14),
    center=vector(0.0, 0.55, 0.75),
    forward=vector(0.30, -0.52, -0.80)
)

# Paleta de colores del modelo
c_blanco = vector(0.90, 0.92, 0.95)
c_palma  = vector(0.78, 0.82, 0.86)
c_junta  = vector(0.22, 0.25, 0.30)
c_azul   = vector(0.05, 0.65, 0.85)
c_yema   = vector(0.32, 0.36, 0.42)

# Mesa de apoyo
mesa   = box(pos=vector(0, -0.05, 1.0), size=vector(9.0, 0.10, 7.5), color=vector(0.16, 0.19, 0.23))
tapete = box(pos=vector(0, 0.005, 1.0), size=vector(5.2, 0.01, 4.4), color=vector(0.12, 0.15, 0.19))
sombra = cylinder(pos=vector(0.0, 0.012, 0.8), axis=vector(0, 0.01, 0), radius=1.55, color=vector(0.05, 0.06, 0.08), opacity=0.55)

# Antebrazo, muñeca y palma derecha (en supinacion)
antebrazo  = cylinder(pos=vector(0, 0.42, -2.4), axis=vector(0, -0.06, 1.6), radius=0.56, color=c_junta)
muñeca     = cylinder(pos=vector(0, 0.36, -0.82), axis=vector(0, 0, 0.22), radius=0.50, color=c_azul)
dorso      = box(pos=vector(0.0, 0.18, 0.25), size=vector(1.85, 0.14, 1.75), color=c_blanco)
palma      = box(pos=vector(0.0, 0.33, 0.25), size=vector(1.92, 0.20, 1.82), color=c_palma)
base_pulgar_palma = sphere(pos=vector(-0.62, 0.38, -0.05), radius=0.38, color=c_blanco)

# Dimensiones de los 4 dedos
medidas_dedos = [
    {"nombre": "Indice",  "x": -0.72, "l1": 0.72, "l2": 0.48, "l3": 0.34, "r": 0.155},
    {"nombre": "Medio",   "x": -0.22, "l1": 0.80, "l2": 0.54, "l3": 0.36, "r": 0.165},
    {"nombre": "Anular",  "x":  0.28, "l1": 0.74, "l2": 0.49, "l3": 0.34, "r": 0.155},
    {"nombre": "Menique", "x":  0.76, "l1": 0.58, "l2": 0.38, "l3": 0.28, "r": 0.135},
]

# Construccion de falanges y articulaciones de cada dedo
dedos = []
for m in medidas_dedos:
    base = vector(m["x"], 0.32, 1.15)
    j1 = sphere(pos=base, radius=m["r"] * 1.08, color=c_junta)
    f1 = cylinder(pos=base, axis=vector(0, 0, m["l1"]), radius=m["r"], color=c_blanco)
    j2 = sphere(pos=base + f1.axis, radius=m["r"] * 1.02, color=c_junta)
    f2 = cylinder(pos=j2.pos, axis=vector(0, 0, m["l2"]), radius=m["r"] * 0.92, color=c_blanco)
    j3 = sphere(pos=j2.pos + f2.axis, radius=m["r"] * 0.94, color=c_junta)
    f3 = cylinder(pos=j3.pos, axis=vector(0, 0, m["l3"]), radius=m["r"] * 0.84, color=c_yema)

    dedos.append({
        "medidas": m,
        "base": base,
        "f1": f1, "j2": j2,
        "f2": f2, "j3": j3,
        "f3": f3,
        "ang_actual": 0.0,
        "ang_objetivo": 0.0
    })

# Construccion del pulgar derecho
pulgar_base = vector(-1.02, 0.32, 0.12)
pulgar_j1   = sphere(pos=pulgar_base, radius=0.19, color=c_junta)
pulgar_f1   = cylinder(pos=pulgar_base, axis=vector(-0.50, 0.10, 0.50), radius=0.17, color=c_blanco)
pulgar_j2   = sphere(pos=pulgar_base + pulgar_f1.axis, radius=0.175, color=c_junta)
pulgar_f2   = cylinder(pos=pulgar_j2.pos, axis=vector(-0.36, 0.12, 0.44), radius=0.155, color=c_yema)
pulgar_actual = 0.0
pulgar_objetivo = 0.0

# Etiqueta superior con el gesto activo
letrero = label(
    pos=vector(0, 2.35, 0.5),
    text="Mano Derecha (Palma Arriba) | Estado: REPOSO (0) | Confianza: --",
    height=17,
    box=True,
    color=color.white,
    background=vector(0.14, 0.18, 0.24)
)

# Funciones para cambiar el gesto de la mano y leer teclas
def cambiar_gesto(codigo, nombre="reposo", confianza=1.0):
    global pulgar_objetivo
    if codigo == 0:    # Reposo
        for d in dedos:
            d["ang_objetivo"] = radians(12)
        pulgar_objetivo = 0.0
        letrero.color = color.white
    elif codigo == 1:  # Pinza suave
        dedos[0]["ang_objetivo"] = radians(54)
        dedos[1]["ang_objetivo"] = radians(26)
        dedos[2]["ang_objetivo"] = radians(20)
        dedos[3]["ang_objetivo"] = radians(16)
        pulgar_objetivo = 1.0
        letrero.color = color.cyan
    elif codigo == 2:  # Puno cerrado
        for d in dedos:
            d["ang_objetivo"] = radians(74)
        pulgar_objetivo = 0.85
        letrero.color = color.green

    letrero.text = f"Mano Derecha | Gesto: {nombre.upper()} ({codigo}) | Confianza: {confianza*100:.0f}%"

def leer_tecla(evento):
    if evento.key == '0':
        cambiar_gesto(0, "reposo", 1.0)
    elif evento.key == '1':
        cambiar_gesto(1, "pinza_suave", 1.0)
    elif evento.key == '2':
        cambiar_gesto(2, "puño_cerrado", 1.0)

escena.bind('keydown', leer_tecla)

# Conexion serial con ESP32 si no se usa el teclado
esp = None
if not usar_teclado:
    try:
        esp = serial.Serial(puerto, baudios, timeout=0.01)
        time.sleep(2)
        esp.reset_input_buffer()
        print(f"Conectado a {puerto} a {baudios} baudios.")
    except Exception as error:
        print(f"No se pudo abrir {puerto} ({error}). Usa teclas 0, 1, 2.")

cambiar_gesto(0, "reposo", 1.0)

# Bucle principal de animacion (60 FPS)
while True:
    rate(60)

    if esp and esp.in_waiting > 0:
        try:
            linea = esp.readline().decode('utf-8', errors='ignore').strip()
            datos = linea.split(",")
            if len(datos) >= 3 and datos[0].isdigit():
                cambiar_gesto(int(datos[0]), datos[1], float(datos[2]))
        except Exception:
            pass

    # Actualizacion suave de los 4 dedos
    for d in dedos:
        d["ang_actual"] += (d["ang_objetivo"] - d["ang_actual"]) * 0.18
        a1 = d["ang_actual"]
        a2 = a1 * 1.40
        a3 = a1 * 1.75
        m = d["medidas"]

        v1 = vector(0, m["l1"] * sin(a1), m["l1"] * cos(a1))
        d["f1"].axis = v1
        d["j2"].pos = d["base"] + v1

        v2 = vector(0, m["l2"] * sin(a2), m["l2"] * cos(a2))
        d["f2"].pos = d["j2"].pos
        d["f2"].axis = v2
        d["j3"].pos = d["j2"].pos + v2

        v3 = vector(0, m["l3"] * sin(a3), m["l3"] * cos(a3))
        d["f3"].pos = d["j3"].pos
        d["f3"].axis = v3

    # Actualizacion suave de la oposicion del pulgar
    pulgar_actual += (pulgar_objetivo - pulgar_actual) * 0.18
    t = pulgar_actual
    pulgar_f1.axis = vector(-0.50 + 0.56 * t, 0.10 + 0.42 * t, 0.50 + 0.18 * t)
    pulgar_j2.pos = pulgar_base + pulgar_f1.axis
    pulgar_f2.pos = pulgar_j2.pos
    pulgar_f2.axis = vector(-0.36 + 0.58 * t, 0.12 + 0.34 * t, 0.44 - 0.05 * t)