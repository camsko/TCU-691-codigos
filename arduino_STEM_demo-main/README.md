# Arduino STEM Demo

Demostraciones interactivas creadas para una feria vocacional STEM (Turrialba, Costa Rica, 2026). Cada subproyecto es independiente y puede ejecutarse por separado.

---

## Subproyectos

### [strike\_a\_pose/](strike_a_pose/)

Juego de "imita la pose": la cámara de la laptop detecta los movimientos del jugador con inteligencia artificial y las tiras LED del Arduino sirven como temporizador visual. Requiere Python, Arduino y una webcam.

**→ [Instrucciones de instalación y uso](strike_a_pose/readme.md)**

---

### [gui\_demo/](gui_demo/)

Panel de sensores en tiempo real. El Arduino lee cuatro sensores (distancia ultrasónica, temperatura, humedad, sonido, potenciómetro) y los envía a la laptop, donde se despliegan en pantalla completa.

**Archivos:**

- `gui_demo/arduino_STEM_demo.ino` — cargar al Arduino
- `gui_demo/gui_demo.py` — ejecutar en la laptop (`pip install pyserial` → `python gui_demo.py`)

---

### [simple/](simple/)

Demo mínima: un sensor de distancia HC-SR04 controla un buzzer (pitidos más rápidos cuanto más cerca), dos LEDs indicadores y un servo que oscila de ida y vuelta. Solo Arduino, sin laptop.

**Archivo:** `simple/simple.ino` — cargar al Arduino.
