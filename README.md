# Real-Time Control of a Virtual Hand Using sEMG and TinyML on ESP32

Low-cost, single-channel surface electromyography (sEMG) control system based on an **AR4486** analog sensor and an **ESP32** microcontroller running an 8-bit quantized neural network (**Edge Impulse EON Compiler**) to drive a 3D articulated right-hand model in **VPython**.

## Repository Structure
* `Adquisición_EMG.py`: Serial acquisition script (`COM5`, 115,200 baud, 200 Hz) with initial 3 s resting/MVC calibration and trial labeling (`reposo`, `pinza_suave`, `puno_cerrado`).
* `ajuste_formato_EI.py`: Preprocessing script to convert raw `.csv` recordings into Edge Impulse compatible time-series format.
* `graficar_sujeto.py`: Exploratory time-domain analysis and visualization of MVC calibration, raw trials, repetition averages, and MAV vs. RMS envelopes.
* `mano_virtual.py`: Real-time 3D kinematic right-hand simulator in VPython with exponential joint smoothing and keyboard override (`0`, `1`, `2`).
* `esp32_firmware.ino`: Embedded acquisition (GPIO34 ADC @ 200 Hz), 300 ms sliding window FFT, `int8` neural network inference, 0.65 confidence threshold, and 3-window majority vote filter.

## Real-Time Demonstration
* [Watch demonstration video on Google Drive](https://drive.google.com/file/d/1SYe99qVhFx6y457y5Ma8nLkCSc9vrp7f/view)

## Installation & Requirements
Install the required Python dependencies:
```bash
pip install -r requirements.txt
