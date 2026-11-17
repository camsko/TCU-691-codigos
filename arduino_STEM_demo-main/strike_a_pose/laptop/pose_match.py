"""
Convierte los puntos de referencia de pose de MediaPipe en ángulos de articulaciones y los compara
contra una Pose objetivo. Los lados se etiquetan por posición en la IMAGEN (el hombro más a la
izquierda en el cuadro es "L"), igual que en poses.py para la referencia -- así una
imagen de webcam espejada coincide con la figura en pantalla.
"""

from poses import angle_3pt

# Índices de puntos de referencia de MediaPipe Pose.
NOSE = 0
L_SH, R_SH = 11, 12
L_EL, R_EL = 13, 14
L_WR, R_WR = 15, 16
L_HIP, R_HIP = 23, 24
L_KN, R_KN = 25, 26
L_AN, R_AN = 27, 28

# Puntos de referencia que deben ser razonablemente visibles para un intento de coincidencia.
_KEY = [L_SH, R_SH, L_EL, R_EL, L_WR, R_WR, L_HIP, R_HIP]


def _pt(lm, i):
    return (lm[i].x, lm[i].y)


def joint_angles(landmarks, min_visibility):
    """Devuelve un diccionario de ángulos de articulaciones por lado de imagen, o None si los puntos de referencia son demasiado débiles."""
    lm = landmarks
    for i in _KEY:
        if lm[i].visibility < min_visibility:
            return None

    # Agrupar cada lado anatómico, luego reetiquetarlo por posición x en la imagen.
    side_a = dict(sh=L_SH, el=L_EL, wr=L_WR, hip=L_HIP, kn=L_KN, an=L_AN)
    side_b = dict(sh=R_SH, el=R_EL, wr=R_WR, hip=R_HIP, kn=R_KN, an=R_AN)
    if lm[side_a["sh"]].x <= lm[side_b["sh"]].x:
        left, right = side_a, side_b           # side_a está en la izquierda de la imagen
    else:
        left, right = side_b, side_a

    def ang(side, kind):
        if kind == "elbow":
            return angle_3pt(_pt(lm, side["sh"]), _pt(lm, side["el"]), _pt(lm, side["wr"]))
        if kind == "shoulder":
            return angle_3pt(_pt(lm, side["el"]), _pt(lm, side["sh"]), _pt(lm, side["hip"]))
        if kind == "hip":
            return angle_3pt(_pt(lm, side["sh"]), _pt(lm, side["hip"]), _pt(lm, side["kn"]))
        if kind == "knee":
            return angle_3pt(_pt(lm, side["hip"]), _pt(lm, side["kn"]), _pt(lm, side["an"]))

    return {
        "L_elbow": ang(left, "elbow"),   "R_elbow": ang(right, "elbow"),
        "L_shoulder": ang(left, "shoulder"), "R_shoulder": ang(right, "shoulder"),
        "L_hip": ang(left, "hip"),       "R_hip": ang(right, "hip"),
        "L_knee": ang(left, "knee"),     "R_knee": ang(right, "knee"),
    }


def match(pose, live_angles, tolerance_deg):
    """
    Compara los ángulos de articulaciones en vivo con las articulaciones verificadas de una pose.
    Devuelve (matched: bool, score: float 0..1). matched es True solo si cada
    articulación verificada está dentro de la tolerancia. score es una calidad suave 0..1 (1 = perfecto,
    0.5 en el borde de la tolerancia) para la línea de registro de flujo de datos en pantalla.
    """
    if live_angles is None:
        return False, 0.0

    matched = True
    total = 0.0
    n = 0
    for joint in pose.check:
        target = pose.target_for(joint)
        live = live_angles.get(joint)
        if target is None or live is None:
            matched = False
            continue
        diff = abs(live - target)
        if diff > tolerance_deg:
            matched = False
        total += max(0.0, 1.0 - diff / (2.0 * tolerance_deg))
        n += 1

    score = (total / n) if n else 0.0
    return matched, score
