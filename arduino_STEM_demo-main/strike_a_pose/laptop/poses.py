"""
Biblioteca de poses para Strike a Pose.

Cada pose se define como una figura de palitos usando *ángulos absolutos de segmentos de extremidades*
(intuitivo: 0 grados = apuntando a la derecha, 90 = arriba, 180 = izquierda, 270 = abajo). A partir de
esa única descripción se derivan dos cosas, para que nunca puedan desincronizarse:

  1. El conjunto de *ángulos de articulaciones* objetivo usados para el emparejamiento (codo/hombro/cadera/rodilla).
     Los ángulos de articulaciones son invariantes a la altura y distancia del jugador -- un niño bajo
     y uno alto haciendo la misma figura ambos pasan (sección 2 del readme).
  2. La silueta de referencia en pantalla, renderizada por la misma cinemática directa.

Los lados se etiquetan por posición en la IMAGEN (L = izquierda de la figura dibujada, R = derecha),
NO por anatomía. El emparejador en vivo etiqueta al jugador de la misma manera (por posición x), por lo que
una imagen de webcam espejada coincide con la referencia como un instructor de baile.

Para crear o ajustar una pose, editar los ángulos ARMS/LEGS a continuación -- no se necesita
cambiar nada más. Una TOLERANCE más amplia (en config) las hace más fáciles.
"""

import math
import cv2
import numpy as np

# Articulaciones que podemos verificar. Una pose solo lista las que definen su forma.
JOINTS = ["L_elbow", "R_elbow", "L_shoulder", "R_shoulder",
          "L_hip", "R_hip", "L_knee", "R_knee"]

# ----- Proporciones del esqueleto (lienzo normalizado 0..1; x hacia la derecha, y hacia abajo) -----
_CX = 0.50
_SHOULDER_Y = 0.32
_HIP_Y = 0.56
_SHOULDER_HALF = 0.13
_HIP_HALF = 0.09
_UPPER_ARM = 0.14
_FOREARM = 0.13
_THIGH = 0.17
_SHIN = 0.16
_HEAD_OFFSET = 0.12

# Posición de pie predeterminada para extremidades que una pose no menciona (rectas hacia abajo).
_STAND_LEG = dict(thighL=270, shinL=270, thighR=270, shinR=270)


def _dir(angle_deg):
    """Vector unitario para un ángulo absoluto (0=derecha, 90=arriba), en coordenadas de pantalla (y hacia abajo)."""
    r = math.radians(angle_deg)
    return (math.cos(r), -math.sin(r))


def _add(p, v, length):
    return (p[0] + v[0] * length, p[1] + v[1] * length)


def angle_3pt(a, b, c):
    """Ángulo interior en el vértice b, entre b->a y b->c, en grados (0..180)."""
    bax, bay = a[0] - b[0], a[1] - b[1]
    bcx, bcy = c[0] - b[0], c[1] - b[1]
    na = math.hypot(bax, bay)
    nc = math.hypot(bcx, bcy)
    if na < 1e-9 or nc < 1e-9:
        return None
    cosang = (bax * bcx + bay * bcy) / (na * nc)
    cosang = max(-1.0, min(1.0, cosang))
    return math.degrees(math.acos(cosang))


def _skeleton_points(seg):
    """Cinemática directa: ángulos absolutos de segmentos -> diccionario de puntos 2D de articulaciones."""
    sC = (_CX, _SHOULDER_Y)
    hC = (_CX, _HIP_Y)
    sL = (_CX - _SHOULDER_HALF, _SHOULDER_Y)
    sR = (_CX + _SHOULDER_HALF, _SHOULDER_Y)
    hL = (_CX - _HIP_HALF, _HIP_Y)
    hR = (_CX + _HIP_HALF, _HIP_Y)
    head = (_CX, _SHOULDER_Y - _HEAD_OFFSET)

    eL = _add(sL, _dir(seg["upperL"]), _UPPER_ARM)
    wL = _add(eL, _dir(seg["foreL"]), _FOREARM)
    eR = _add(sR, _dir(seg["upperR"]), _UPPER_ARM)
    wR = _add(eR, _dir(seg["foreR"]), _FOREARM)

    kL = _add(hL, _dir(seg["thighL"]), _THIGH)
    aL = _add(kL, _dir(seg["shinL"]), _SHIN)
    kR = _add(hR, _dir(seg["thighR"]), _THIGH)
    aR = _add(kR, _dir(seg["shinR"]), _SHIN)

    return dict(head=head, sC=sC, hC=hC, sL=sL, sR=sR, hL=hL, hR=hR,
                eL=eL, eR=eR, wL=wL, wR=wR, kL=kL, kR=kR, aL=aL, aR=aR)


def _joint_angles_from_points(p):
    """Calcula todos los ángulos de articulaciones desde un diccionario de puntos del esqueleto (misma definición que el emparejador en vivo)."""
    return {
        "L_elbow": angle_3pt(p["sL"], p["eL"], p["wL"]),
        "R_elbow": angle_3pt(p["sR"], p["eR"], p["wR"]),
        "L_shoulder": angle_3pt(p["eL"], p["sL"], p["hL"]),
        "R_shoulder": angle_3pt(p["eR"], p["sR"], p["hR"]),
        "L_hip": angle_3pt(p["sL"], p["hL"], p["kL"]),
        "R_hip": angle_3pt(p["sR"], p["hR"], p["kR"]),
        "L_knee": angle_3pt(p["hL"], p["kL"], p["aL"]),
        "R_knee": angle_3pt(p["hR"], p["kR"], p["aR"]),
    }


class Pose:
    def __init__(self, name, arms, check, legs=None):
        seg = dict(arms)
        seg.update(_STAND_LEG)
        if legs:
            seg.update(legs)
        self.name = name
        self.seg = seg
        self.check = check                       # articulaciones que definen esta pose
        self.points = _skeleton_points(seg)
        self.targets = _joint_angles_from_points(self.points)

    def target_for(self, joint):
        return self.targets[joint]


# ----- Las ~10 poses distintas en rotación (sección 2 del readme) -----
# Definidas solo por ángulos de extremidades; claramente distintas para que el ajuste de tolerancia sea permisivo.
POSES = [
    Pose("Pose en T",
         dict(upperL=180, foreL=180, upperR=0, foreR=0),
         check=["L_elbow", "R_elbow", "L_shoulder", "R_shoulder"]),

    Pose("Pose en Y (brazos en V)",
         dict(upperL=130, foreL=130, upperR=50, foreR=50),
         check=["L_elbow", "R_elbow", "L_shoulder", "R_shoulder"]),

    Pose("Portería",
         dict(upperL=180, foreL=90, upperR=0, foreR=90),
         check=["L_elbow", "R_elbow", "L_shoulder", "R_shoulder"]),

    Pose("Brazos Arriba",
         dict(upperL=95, foreL=95, upperR=85, foreR=85),
         check=["L_elbow", "R_elbow", "L_shoulder", "R_shoulder"]),

    Pose("Manos en la Cintura",
         dict(upperL=250, foreL=315, upperR=290, foreR=225),
         check=["L_elbow", "R_elbow"]),

    Pose("Brazo Derecho Arriba",
         dict(upperL=270, foreL=270, upperR=85, foreR=85),
         check=["L_shoulder", "R_shoulder", "L_elbow", "R_elbow"]),

    Pose("Brazo Izquierdo Arriba",
         dict(upperL=95, foreL=95, upperR=270, foreR=270),
         check=["L_shoulder", "R_shoulder", "L_elbow", "R_elbow"]),

    Pose("Estrella",
         dict(upperL=135, foreL=135, upperR=45, foreR=45),
         legs=dict(thighL=235, shinL=235, thighR=305, shinR=305),
         check=["L_elbow", "R_elbow", "L_shoulder", "R_shoulder", "L_hip", "R_hip"]),

    Pose("Diagonal",
         dict(upperL=150, foreL=150, upperR=330, foreR=330),
         check=["L_shoulder", "R_shoulder", "L_elbow", "R_elbow"]),

    Pose("Arriba y al Lado",
         dict(upperL=95, foreL=95, upperR=0, foreR=0),
         check=["L_shoulder", "R_shoulder", "L_elbow", "R_elbow"]),
]


def render_reference(pose, size, fg=(255, 255, 255), accent=(0, 200, 255)):
    """Dibuja la figura de palitos de referencia de una pose sobre un lienzo BGR nuevo."""
    w, h = size
    img = np.zeros((h, w, 3), dtype=np.uint8)
    p = pose.points

    def px(name):
        return (int(p[name][0] * w), int(p[name][1] * h))

    bones = [
        ("sC", "hC"),                       # columna
        ("sL", "sR"), ("hL", "hR"),         # hombros / caderas
        ("sL", "eL"), ("eL", "wL"),         # brazo izquierdo
        ("sR", "eR"), ("eR", "wR"),         # brazo derecho
        ("hL", "kL"), ("kL", "aL"),         # pierna izquierda
        ("hR", "kR"), ("kR", "aR"),         # pierna derecha
    ]
    for a, b in bones:
        cv2.line(img, px(a), px(b), fg, 6, cv2.LINE_AA)

    # articulaciones
    for name in ("sL", "sR", "eL", "eR", "wL", "wR", "hL", "hR", "kL", "kR", "aL", "aR"):
        cv2.circle(img, px(name), 7, accent, -1, cv2.LINE_AA)

    # cabeza
    hc = px("head")
    cv2.circle(img, hc, int(0.06 * h), fg, 6, cv2.LINE_AA)
    return img
