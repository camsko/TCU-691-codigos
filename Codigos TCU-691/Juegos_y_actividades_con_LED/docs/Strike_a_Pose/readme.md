# Strike a Pose

Juego interactivo para eventos STEM: el jugador debe imitar una pose que aparece en pantalla antes de que el temporizador (las tiras de LEDs) se agote. La cámara de la laptop usa inteligencia artificial para detectar si la pose es correcta. El Arduino controla las luces y mide la distancia.

---

## ¿Qué necesitas?

### Hardware

- Una laptop con Windows 11 y una webcam (puede ser la cámara integrada)
- Un Arduino (Uno o compatible)
- 2 tiras LED WS2812B de 175 píxeles cada una, conectadas a los pines 6 y 7
- Un sensor de distancia HC-SR04, conectado a los pines 8 (trigger) y 9 (echo)
- Cable USB para conectar el Arduino a la laptop

### Software

- Python 3.11 o 3.12 — **no usar versiones más nuevas** (pueden ser incompatibles con las librerías)
  - Descarga: <https://www.python.org/downloads/>
- Arduino IDE — para cargar el programa al Arduino
  - Descarga: <https://www.arduino.cc/en/software>

---

## Instalación paso a paso

### 1. Cargar el programa al Arduino

1. Abrir Arduino IDE.
2. Instalar la librería **Adafruit NeoPixel**:
   - Menú `Herramientas → Administrar librerías...`
   - Buscar `Adafruit NeoPixel` → instalar.
3. Abrir el archivo `codigo/Strike_a_Pose/strike_a_pose_arduino/strike_a_pose_arduino.ino`.
4. Conectar el Arduino por USB y seleccionar el puerto en `Herramientas → Puerto`.
5. Cargar el sketch con el botón de flecha (→).

### 2. Instalar las dependencias de Python

Abrir PowerShell en la carpeta Juegos_y_actividades_con_LED y ejecutar estos comandos **uno por uno**:

```powershell
cd codigo/Strike_a_Pose/laptop
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> Si el primer comando dice `py no se reconoce`, usar `python` en su lugar:
>
> ```powershell
> python -m venv .venv
> ```

### 3. Configurar el puerto COM

1. Con el Arduino conectado, abrir el **Administrador de Dispositivos** de Windows.
2. Buscar en `Puertos (COM y LPT)` el nombre del Arduino (ejemplo: `COM3`).
3. Abrir el archivo `codigo/Strike_a_Pose/laptop/strike_a_pose.py` con cualquier editor de texto.
4. Al inicio del archivo, en el bloque `CONFIG`, cambiar la línea:
   ```python
   COM_PORT = "COM3"   # <-- poner aquí el número que encontraste
   ```
5. Si la webcam no es la cámara integrada (índice 0), cambiar también:
   ```python
   CAMERA_INDEX = 1    # 0 = cámara integrada, 1 = cámara USB externa
   ```

---

## Ejecutar el juego

Con el entorno activado (paso 2), ejecutar:

```powershell
python strike_a_pose.py
```

### Teclas durante el juego

| Tecla | Acción |
| ----- | ------ |
| `SPACE` | Iniciar / pasar al siguiente jugador |
| `1` / `2` | Cambiar modo (1 = solo pose, 2 = pose + distancia) |
| `r` | Reiniciar al jugador actual |
| `[` / `]` | Ajustar dificultad de pose (más fácil / más difícil) |
| `-` / `=` | Ajustar tiempo del temporizador |
| `m` | Silenciar / activar sonido |
| `q` | Salir |

---

## Sin Arduino (modo prueba)

Se puede ejecutar el juego sin Arduino conectado:

- Cambiar `COM_PORT = None` en el bloque CONFIG de `strike_a_pose.py`.
- Usar las teclas `z` y `x` para simular la distancia (solo necesario en Modo 2).

---

## Modos de juego

- **Modo 1 — Solo pose:** imitar la figura que aparece en pantalla antes de que se llenen las tiras LED.
- **Modo 2 — Pose + distancia:** además de la pose, el jugador debe estar en la zona de distancia indicada (1–2 m o 2–3 m del sensor).

---

## Ajustar el juego en el evento

Todos los valores ajustables están al inicio de `codigo/Strike_a_Pose/laptop/strike_a_pose.py`, en el bloque `CONFIG`:

| Parámetro | Qué controla |
| --------- | ------------ |
| `ROUNDS_PER_KID` | Cuántas rondas por jugador (predeterminado: 5) |
| `TIMER_START_S` | Segundos iniciales del temporizador (predeterminado: 6.0) |
| `TIMER_FLOOR_S` | Tiempo mínimo por ronda (predeterminado: 3.0) |
| `MATCH_TOLERANCE_DEG` | Qué tan exacta debe ser la pose en grados (predeterminado: 22) |
| `HOLD_S` | Cuánto tiempo mantener la pose para que cuente (predeterminado: 1.0) |
