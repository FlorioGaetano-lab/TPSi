
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ESPORTATORE ANIMAZIONE REGALO ASCII

Utilizza regalo_orso_ascii.py per generare:
- 6 secondi di animazione iniziale
- 2 secondi di animazione finale da ripetere

Il risultato viene salvato in:
assets/ascii/animazione.json
"""

import os
import json
import math
import base64
import random

# Attiviamo la modalità grafica nascosta prima di importare Pygame
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import regalo_orso_ascii as scena


# =========================================
# IMPOSTAZIONI
# =========================================

FPS = 30

DURATA_INIZIALE = 6
DURATA_CODA = 2

NUM_FRAME_INIZIALI = FPS * DURATA_INIZIALE
NUM_FRAME_CODA = FPS * DURATA_CODA
NUM_FRAME_TOTALI = NUM_FRAME_INIZIALI + NUM_FRAME_CODA

DT = 1 / FPS

# Percorso del file finale
CARTELLA_PROGETTO = os.path.dirname(os.path.abspath(__file__))

CARTELLA_OUTPUT = os.path.join(
    CARTELLA_PROGETTO,
    "assets",
    "ascii"
)

FILE_OUTPUT = os.path.join(
    CARTELLA_OUTPUT,
    "animazione.json"
)


# =========================================
# CONVERSIONE IN ASCII
# =========================================

def converti_fotogramma(app, momento):

    # Disegniamo la scena originale
    informazioni_cuore = app.draw_scene(momento)

    # Riduciamo la scena alla griglia ASCII
    piccola = scena.pygame.transform.smoothscale(
        app.scene,
        (app.cols, app.rows)
    )

    dati = scena.pygame.image.tobytes(piccola, "RGB")

    numero_celle = app.cols * app.rows

    caratteri = [" "] * numero_celle
    colori = bytearray(numero_celle * 3)

    # Convertiamo ogni pixel in un carattere colorato
    for i in range(numero_celle):

        j = i * 3

        r = dati[j]
        g = dati[j + 1]
        b = dati[j + 2]

        luminosita = max(r, g, b)

        if luminosita < 22:
            continue

        livello = luminosita / 255.0

        caratteri[i] = scena.RAMP[
            min(7, int(livello * 8))
        ][app.pick[i]]

        fattore = 255.0 / luminosita * (
            0.6 + 0.4 * livello
        )

        colori[i * 3] = min(255, int(r * fattore))
        colori[i * 3 + 1] = min(255, int(g * fattore))
        colori[i * 3 + 2] = min(255, int(b * fattore))

    # Stelline sullo sfondo
    for c, riga, fase, grande in app.stars:

        i = riga * app.cols + c

        if caratteri[i] == " ":

            tw = math.sin(momento * 2 + fase)

            if tw > 0.15:

                caratteri[i] = "*" if grande else "."

                luce = int(110 + 120 * tw)

                colori[i * 3] = luce
                colori[i * 3 + 1] = luce
                colori[i * 3 + 2] = min(255, luce + 30)

    # Coriandoli
    for particella in app.parts:

        c = int(particella.x / app.sx)
        riga = int(particella.y / app.sy)

        if 0 <= c < app.cols and 0 <= riga < app.rows:

            i = riga * app.cols + c

            caratteri[i] = particella.ch

            colori[i * 3] = particella.col[0]
            colori[i * 3 + 1] = particella.col[1]
            colori[i * 3 + 2] = particella.col[2]

    # Scritta I LOVE YOU sul cuore
    if informazioni_cuore:

        c0 = (
            int(informazioni_cuore[0] / app.sx)
            - len(scena.LOVE_TEXT) // 2
        )

        riga = int(informazioni_cuore[1] / app.sy)

        for n, carattere in enumerate(scena.LOVE_TEXT):

            c = c0 + n

            if carattere != " " and 0 <= c < app.cols and 0 <= riga < app.rows:

                i = riga * app.cols + c

                caratteri[i] = carattere

                colori[i * 3] = 255
                colori[i * 3 + 1] = 255
                colori[i * 3 + 2] = 255

    # Convertiamo i colori in Base64 per ridurre il peso del file
    colori_base64 = base64.b64encode(
        colori
    ).decode("ascii")

    return {
        "c": "".join(caratteri),
        "rgb": colori_base64
    }


# =========================================
# GENERAZIONE DELL'ANIMAZIONE
# =========================================

def genera_animazione():

    print("Preparazione della scena ASCII...")

    random.seed(7)

    # Creiamo l'applicazione originale senza mostrare finestre
    app = scena.App()

    app.state = "play"
    app.T = 0.0

    fotogrammi = []

    print("Generazione dei fotogrammi...")

    for i in range(NUM_FRAME_TOTALI):

        # Il primo fotogramma parte da T = 0
        if i > 0:
            app.update(DT)

        momento = i * DT

        fotogramma = converti_fotogramma(
            app,
            momento
        )

        fotogrammi.append(fotogramma)

        # Mostriamo il progresso ogni 30 fotogrammi
        if (i + 1) % FPS == 0:

            secondi = (i + 1) / FPS

            print(
                f"Generati {i + 1}/{NUM_FRAME_TOTALI} "
                f"fotogrammi ({secondi:.0f} secondi)"
            )

    # Creiamo la cartella di destinazione se manca
    os.makedirs(CARTELLA_OUTPUT, exist_ok=True)

    # Informazioni necessarie al browser per riprodurre la scena
    risultato = {
        "width": scena.W,
        "height": scena.H,
        "cols": app.cols,
        "rows": app.rows,
        "fps": FPS,
        "introFrames": NUM_FRAME_INIZIALI,
        "loopStart": NUM_FRAME_INIZIALI,
        "frames": fotogrammi
    }

    print("Salvataggio dell'animazione...")

    with open(FILE_OUTPUT, "w", encoding="utf-8") as file:

        json.dump(
            risultato,
            file,
            separators=(",", ":")
        )

    scena.pygame.quit()

    print("\nAnimazione generata correttamente!")
    print(f"File: {FILE_OUTPUT}")
    print(f"Fotogrammi: {NUM_FRAME_TOTALI}")
    print(f"Durata iniziale: {DURATA_INIZIALE} secondi")
    print(f"Loop finale: {DURATA_CODA} secondi")


# =========================================
# AVVIO
# =========================================

if __name__ == "__main__":
    genera_animazione()
