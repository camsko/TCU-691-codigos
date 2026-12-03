"""
Motor de audio para Strike a Pose.

Usa pygame.mixer para poder repetir música de fondo en bucle Y superponer efectos de sonido
cortos (winsound solo puede reproducir un pitido a la vez). La música alterna entre un bucle
de menú y uno de juego, y baja el volumen durante el destello de resultado.

Los archivos viven en ./sounds/. Cada sonido lógico se resuelve buscando
<nombre>.ogg / .wav / .mp3 -- así colocar tu propio archivo (cualquiera de esas extensiones)
anula el marcador generado sin cambiar código. Los marcadores faltantes se sintetizan
bajo demanda por make_sounds.py.

Degradación gracioso: si pygame no está disponible o no hay dispositivo de audio, la música
queda en silencio y los efectos caen en pitidos de winsound, para que el juego nunca se detenga.
"""

import os
import threading

import make_sounds

# ----- Ajustables -----
MUSIC_VOLUME = 0.5     # nivel normal de música de fondo (0..1)
DUCK_VOLUME = 0.18     # nivel de música durante el destello de acierto/fallo
SFX_VOLUME = 0.85      # nivel de efectos de sonido

SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
_EXTS = (".ogg", ".wav", ".mp3")
_MUSIC = {"menu": "music_menu", "game": "music_game"}
_SFX_NAMES = ["sfx_start", "sfx_round", "sfx_hit", "sfx_miss", "sfx_finish"]

# motivos de pitido de winsound, usados solo si pygame no está disponible
_FALLBACK = {
    "sfx_start":  [(660, 90), (880, 120)],
    "sfx_round":  [(880, 70)],
    "sfx_hit":    [(784, 80), (988, 80), (1319, 140)],
    "sfx_miss":   [(311, 200), (233, 260)],
    "sfx_finish": [(523, 120), (659, 120), (784, 120), (1047, 260)],
}

# ----- Estado -----
_pygame = None
_ok = False               # mixer de pygame listo
_muted = False
_ducked = False
_current_track = None
_sfx = {}                 # nombre -> pygame Sound
_music_paths = {}         # pista lógica -> ruta de archivo

try:
    import winsound       # solo como respaldo
except ImportError:
    winsound = None


def _resolve(name):
    """Buscar sounds/<name>.{ogg,wav,mp3}; generar un marcador .wav si no existe ninguno."""
    for ext in _EXTS:
        path = os.path.join(SOUNDS_DIR, name + ext)
        if os.path.exists(path):
            return path
    return make_sounds.ensure(name, SOUNDS_DIR)


def init():
    """Inicializar el mixer y cargar todos los archivos. Seguro de llamar una vez al inicio."""
    global _pygame, _ok
    try:
        import pygame
        pygame.mixer.init()
        _pygame = pygame
        _ok = True
    except Exception as e:  # noqa: BLE001 - mantener el juego en marcha sin audio
        print(f"[audio] pygame mixer unavailable ({e}); using beep fallback, no music.")
        _ok = False
        return

    for name in _SFX_NAMES:
        path = _resolve(name)
        try:
            snd = _pygame.mixer.Sound(path)
            snd.set_volume(SFX_VOLUME)
            _sfx[name] = snd
        except Exception as e:  # noqa: BLE001
            print(f"[audio] could not load {path}: {e}")
    for track, name in _MUSIC.items():
        _music_paths[track] = _resolve(name)


def _apply_music_volume():
    if not _ok:
        return
    vol = 0.0 if _muted else (DUCK_VOLUME if _ducked else MUSIC_VOLUME)
    _pygame.mixer.music.set_volume(vol)


def play_music(track):
    """Repetir una pista de fondo en bucle ('menu' o 'game'). No hace nada si ya está sonando."""
    global _current_track, _ducked
    if not _ok:
        return
    _ducked = False
    if track == _current_track and _pygame.mixer.music.get_busy():
        _apply_music_volume()
        return
    path = _music_paths.get(track)
    if not path:
        return
    try:
        _pygame.mixer.music.load(path)
        _pygame.mixer.music.play(-1)
        _current_track = track
        _apply_music_volume()
    except Exception as e:  # noqa: BLE001
        print(f"[audio] music '{track}' failed: {e}")


def duck(on):
    """Bajar brevemente la música (ej. durante el destello de resultado)."""
    global _ducked
    _ducked = bool(on)
    _apply_music_volume()


def _play_sfx(name):
    if _muted:
        return
    if _ok and name in _sfx:
        _sfx[name].play()
        return
    # respaldo: secuencia de pitidos winsound en un hilo de fondo
    if winsound is None:
        return
    notes = _FALLBACK.get(name, [])

    def run():
        for freq, ms in notes:
            try:
                winsound.Beep(int(freq), int(ms))
            except Exception:  # noqa: BLE001
                break

    threading.Thread(target=run, daemon=True).start()


def play_start():
    _play_sfx("sfx_start")


def play_round():
    _play_sfx("sfx_round")


def play_hit():
    _play_sfx("sfx_hit")


def play_miss():
    _play_sfx("sfx_miss")


def play_finish():
    _play_sfx("sfx_finish")


def set_muted(value):
    global _muted
    _muted = bool(value)
    _apply_music_volume()
    return _muted


def toggle_mute():
    return set_muted(not _muted)


def is_muted():
    return _muted


def shutdown():
    if _ok and _pygame is not None:
        try:
            _pygame.mixer.music.stop()
            _pygame.mixer.quit()
        except Exception:  # noqa: BLE001
            pass
