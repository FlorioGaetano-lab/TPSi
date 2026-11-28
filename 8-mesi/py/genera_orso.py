
from pathlib import Path
import math
import html

# ==========================================
# GENERATORE ORSETTO ASCII
# ==========================================

# Dimensioni della griglia
WIDTH = 78
HEIGHT = 48

# Cartella e file di destinazione
OUTPUT_DIR = Path("assets/ascii")
OUTPUT_FILE = OUTPUT_DIR / "orso.html"

# Caratteri utilizzati per creare le sfumature
CHARS = " .:-=+*#%@"

# Colori dell'orsetto
BLUE = "#83baff"
LIGHT_BLUE = "#c5e1ff"
PINK = "#ed83bd"
WHITE = "#f4eaff"
RED = "#ff315b"


# Verifica se un punto appartiene a un'ellisse
def ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


# Verifica se un punto appartiene a un cuore
def heart(x, y, cx, cy, sx, sy):
    X = (x - cx) / sx
    Y = (y - cy) / sy

    equation = (X * X + Y * Y - 1) ** 3 - X * X * Y ** 3

    return equation <= 0 and Y < 0.75


# Determina la forma del corpo dell'orsetto
def is_bear(x, y):

    # Orecchie
    left_ear = ellipse(x, y, 25, 8, 6, 6)
    right_ear = ellipse(x, y, 53, 8, 6, 6)

    # Testa
    head = ellipse(x, y, 39, 16, 15, 12)

    # Corpo
    body = ellipse(x, y, 39, 32, 16, 13)

    # Braccia
    left_arm = ellipse(x, y, 21, 28, 10, 5)
    right_arm = ellipse(x, y, 57, 28, 10, 5)

    # Zampe
    left_leg = ellipse(x, y, 28, 44, 10, 4)
    right_leg = ellipse(x, y, 50, 44, 10, 4)

    return (
        left_ear or right_ear or head or body
        or left_arm or right_arm or left_leg or right_leg
    )


# Disegna il muso e gli occhi
def face_details(x, y):

    # Occhi
    if (x, y) in [(33, 14), (45, 14)]:
        return "•", WHITE

    # Muso
    if ellipse(x, y, 39, 19, 6, 3):
        if (x, y) == (39, 18):
            return "◆", PINK
        return "o", LIGHT_BLUE

    return None


# Genera il colore e il carattere di ogni punto
def pixel(x, y):

    # Grande cuore sul petto
    if heart(x, y, 39, 32, 6.5, 5.7):
        return "♥", RED

    # Interno delle orecchie
    if (
        ellipse(x, y, 25, 8, 3, 3)
        or ellipse(x, y, 53, 8, 3, 3)
    ):
        return "o", PINK

    # Dettagli del viso
    details = face_details(x, y)

    if details:
        return details

    # Caratteri variabili per creare l'effetto ASCII
    index = (x * 7 + y * 11) % len(CHARS)
    character = CHARS[index]

    # Piccole variazioni cromatiche
    if (x + y) % 9 == 0:
        color = PINK
    elif (x * 3 + y) % 7 == 0:
        color = LIGHT_BLUE
    else:
        color = BLUE

    return character, color



# ==========================================
# COSTRUZIONE DEL DISEGNO
# ==========================================

html_rows = []

for y in range(HEIGHT):

    row_parts = []
    current_color = None
    current_text = ""

    for x in range(WIDTH):

        # Gli spazi esterni alla sagoma non devono
        # ricevere un colore HTML
        if not is_bear(x, y):

            if current_text:
                row_parts.append(
                    f'<span style="color:{current_color}">'
                    f'{html.escape(current_text)}</span>'
                )
                current_text = ""
                current_color = None

            row_parts.append(" ")
            continue

        character, color = pixel(x, y)

        # Quando cambia il colore chiudiamo il gruppo precedente
        if color != current_color:

            if current_text:
                row_parts.append(
                    f'<span style="color:{current_color}">'
                    f'{html.escape(current_text)}</span>'
                )

            current_text = character
            current_color = color

        else:
            current_text += character

    # Chiudiamo l'ultimo gruppo della riga
    if current_text:
        row_parts.append(
            f'<span style="color:{current_color}">'
            f'{html.escape(current_text)}</span>'
        )

    html_rows.append("".join(row_parts))


# ==========================================
# ESPORTAZIONE HTML
# ==========================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

content = (
    '<pre class="ascii-bear">'
    + "\n".join(html_rows)
    + '</pre>'
)

OUTPUT_FILE.write_text(content, encoding="utf-8")

print("Orsetto ASCII generato correttamente!")
print(f"File creato: {OUTPUT_FILE}")
