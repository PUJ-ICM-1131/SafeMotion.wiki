"""Genera el diagrama de casos de uso de la Entrega 3 como SVG con posiciones fijas."""
import math
import sys

W, H = 1560, 1530
FONT = "Arial, Helvetica, sans-serif"
FILL, STROKE, LINE = "#F1F1F1", "#555555", "#333333"

RECT = (300, 110, 1230, 1360)  # x1, y1, x2, y2
AX, BX, CX, EXT_X = 500, 800, 1075, 1420
RX, RY = 128, 30

# id: (texto, x, y, simulado)
cases = {
    "cu16": ("CU-16 Consultar historial|de recorridos", AX, 180, False),
    "cu05": ("CU-05 Invitar guardianes", AX, 260, False),
    "cu07": ("CU-07 Iniciar recorrido", AX, 450, False),
    "cu10": ("CU-10 Cancelar alerta|en 30 segundos", AX, 360, False),
    "cu13": ("CU-13 Reportar zona|de riesgo", AX, 560, False),
    "cu08": ("CU-08 Planear ruta|entre dos puntos", AX, 670, False),
    "cu12": ("CU-12 Consultar mapa|de riesgo", AX, 760, False),
    "cu01": ("CU-01 Registrarse", AX, 850, False),
    "cu02": ("CU-02 Iniciar sesión", AX, 920, False),
    "cu03": ("CU-03 Recuperar contraseña", AX, 990, False),
    "cu04": ("CU-04 Cerrar sesión", AX, 1060, False),
    "cu06": ("CU-06 Aceptar invitación|de guardián", AX, 1150, False),
    "cu17": ("CU-17 Ver ubicación|en tiempo real", AX, 1225, False),
    "cu18": ("CU-18 Recibir alerta", AX, 1300, False),
    "cu09": ("CU-09 Detectar caída/|inactividad", BX, 360, False),
    "cu15": ("CU-15 Adjuntar evidencia|(cámara o galería)", BX, 530, False),
    "cu14": ("CU-14 Obtener ubicación|actual (GPS)", BX, 620, False),
    "cu11": ("CU-11 Enviar alerta|a guardianes", CX, 415, False),
    "cu19": ("CU-19 Publicar ubicación|en tiempo real", BX, 450, False),
}

# id: (texto, x, y, punteado, estereotipo)
actors = {
    "corredor": ("Corredor /|Ciclista", 70, 620, False, None),
    "guardian": ("Guardián", 70, 1225, False, None),
    "sistema": ("Sistema", 1000, 30, True, None),
    "contactos": ("Contactos|del teléfono", EXT_X, 150, False, "«sistema externo»"),
    "sensores": ("Acelerómetro|y giroscopio", EXT_X, 300, False, "«sistema externo»"),
    "camara": ("Cámara y galería", EXT_X, 480, False, "«sistema externo»"),
    "gps": ("GPS y Geocoder", EXT_X, 650, False, "«sistema externo»"),
    "osm": ("OpenStreetMap|y OSRM", EXT_X, 820, False, "«sistema externo»"),
    "firebase": ("Firebase|Authentication", EXT_X, 1010, False, "«sistema externo»"),
    "firestore": ("Cloud|Firestore", EXT_X, 1230, False, "«sistema externo»"),
}

associations = [
    ("corredor", c) for c in
    ["cu16", "cu05", "cu07", "cu10", "cu13", "cu08", "cu12", "cu01", "cu02", "cu03", "cu04"]
] + [("guardian", c) for c in ["cu06", "cu17", "cu18"]] + [
    ("sistema", "cu09"),
    ("cu09", "sensores"), ("cu15", "camara"), ("cu14", "gps"),
    ("cu08", "osm"), ("cu12", "osm"),
    ("cu01", "firebase"), ("cu02", "firebase"), ("cu03", "firebase"), ("cu04", "firebase"),
    ("cu05", "contactos"),
    ("cu06", "firestore"), ("cu17", "firestore"), ("cu18", "firestore"), ("cu19", "firestore"), ("cu19", "gps"), ("cu11", "firestore"),
]

dependencies = [
    ("cu07", "cu09", "«include»"),
    ("cu10", "cu09", "«extend»"),
    ("cu09", "cu11", "«include»"),
    ("cu13", "cu15", "«include»"),
    ("cu13", "cu14", "«include»"),
    ("cu08", "cu14", "«include»"),
    ("cu07", "cu19", "«include»"),
]

ACTOR_HALF_W, ACTOR_HALF_H = 22, 26


def center(node):
    if node in cases:
        return cases[node][1], cases[node][2]
    return actors[node][1], actors[node][2]


def border(node, toward):
    """Punto del borde de un nodo en dirección a otro punto."""
    x, y = center(node)
    dx, dy = toward[0] - x, toward[1] - y
    if node in cases:
        t = 1 / math.sqrt((dx / RX) ** 2 + (dy / RY) ** 2)
    else:
        t = min(ACTOR_HALF_W / abs(dx) if dx else 1e9, ACTOR_HALF_H / abs(dy) if dy else 1e9)
    return x + dx * t, y + dy * t


def text_lines(label, x, y, size=14, weight="normal", style="normal", gap=17):
    parts = label.split("|")
    top = y - (len(parts) - 1) * gap / 2 + size * 0.35
    return "".join(
        f'<text x="{x:.1f}" y="{top + i * gap:.1f}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" font-style="{style}" text-anchor="middle" fill="#000">{p}</text>'
        for i, p in enumerate(parts)
    )


def arrow_head(x1, y1, x2, y2, size=11):
    ang = math.atan2(y2 - y1, x2 - x1)
    pts = []
    for s in (-1, 1):
        a = ang + math.pi - s * math.radians(25)
        pts.append((x2 + size * math.cos(a), y2 + size * math.sin(a)))
    return (f'<polyline points="{pts[0][0]:.1f},{pts[0][1]:.1f} {x2:.1f},{y2:.1f} '
            f'{pts[1][0]:.1f},{pts[1][1]:.1f}" fill="none" stroke="{LINE}" stroke-width="1.3"/>')


def actor_svg(label, x, y, dashed, stereotype):
    dash = ' stroke-dasharray="5,4"' if dashed else ""
    out = (f'<circle cx="{x}" cy="{y - 14}" r="12" fill="{FILL}" stroke="{STROKE}"{dash}/>'
           f'<path d="M {x - 22} {y + 26} L {x - 22} {y + 10} Q {x - 22} {y} {x - 12} {y} '
           f'L {x + 12} {y} Q {x + 22} {y} {x + 22} {y + 10} L {x + 22} {y + 26} Z" '
           f'fill="{FILL}" stroke="{STROKE}"{dash}/>')
    out += text_lines(label, x, y + 44 + (label.count("|") * 8), size=14)
    if stereotype:
        out += text_lines(stereotype, x, y - 40, size=13, style="italic")
    return out


svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       f'<rect width="{W}" height="{H}" fill="white"/>']
x1, y1, x2, y2 = RECT
svg.append(f'<rect x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}" rx="3" fill="white" stroke="#333" stroke-width="1.2"/>')
svg.append(text_lines("SafeMotion - Entrega 3 (multiusuario)", x1 + 230, y1 + 24, size=15, weight="bold"))

def side(node, right):
    x, y = center(node)
    if node in cases:
        return (x + RX if right else x - RX), y
    return (x + ACTOR_HALF_W + 4 if right else x - ACTOR_HALF_W - 4), y


for a, b in associations:
    # Los actores llegan al extremo izquierdo de cada caso y los casos salen por su extremo derecho,
    # así ninguna línea pasa por encima de otro óvalo.
    if a == "sistema":
        sx, sy = center(a)
        p1 = (sx - ACTOR_HALF_W - 2, sy + 18)
        p2 = border(b, p1)
    else:
        p1 = side(a, True)
        p2 = side(b, False)
    svg.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{LINE}" stroke-width="1.3"/>')
    svg.append(arrow_head(*p1, *p2))

for dep in dependencies:
    a, b, label = dep[:3]
    # Posición de la etiqueta a lo largo de la línea (0.5 = mitad); se mueve si choca con otra.
    t = dep[3] if len(dep) > 3 else 0.5
    p1 = border(a, center(b))
    p2 = border(b, center(a))
    svg.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="7,5"/>')
    svg.append(arrow_head(*p1, *p2))
    mx, my = p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t
    svg.append(text_lines(label, mx, my - 9, size=13))

for label, x, y, dashed in cases.values():
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    svg.append(f'<ellipse cx="{x}" cy="{y}" rx="{RX}" ry="{RY}" fill="{FILL}" stroke="{STROKE}" stroke-width="1.2"{dash}/>')
    svg.append(text_lines(label, x, y))

for label, x, y, dashed, stereo in actors.values():
    svg.append(actor_svg(label, x, y, dashed, stereo))

legend = ["Borde continuo: implementado con hardware o servicios reales",
          "(Firebase Auth, Cloud Firestore, GPS, cámara, contactos,",
          "acelerómetro y giroscopio, OSRM).",
          "Borde punteado: pendiente o con datos de prueba en esta entrega.",
          "Actores de la derecha: sistemas externos que usa cada caso de uso."]
ly = 1395
svg.append(f'<rect x="20" y="{ly}" width="560" height="{len(legend) * 20 + 16}" rx="6" fill="#E6E6E6" stroke="#333"/>')
for i, l in enumerate(legend):
    svg.append(f'<text x="32" y="{ly + 24 + i * 20}" font-family="{FONT}" font-size="14" fill="#000">{l}</text>')

svg.append("</svg>")
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(svg))
