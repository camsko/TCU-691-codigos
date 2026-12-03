"""
Generador de música y efectos de sonido de marcador de posición para Strike a Pose.

Solo numpy y el módulo estándar `wave` -- sin dependencias adicionales. Sintetiza pistas
chiptune simples y efectos para que el juego tenga audio desde el primer arranque. Están
diseñados para ser *reemplazados*: coloca tu propio archivo libre de regalías en `sounds/`
con el mismo nombre lógico (cualquiera de .ogg/.wav/.mp3) y prevalece sobre el marcador generado.

Ejecutar de forma independiente para (re)generar todo:   python make_sounds.py

audio.py también llama a `ensure(name, sounds_dir)` para crear perezosamente cualquier archivo
que falte la primera vez que se inicia el juego.
"""

import os
import wave

import numpy as np

SR = 44100  # frecuencia de muestreo

# Frecuencias de notas (Hz)
A3, C4, D4, E4, G4, A4, C5, E5, G5, C6 = (
    220.00, 261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 659.25, 783.99, 1046.50)


# ------------------------------ primitivos de síntesis ------------------------------
def _t(dur):
    return np.arange(int(SR * dur)) / SR


def _sine(freq, dur):
    return np.sin(2 * np.pi * freq * _t(dur))


def _square(freq, dur):
    return np.sign(np.sin(2 * np.pi * freq * _t(dur)))


def _env(n, attack=0.01, release=0.06):
    """Rampa simple de ataque/decaimiento para que las notas empiecen y terminen en cero (sin clics)."""
    e = np.ones(n)
    a = min(int(SR * attack), n // 2)
    r = min(int(SR * release), n // 2)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] = np.linspace(1, 0, r)
    return e


def note(freq, dur, vol=0.5, wave_fn=_sine):
    w = wave_fn(freq, dur)
    return w * _env(len(w)) * vol


def silence(dur):
    return np.zeros(int(SR * dur))


def seq(parts):
    return np.concatenate(parts) if parts else np.zeros(0)


def mix(layers):
    """Suma varias señales de longitud similar, rellenando con ceros hasta la más larga."""
    n = max(len(x) for x in layers)
    out = np.zeros(n)
    for x in layers:
        out[:len(x)] += x
    return out


def _save(path, audio):
    audio = np.asarray(audio, dtype=np.float64)
    peak = np.max(np.abs(audio)) or 1.0
    audio = (audio / peak) * 0.92                      # normalizar, dejar margen
    pcm = (audio * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ------------------------------ pistas (repetibles en bucle) ------------------------------
# Repetir sin interrupciones terminando en silencio: el límite del bucle es silencio-a-silencio,
# y el ataque/decaimiento de cada nota llega a cero, por lo que no hay clics.
def build_music_menu():
    """Arpegio Am tranquilo."""
    pattern = [A3, C4, E4, A4, E4, C4]
    bar = seq([note(f, 0.28, 0.32, _sine) for f in pattern])
    track = seq([bar, bar, bar, bar])
    return seq([track, silence(0.4)])


def build_music_game():
    """Melodía Do mayor animada con bajo simple."""
    lead_notes = [C5, E5, G5, E5, C5, G4, C5, E5,
                  C5, G4, E4, G4, C5, E5, G5, C6]
    lead = seq([note(f, 0.16, 0.30, _square) for f in lead_notes])
    bass_notes = [C4, C4, G4, G4, A4, A4, G4, G4]
    bass = seq([note(f / 2, 0.32, 0.34, _square) for f in bass_notes])
    body = mix([lead, bass])
    return seq([body, body, silence(0.3)])


# ------------------------------ efectos ------------------------------
def build_sfx_start():
    return seq([note(E4, 0.09, 0.6), note(A4, 0.13, 0.6)])


def build_sfx_round():
    return seq([note(A4, 0.07, 0.45), note(C5, 0.09, 0.45)])


def build_sfx_hit():
    return seq([note(G4, 0.08, 0.6), note(C5, 0.08, 0.6), note(E5, 0.16, 0.7)])


def build_sfx_miss():
    return seq([note(311.13, 0.18, 0.55, _square), note(233.08, 0.26, 0.55, _square)])


def build_sfx_finish():
    return seq([note(C5, 0.12, 0.6), note(E5, 0.12, 0.6),
                note(G5, 0.12, 0.6), note(C6, 0.30, 0.75)])


BUILDERS = {
    "music_menu": build_music_menu,
    "music_game": build_music_game,
    "sfx_start": build_sfx_start,
    "sfx_round": build_sfx_round,
    "sfx_hit": build_sfx_hit,
    "sfx_miss": build_sfx_miss,
    "sfx_finish": build_sfx_finish,
}


def ensure(name, sounds_dir):
    """Crear sounds/<name>.wav si aún no existe ningún marcador de posición. Devuelve la ruta o None."""
    if name not in BUILDERS:
        return None
    os.makedirs(sounds_dir, exist_ok=True)
    path = os.path.join(sounds_dir, name + ".wav")
    if not os.path.exists(path):
        _save(path, BUILDERS[name]())
    return path


def generate_all(sounds_dir):
    os.makedirs(sounds_dir, exist_ok=True)
    for name, builder in BUILDERS.items():
        path = os.path.join(sounds_dir, name + ".wav")
        _save(path, builder())
        print(f"  wrote {path}")


if __name__ == "__main__":
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
    print(f"Generating placeholder sounds into {here} ...")
    generate_all(here)
    print("Done. Replace any file with your own .ogg/.wav/.mp3 (same name) to override.")
