"""
Strike a Pose -- cerebro de la laptop (Windows 11).

La laptop controla la visión, el emparejamiento de poses, toda la lógica del juego,
la puntuación, la pantalla y el audio, y controla las barras LED del temporizador
Arduino por serial. Ver strike_a_pose/readme.md.

Ejecutar:   python strike_a_pose.py
Teclas:  ESPACIO iniciar / siguiente niño   1/2 elegir modo (en espera)   r reiniciar niño
         [ ]  tolerancia de pose -/+   - =  temporizador base -/+ 0.5s    m silenciar
         z x  simular distancia -/+10cm (sin sensor)                      q salir

Todo lo que quieras ajustar en vivo está en el bloque CONFIG más abajo.
"""

import json
import os
import random
import time

import cv2
import mediapipe as mp
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import audio
import pose_match
from poses import POSES, render_reference
from serial_link import SerialLink

# ============================== CONFIG (ajustar en vivo) ==============================
# --- Serial / cámara ---
COM_PORT = "COM11"          # Puerto Arduino (Administrador de Dispositivos). None para omitir serial.
BAUD_RATE = 115200
CAMERA_INDEX = 0           # 0 = interna, generalmente 1 = cámara USB externa
FLIP_CAMERA = True         # espejo de la imagen (vista natural de "instructor de baile")

# --- Sesión ---
ROUNDS_PER_KID = 5

# --- Curva de aceleración del temporizador (la laptop controla todo el tiempo) ---
TIMER_INITIAL_S = 6.0      # duración de llenado para la ronda 1
TIMER_STEP_S = 0.5         # restar esto cada ronda...
TIMER_FLOOR_S = 3.0        # ...hasta este piso
MODE2_EXTRA_S = 3.0        # El Modo 2 es más difícil (pose + estar en zona): agregar este tiempo adicional

# --- Emparejamiento de poses ---
TOLERANCE_DEG = 22.0       # por articulación, +/- grados (readme: 20-25). Más amplio = más fácil.
HOLD_S = 1.0               # coincidencia continua requerida para contar
MIN_VISIBILITY = 0.5       # umbral de confianza de punto de referencia

# --- Zonas de distancia Modo 2 (cm) ---
ZONE_BOUNDS = {1: (100, 200), 2: (200, 300)}
MIN_DISTANCE_CM = 100

# --- Destello de resultado / puntuación ---
RESULT_FLASH_S = 1.4
MAX_POINTS = 100           # otorgados por un acierto instantáneo; escala hacia abajo con el tiempo usado
ZONE_BONUS = 20            # puntos extra por un acierto de zona+pose en Modo 2

# --- Colores (BGR; mantener en sincronía con las constantes del Arduino) ---
COL_TIMER = (0, 200, 255)   # amarillo
COL_HIT = (0, 220, 0)       # verde
COL_MISS = (0, 0, 220)      # rojo
COL_TEXT = (255, 255, 255)
COL_DIM = (160, 160, 160)
COL_ACCENT = (0, 200, 255)

# --- Pantalla ---
FEED_W, FEED_H = 760, 570
PANEL_W = 400
HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscores.json")
MAX_HIGHSCORES = 8         # cuántas puntuaciones guardar en disco
HIGHSCORES_SHOWN = 3       # cuántas mostrar en el panel (separado del bloque de información)
SCOREBOARD_Y = 476         # parte superior fija del marcador, debajo del bloque Jugador/Puntos
# ================================================================================


# ------------------------------- Estados del juego -------------------------------
IDLE = "idle"
PLAYING = "playing"
RESULT = "result"
KID_DONE = "kid_done"

mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils
mp_styles = mp.solutions.drawing_styles


def timer_duration(round_idx, mode):
    """Duración de llenado para la ronda (base 1): empieza alta, baja en pasos hasta un piso.
    El Modo 2 (pose + zona de distancia) es más difícil, por lo que obtiene MODE2_EXTRA_S más de tiempo."""
    base = max(TIMER_FLOOR_S, TIMER_INITIAL_S - TIMER_STEP_S * (round_idx - 1))
    return base + (MODE2_EXTRA_S if mode == 2 else 0.0)


def load_highscores():
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return []


def save_highscores(scores):
    try:
        with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f)
    except Exception:  # noqa: BLE001
        pass


class Game:
    def __init__(self, link):
        self.link = link
        self.state = IDLE
        self.mode = 1                     # 1 = solo pose, 2 = pose + zona de distancia
        self.tolerance = TOLERANCE_DEG

        self.player_no = 0
        self.round_idx = 0
        self.score = 0
        self.highscores = load_highscores()

        self.pose = None
        self.zone = 0                     # zona asignada (modo 2)
        self.round_start = 0.0
        self.duration = TIMER_INITIAL_S
        self.hold_start = None
        self.last_result = None           # "acierto" / "fallo"
        self.last_points = 0
        self.result_start = 0.0
        self._last_timer_pct = -1
        self.log_line = "Presiona ESPACIO para empezar."

    # ---- control de ronda / sesión ----
    def start_kid(self):
        self.player_no += 1
        self.score = 0
        self.round_idx = 0
        audio.play_start()
        self.next_round()

    def next_round(self):
        self.round_idx += 1
        if self.round_idx > ROUNDS_PER_KID:
            self.finish_kid()
            return
        # elegir una pose distinta a la anterior
        choices = [p for p in POSES if p is not self.pose] or POSES
        self.pose = random.choice(choices)
        self.duration = timer_duration(self.round_idx, self.mode)
        self.hold_start = None
        self.round_start = time.time()
        self._last_timer_pct = -1
        audio.play_music("game")
        audio.duck(False)
        audio.play_round()
        if self.mode == 2:
            self.zone = random.choice(list(ZONE_BOUNDS.keys()))
            self.link.set_zone(self.zone)
        else:
            self.zone = 0
            self.link.set_zone(0)
        self.link.set_timer(0)
        self.state = PLAYING

    def finish_kid(self):
        self.state = KID_DONE
        self.link.clear()
        audio.play_music("menu")
        audio.play_finish()
        self.highscores.append({"player": self.player_no, "score": self.score})
        self.highscores.sort(key=lambda s: s["score"], reverse=True)
        self.highscores = self.highscores[:MAX_HIGHSCORES]
        save_highscores(self.highscores)
        self.log_line = f"¡Jugador {self.player_no} terminó con {self.score} puntos!"

    def reset_kid(self):
        self.state = IDLE
        self.link.clear()
        self.pose = None
        audio.play_music("menu")
        self.log_line = "Presiona ESPACIO para empezar."

    # ---- actualización por fotograma ----
    def update(self, live_angles, distance_cm):
        now = time.time()

        if self.state == RESULT:
            if now - self.result_start >= RESULT_FLASH_S:
                self.next_round()
            return

        if self.state != PLAYING:
            return

        elapsed = now - self.round_start
        pct = int(min(100, elapsed / self.duration * 100))
        if pct != self._last_timer_pct:
            self.link.set_timer(pct)
            self._last_timer_pct = pct

        # evaluar coincidencia (+ distancia para modo 2)
        matched, score = pose_match.match(self.pose, live_angles, self.tolerance)
        zone_ok = True
        if self.mode == 2:
            lo, hi = ZONE_BOUNDS[self.zone]
            zone_ok = distance_cm is not None and lo <= distance_cm <= hi
        full = matched and zone_ok

        if full:
            if self.hold_start is None:
                self.hold_start = now
            held = now - self.hold_start
            if held >= HOLD_S:
                self._register_hit(elapsed)
                return
        else:
            self.hold_start = None
            held = 0.0

        # se acabó el tiempo
        if elapsed >= self.duration:
            self._register_miss()
            return

        # línea de registro de flujo de datos en vivo (hace visible el pipeline)
        parts = [f"pose detectada {score:.2f}", f"mantenida {held:.1f}s"]
        if self.mode == 2:
            d = f"{distance_cm}cm" if distance_cm is not None and distance_cm >= 0 else "--"
            mark = "ok" if zone_ok else "x"
            parts.append(f"dist {d}")
            parts.append(f"zona {self.zone} {mark}")
        self.log_line = "  -  ".join(parts)

    def _register_hit(self, elapsed):
        remaining = max(0.0, 1.0 - elapsed / self.duration)
        pts = max(1, int(round(MAX_POINTS * remaining)))
        if self.mode == 2:
            pts += ZONE_BONUS
        self.score += pts
        self.last_result = "hit"
        self.last_points = pts
        self.result_start = time.time()
        self.state = RESULT
        self.link.flash_hit()
        audio.duck(True)
        audio.play_hit()
        self.log_line = f"¡ACIERTO! mantenida {HOLD_S:.0f}s  -  +{pts}"

    def _register_miss(self):
        self.last_result = "miss"
        self.last_points = 0
        self.result_start = time.time()
        self.state = RESULT
        self.link.flash_miss()
        audio.duck(True)
        audio.play_miss()
        self.log_line = "FALLO  -  se acabó el tiempo  -  +0"


# ------------------------------- Pantalla -------------------------------
# El texto se dibuja con una fuente TrueType (vía PIL) para que los acentos y puntuación en español
# (ñ, á, ¡, °) se rendericen correctamente -- la fuente Hershey incorporada de OpenCV no los puede mostrar.
_FONT_CACHE = {}
_FONT_PATHS = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"]


def _font(px):
    f = _FONT_CACHE.get(px)
    if f is None:
        for path in _FONT_PATHS:
            try:
                f = ImageFont.truetype(path, px)
                break
            except OSError:
                continue
        if f is None:
            f = ImageFont.load_default()
        _FONT_CACHE[px] = f
    return f


def put(img, text, org, scale=0.7, color=COL_TEXT, thick=2):
    """Dibuja texto en org (estilo cv2 baseline-left) sobre una imagen BGR, en su lugar."""
    px = max(12, int(round(scale * 30)))
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)
    draw.text((org[0], org[1] - px), text, font=_font(px),
              fill=(color[2], color[1], color[0]))  # BGR -> RGB
    img[:] = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def build_panel(game, distance_cm):
    panel = np.zeros((FEED_H, PANEL_W, 3), dtype=np.uint8)
    panel[:] = (30, 30, 30)

    # figura de pose de referencia
    ref_h = 230
    if game.pose is not None and game.state in (PLAYING, RESULT):
        ref = render_reference(game.pose, (PANEL_W, ref_h))
        panel[0:ref_h, 0:PANEL_W] = ref
        put(panel, game.pose.name, (12, 28), 0.8, COL_ACCENT, 2)
    else:
        put(panel, "STRIKE A POSE", (40, 110), 1.0, COL_ACCENT, 2)

    y = ref_h + 36
    put(panel, f"Modo {game.mode}: " + ("Pose" if game.mode == 1 else "Pose y Distancia"),
        (12, y), 0.7, COL_TEXT, 2); y += 38
    put(panel, f"Jugador {game.player_no}   Ronda {min(game.round_idx, ROUNDS_PER_KID)}/{ROUNDS_PER_KID}",
        (12, y), 0.7, COL_TEXT, 2); y += 44
    put(panel, f"PUNTOS {game.score}", (12, y), 1.1, COL_HIT, 3); y += 46

    if game.mode == 2 and game.state in (PLAYING, RESULT):
        lo, hi = ZONE_BOUNDS[game.zone]
        put(panel, f"Ponte en la ZONA {game.zone}  ({lo//100}-{hi//100} m)",
            (12, y), 0.7, COL_ACCENT, 2); y += 34
        d = f"{distance_cm} cm" if distance_cm is not None and distance_cm >= 0 else "sin eco"
        in_zone = distance_cm is not None and lo <= distance_cm <= hi
        put(panel, f"Distancia: {d}", (12, y), 0.7,
            COL_HIT if in_zone else COL_MISS, 2); y += 38

    # mejores puntuaciones (posición fija debajo del bloque de información, solo los N primeros)
    y = SCOREBOARD_Y
    put(panel, "MEJORES PUNTAJES", (12, y), 0.7, COL_ACCENT, 2); y += 28
    for i, s in enumerate(game.highscores[:HIGHSCORES_SHOWN], 1):
        put(panel, f"{i}. Jugador {s['player']:>2}   {s['score']}", (12, y), 0.6, COL_DIM, 1)
        y += 26
    return panel


def draw_feed_overlays(frame, game):
    h, w = frame.shape[:2]

    # barra de cuenta regresiva / temporizador en la parte superior (tiempo restante, en color del temporizador)
    if game.state == PLAYING:
        remaining = max(0.0, 1.0 - (time.time() - game.round_start) / game.duration)
        bar_w = int(remaining * w)
        cv2.rectangle(frame, (0, 0), (w, 18), (40, 40, 40), -1)
        cv2.rectangle(frame, (0, 0), (bar_w, 18), COL_TIMER, -1)

        # progreso de mantenimiento (barra pequeña abajo-izquierda)
        if game.hold_start is not None:
            held = min(1.0, (time.time() - game.hold_start) / HOLD_S)
            cv2.rectangle(frame, (12, h - 30), (12 + 200, h - 14), (60, 60, 60), -1)
            cv2.rectangle(frame, (12, h - 30), (12 + int(200 * held), h - 14), COL_HIT, -1)
            put(frame, f"mantén {held*HOLD_S:.1f}s", (220, h - 16), 0.6, COL_TEXT, 1)

    # palabra grande de resultado en destello
    if game.state == RESULT:
        word = "¡BIEN!" if game.last_result == "hit" else "FALLO"
        color = COL_HIT if game.last_result == "hit" else COL_MISS
        size = cv2.getTextSize(word, cv2.FONT_HERSHEY_SIMPLEX, 3.0, 6)[0]
        put(frame, word, ((w - size[0]) // 2, h // 2), 3.0, color, 6)

    if game.state == IDLE:
        put(frame, "ESPACIO empezar   1/2 modo", (20, 40), 0.9, COL_TEXT, 2)
    if game.state == KID_DONE:
        put(frame, f"Jugador {game.player_no}: {game.score} pts", (20, 50), 1.0, COL_HIT, 2)
        put(frame, "ESPACIO siguiente jugador", (20, 90), 0.8, COL_TEXT, 2)

    # línea de registro de flujo de datos al fondo -- el elemento pedagógico
    cv2.rectangle(frame, (0, h - 12), (w, h), (20, 20, 20), -1)
    put(frame, game.log_line, (8, h - 38), 0.6, COL_ACCENT, 1)


# ------------------------------- Principal -------------------------------
def main():
    link = SerialLink(COM_PORT, BAUD_RATE) if COM_PORT else SerialLink("", BAUD_RATE)
    if COM_PORT:
        link.open()
    sim_distance = 150          # usado cuando no hay sensor real que reporte

    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        print(f"[camera] could not open index {CAMERA_INDEX}. Try a different CAMERA_INDEX.")
        return

    pose = mp_pose.Pose(model_complexity=1, smooth_landmarks=True,
                        min_detection_confidence=0.5, min_tracking_confidence=0.5)

    audio.init()
    audio.play_music("menu")
    game = Game(link)

    win = "Strike a Pose"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, FEED_W + PANEL_W, FEED_H)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                continue
            if FLIP_CAMERA:
                frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False
            results = pose.process(rgb)

            live_angles = None
            if results.pose_landmarks:
                mp_draw.draw_landmarks(
                    frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_styles.get_default_pose_landmarks_style())
                live_angles = pose_match.joint_angles(
                    results.pose_landmarks.landmark, MIN_VISIBILITY)

            # distancia: sensor real si está conectado, sino simulación por teclado
            distance_cm = link.distance if link.connected else sim_distance

            game.update(live_angles, distance_cm)

            frame = cv2.resize(frame, (FEED_W, FEED_H))
            draw_feed_overlays(frame, game)
            panel = build_panel(game, distance_cm)
            canvas = np.hstack([frame, panel])
            cv2.imshow(win, canvas)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord(" "):
                if game.state in (IDLE, KID_DONE):
                    game.start_kid()
            elif key == ord("r"):
                game.reset_kid()
            elif key == ord("1") and game.state == IDLE:
                game.mode = 1
            elif key == ord("2") and game.state == IDLE:
                game.mode = 2
            elif key == ord("["):
                game.tolerance = max(5.0, game.tolerance - 1.0)
                game.log_line = f"tolerancia = ±{game.tolerance:.0f}°"
            elif key == ord("]"):
                game.tolerance = min(45.0, game.tolerance + 1.0)
                game.log_line = f"tolerancia = ±{game.tolerance:.0f}°"
            elif key == ord("-"):
                globals_step(game, -0.5)
            elif key == ord("="):
                globals_step(game, +0.5)
            elif key == ord("z") and not link.connected:
                sim_distance = max(0, sim_distance - 10)
                link.set_distance_sim(sim_distance)
            elif key == ord("x") and not link.connected:
                sim_distance += 10
                link.set_distance_sim(sim_distance)
            elif key == ord("m"):
                muted = audio.toggle_mute()
                game.log_line = "silencio activado" if muted else "sonido activado"
    finally:
        cap.release()
        cv2.destroyAllWindows()
        pose.close()
        link.close()
        audio.shutdown()


def globals_step(game, delta):
    """Ajusta la duración base del temporizador en vivo y la reporta en la línea de registro."""
    global TIMER_INITIAL_S
    TIMER_INITIAL_S = max(TIMER_FLOOR_S, TIMER_INITIAL_S + delta)
    game.log_line = f"tiempo base = {TIMER_INITIAL_S:.1f}s"


if __name__ == "__main__":
    main()
