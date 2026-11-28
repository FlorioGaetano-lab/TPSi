
/* ==========================================
   REGALO ASCII - ANIMAZIONE COMPLETA
   ========================================== */

// Elementi della pagina
const giftButton = document.getElementById("gift-ascii-button");
const giftCanvas = document.getElementById("gift-canvas");
const giftInstruction = document.getElementById("gift-instruction");
const giftMessage = document.getElementById("gift-message");

// Contesto grafico
const ctx = giftCanvas.getContext("2d");

// Percorso del JSON
const ANIMATION_PATH = "./assets/ascii/animazione.json";

// Dati e stato dell'animazione
let animationData = null;
let animationFrame = 0;
let lastFrameTime = 0;
let animationStarted = false;

// ==========================================
// DECODIFICA DEI COLORI
// ==========================================

function decodeColors(base64String) {

    const binary = atob(base64String);
    const colors = new Uint8Array(binary.length);

    for (let i = 0; i < binary.length; i++) {
        colors[i] = binary.charCodeAt(i);
    }

    return colors;
}

// ==========================================
// DISEGNO DI UN FOTOGRAMMA
// ==========================================

function drawFrame(frameIndex) {

    const frame = animationData.frames[frameIndex];

    if (!frame) return;

    const characters = frame.c;
    const colors = decodeColors(frame.rgb);

    const cols = animationData.cols;
    const rows = animationData.rows;

    const cellWidth = animationData.width / cols;
    const cellHeight = animationData.height / rows;

    // Sfondo della scena
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, animationData.width, animationData.height);

    // Impostazioni dei caratteri
    ctx.font = `${cellHeight}px monospace`;
    ctx.textBaseline = "top";

    // Disegniamo i caratteri colorati
    for (let i = 0; i < characters.length; i++) {

        const character = characters[i];

        if (character === " ") continue;

        const row = Math.floor(i / cols);
        const col = i % cols;

        const r = colors[i * 3];
        const g = colors[i * 3 + 1];
        const b = colors[i * 3 + 2];

        ctx.fillStyle = `rgb(${r}, ${g}, ${b})`;

        ctx.fillText(
            character,
            col * cellWidth,
            row * cellHeight
        );
    }
}

// ==========================================
// CARICAMENTO DELL'ANIMAZIONE
// ==========================================

async function loadAnimation() {

    try {

        const response = await fetch(ANIMATION_PATH);

        if (!response.ok) {
            throw new Error("JSON non trovato: " + response.status);
        }

        animationData = await response.json();

        // Verifichiamo la struttura del file
        if (
            !animationData.frames ||
            !animationData.frames.length ||
            !animationData.fps
        ) {
            throw new Error("Struttura dell'animazione non valida.");
        }

        // Mostriamo subito il primo fotogramma:
        // il regalo appare chiuso prima del clic.
        drawFrame(0);

        console.log("Regalo ASCII caricato!");
        console.log("Fotogrammi:", animationData.frames.length);

    } catch (error) {

        console.error("Errore caricamento regalo:", error);

        giftInstruction.textContent =
            "Non riesco a preparare la sorpresa. ♡";
    }
}

// ==========================================
// RIPRODUZIONE DELL'ANIMAZIONE
// ==========================================

function playAnimation(timestamp) {

    if (!animationStarted) return;

    const frameDuration = 1000 / animationData.fps;

    if (timestamp - lastFrameTime >= frameDuration) {

        drawFrame(animationFrame);

        lastFrameTime = timestamp;
        animationFrame++;

        // Dopo l'introduzione torniamo all'inizio
        // della parte finale, che rimane in loop.
        if (animationFrame >= animationData.frames.length) {
            animationFrame = animationData.loopStart ?? 0;
        }
    }

    requestAnimationFrame(playAnimation);
}

// ==========================================
// APERTURA DEL REGALO
// ==========================================

function openGift() {

    // Evitiamo di avviare più volte l'animazione
    if (!animationData || animationStarted) return;

    animationStarted = true;

    // Blocchiamo ulteriori clic
    giftButton.disabled = true;

    // Mettiamo in pausa la musica, se disponibile
    if (window.pauseSiteMusic) {
        window.pauseSiteMusic();
    }

    // Aggiorniamo il testo
    giftInstruction.textContent =
        "Una sorpresa tutta per te... ♡";

    // Mostriamo la dedica
    giftMessage.hidden = false;

    // Partiamo dal primo fotogramma
    animationFrame = 0;
    lastFrameTime = 0;

    requestAnimationFrame(playAnimation);
}

// ==========================================
// EVENTI
// ==========================================

// Il clic sulla confezione avvia l'animazione
giftButton.addEventListener("click", openGift);

// Carichiamo il JSON appena viene aperta la pagina
loadAnimation();
