"""Render the report's global use-case diagram in a fixed UML layout."""

from html import escape
from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 3200, 1600
BLACK = "#111111"
items = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}px" height="{HEIGHT}px" viewBox="0 0 {WIDTH} {HEIGHT}">',
    '<rect width="100%" height="100%" fill="#ffffff"/>',
]


def text(x, y, value, size=31, *, weight="400", italic=False, anchor="middle"):
    style = ' font-style="italic"' if italic else ""
    items.append(
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
        f'font-family="Arial, Helvetica, sans-serif" font-size="{size}px" '
        f'font-weight="{weight}"{style} fill="{BLACK}">{escape(value)}</text>'
    )


def line(d, *, dashed=False, width=3):
    dash = ' stroke-dasharray="11 9"' if dashed else ""
    items.append(
        f'<path d="{d}" fill="none" stroke="{BLACK}" stroke-width="{width}" '
        f'stroke-linecap="square" stroke-linejoin="miter"{dash}/>'
    )


def open_arrow(tip_x, tip_y, direction, size=16):
    """UML dependency arrowhead: an unfilled, open V, not a filled triangle."""
    if direction == "right":
        points = (tip_x - size, tip_y - size * 0.65, tip_x, tip_y, tip_x - size, tip_y + size * 0.65)
    elif direction == "left":
        points = (tip_x + size, tip_y - size * 0.65, tip_x, tip_y, tip_x + size, tip_y + size * 0.65)
    else:
        raise ValueError(direction)
    x1, y1, x2, y2, x3, y3 = points
    line(f"M {x1} {y1} L {x2} {y2} L {x3} {y3}", width=3)


def generalization_triangle(tip_x, y, base_x, half_height=19):
    """Hollow UML generalization triangle pointing toward its superclass."""
    items.append(
        f'<path d="M {base_x} {y-half_height} L {tip_x} {y} L {base_x} {y+half_height} Z" '
        f'fill="#ffffff" stroke="{BLACK}" stroke-width="3"/>'
    )


def package(x, y, w, h, title):
    tab_w, tab_h = 650, 36
    items.append(
        f'<path d="M {x} {y+tab_h} L {x} {y+h} L {x+w} {y+h} L {x+w} {y+tab_h} '
        f'L {x+tab_w} {y+tab_h} L {x+tab_w} {y} L {x+55} {y} L {x+55} {y+tab_h} Z" '
        f'fill="#ffffff" stroke="{BLACK}" stroke-width="2.5"/>'
    )
    text(x + tab_w / 2, y + 28, title, size=31, weight="600")


def use_case(cx, cy, w, h, value, *, size=30, two_lines=False):
    items.append(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{w/2}" ry="{h/2}" '
        f'fill="#ffffff" stroke="{BLACK}" stroke-width="2.7"/>'
    )
    if isinstance(value, str):
        values = value.split("\n")
    else:
        values = value
    line_gap = size * 1.12
    start_y = cy - (len(values) - 1) * line_gap / 2 + size * 0.34
    for i, value_line in enumerate(values):
        text(cx, start_y + i * line_gap, value_line, size=size)


def actor(cx, cy, name, *, abstract=False):
    """Standard stick-figure actor with its name below the symbol."""
    items.append(
        f'<circle cx="{cx}" cy="{cy-30}" r="16" fill="#ffffff" '
        f'stroke="{BLACK}" stroke-width="3"/>'
    )
    line(
        f'M {cx} {cy-14} L {cx} {cy+27} '
        f'M {cx-27} {cy+1} L {cx+27} {cy+1} '
        f'M {cx} {cy+27} L {cx-22} {cy+57} '
        f'M {cx} {cy+27} L {cx+22} {cy+57}',
        width=3,
    )
    text(cx, cy + 91, name, size=36, weight="500", italic=abstract)
    if abstract:
        text(cx, cy + 121, "«abstract»", size=24)


# System boundary and UML package frames.
items.append(
    f'<rect x="650" y="70" width="2490" height="1450" '
    f'fill="#ffffff" stroke="{BLACK}" stroke-width="3.2"/>'
)
text(1895, 116, "Plateforme GMAO d’IPROTEX Tunisie", size=40, weight="600")
package(690, 140, 2410, 210, "Fonctions communes")
package(690, 360, 2410, 520, "Administration et gestion du parc")
package(690, 900, 2410, 265, "Opérations de l’opérateur")
package(690, 1185, 2410, 315, "Interventions techniques")

# Actor generalization set: each role specializes the abstract common user.
# The shared trunk is the UML generalization-set junction; the hollow triangle
# points to the abstract superclass.
line("M 85 235 L 85 1360 M 85 600 L 354 600 M 85 1030 L 354 1030 M 85 1360 L 354 1360")
line("M 85 235 L 314 235")
generalization_triangle(350, 235, 314)

# Plain, individual actor-to-use-case associations. They are intentionally
# drawn before the use cases so their endpoints meet the ellipse boundaries.
association_ends = [
    (404, 239, 1000, 225), (404, 239, 1000, 305),  # common user
    (404, 604, 975, 435), (404, 604, 975, 500), (404, 604, 975, 565),
    (404, 604, 975, 630), (404, 604, 975, 695), (404, 604, 975, 760),
    (404, 604, 1000, 1440),                           # administrator validates
    (404, 1034, 1000, 985), (404, 1034, 1000, 1085),  # operator
    (404, 1364, 1000, 1270), (404, 1364, 1000, 1360),
    (404, 1364, 1000, 1450),                          # technician
]
for x1, y1, x2, y2 in association_ends:
    line(f"M {x1} {y1} L {x2} {y2}", width=2.8)

# «include» and «extend» dependencies, with their standard dashed lines and
# open dependency arrowheads. Include arrows point to the included behaviour;
# the extend arrow points back to its base use case.
line("M 1600 985 L 2090 985", dashed=True, width=2.8)
open_arrow(2100, 985, "right")
text(1850, 969, "«include»", size=26)
line("M 1600 1085 L 2090 1085", dashed=True, width=2.8)
open_arrow(2100, 1085, "right")
text(1850, 1069, "«include»", size=26)
line("M 2115 1450 L 1610 1450", dashed=True, width=2.8)
open_arrow(1600, 1450, "left")
text(1858, 1431, "«extend» [plan préventif actif]", size=26)

# Abstract common actor and principal actors, all outside the system boundary.
actor(380, 235, "Utilisateur authentifié", abstract=True)
actor(380, 600, "Administrateur")
actor(380, 1030, "Opérateur")
actor(380, 1360, "Technicien")

# Common use cases inherited by the three specialized actors.
use_case(1300, 225, 600, 68, "S’authentifier et gérer son profil", size=34)
use_case(1300, 305, 600, 68, "Consulter le tableau de bord", size=34)

# Administrator use cases: one column keeps the high degree of associations
# legible and prevents actor links from crossing other use cases.
admin_cases = [
    (435, "Gérer les utilisateurs et les rôles"),
    (500, "Gérer les machines, modules et référentiels"),
    (565, "Gérer les documents techniques"),
    (630, "Structurer les plans préventifs"),
    (695, "Créer et affecter les ordres de travail"),
    (760, "Gérer les stocks et les pièces"),
]
for cy, label in admin_cases:
    use_case(1400, cy, 850, 56, label, size=33)

# Operator use cases and the behaviours they include.
use_case(1300, 985, 600, 74, "Signaler une panne", size=34)
use_case(2400, 985, 600, 74, "Créer l’ordre de travail correctif", size=34)
use_case(1300, 1085, 600, 76, "Exécuter l’intervention\npréventive affectée", size=33)
use_case(2400, 1085, 600, 76, "Renseigner la liste de contrôle", size=34)

# Technician use cases. Validation is also associated with the administrator,
# which reflects its review responsibility without implying role inheritance.
use_case(1300, 1270, 600, 76, "Traiter un ordre de travail", size=34)
use_case(1300, 1360, 600, 76, "Demander des pièces", size=34)
use_case(1300, 1450, 600, 76, "Valider une intervention", size=34)
use_case(2455, 1450, 680, 76, "Planifier automatiquement\nl’échéance suivante", size=33)

items.append("</svg>")
svg = "\n".join(items)
svg_path = ROOT / "global-use-case-overview.svg"
png_path = ROOT / "global-use-case-overview.png"
svg_path.write_text(svg, encoding="utf-8")
document = fitz.open(stream=svg.encode("utf-8"), filetype="svg")
pixmap = document[0].get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
pixmap.save(png_path)
print(f"Wrote {svg_path} and {png_path} ({pixmap.width}x{pixmap.height})")
