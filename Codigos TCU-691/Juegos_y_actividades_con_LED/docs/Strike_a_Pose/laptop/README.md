# Strike a Pose — aplicación laptop

El cerebro del juego: webcam → MediaPipe Pose → emparejamiento de ángulos de articulaciones → puntuación,
pantalla en vivo, audio y comandos serial a las barras LED del temporizador Arduino.
Ver [readme.md](../readme.md) para la especificación de diseño completa.

## Configuración (Windows 11, nativo — no WSL)

Usar Python **3.11 o 3.12** (MediaPipe tarda en soportar versiones nuevas).

Desde la carpeta Juegos_y_actividades_con_LED:

```powershell
cd codigo/Strike_a_Pose/laptop
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Conectar el hardware

1. Flashear `codigo/Strike_a_Pose/strike_a_pose_arduino/strike_a_pose_arduino.ino` (ruta desde Juegos_y_actividades_con_LED) al Arduino
   (requiere la librería **Adafruit NeoPixel**).
2. Encontrar el puerto COM del Arduino en el Administrador de Dispositivos.
3. Editar el bloque **CONFIG** al inicio de `strike_a_pose.py`:
   - `COM_PORT` — ej. `"COM3"`. Fijar a `None` para ejecutar sin Arduino.
   - `CAMERA_INDEX` — `0` (interna) o `1` (cámara USB externa).

## Ejecutar

```powershell
python strike_a_pose.py
```

### Teclas

| Tecla | Acción |
|-----|--------|
| `SPACE` | iniciar un niño / avanzar al siguiente niño |
| `1` / `2` | elegir Modo 1 (pose) o Modo 2 (pose + distancia) — cuando está en espera |
| `r` | reiniciar al niño actual al estado de espera |
| `[` / `]` | tolerancia de pose −/+ 1° (más amplio = más fácil) |
| `-` / `=` | duración base del temporizador −/+ 0.5 s |
| `z` / `x` | simular distancia −/+10 cm (solo cuando no hay Arduino conectado) |
| `m` | silenciar / activar sonido |
| `q` | salir |

## Desarrollar sin hardware

- **Sin Arduino:** fijar `COM_PORT = None` (o simplemente dejarlo; un puerto no disponible se
  maneja sin errores). Los comandos LED se convierten en no-ops; usar `z`/`x` para simular la distancia del Modo 2.
- **Sin webcam:** se necesita una para el emparejamiento de poses — no hay sustituto de visión.

## Ajuste en el evento

Todo lo ajustable está en el bloque `CONFIG`: rondas por niño, curva del temporizador, tolerancia de pose,
tiempo de espera, límites de zona, colores. Las poses en sí viven en `poses.py` — cada una se define mediante ángulos de extremidades, por lo que se pueden agregar o modificar poses allí y tanto el emparejador como la figura de referencia en pantalla se actualizan juntos.

## Audio (música + efectos de sonido)

El audio usa `pygame.mixer` (música de fondo en bucle + efectos superpuestos). Los archivos
viven en `codigo/Strike_a_Pose/laptop/sounds/` (desde Juegos_y_actividades_con_LED; se crea al generar los audios) y se resuelven por nombre (`music_menu`, `music_game`,
`sfx_start`, `sfx_round`, `sfx_hit`, `sfx_miss`, `sfx_finish`) probando `.ogg`, luego
`.wav`, luego `.mp3`.

- **Por defecto:** los archivos faltantes se sintetizan como `.wav` chiptune simples al primer arranque. Regenerar en cualquier momento con `python make_sounds.py`.
- **Usar los propios:** colocar un archivo en `sounds/` con el nombre correspondiente — anula el marcador de posición, sin cambios de código. Ver [`sounds/README.txt`](sounds/README.txt).
- La música del menú se repite mientras está en espera, cambia a un bucle de juego durante la partida y baja el volumen durante el destello de resultado. Ajustar `MUSIC_VOLUME` / `SFX_VOLUME` / `DUCK_VOLUME` al inicio de `audio.py`. Presionar `m` para silenciar.
- Si `pygame` no está instalado, el juego igual funciona: los efectos caen en beeps simples y no hay música.

## Protocolo serial (debe coincidir con el Arduino)

Laptop → Arduino: `T<porcentaje>`, `H`, `M`, `Z<n>` (`Z0` borra), `C`.
Arduino → Laptop: `D<cm>` (`D-1` = sin eco). 115200 baudios, terminado en `\n`.
