
/* =========================================
   LETTORE MUSICALE CONDIVISO
========================================= */

// Percorso della futura canzone
const MUSIC_PATH = "assets/audio/canzone.mp3";

// Chiave per ricordare il punto della riproduzione
const MUSIC_POSITION_KEY = "musica-posizione";

// Creiamo l'elemento audio
const music = new Audio(MUSIC_PATH);
music.loop = true;
music.preload = "metadata";

// Recuperiamo il punto salvato
const savedPosition = Number(
    sessionStorage.getItem(MUSIC_POSITION_KEY) || 0
);

// Creiamo il lettore
const player = document.createElement("div");
player.className = "music-player";

player.innerHTML = `
    <button class="music-button" id="music-button" type="button">
        <span class="music-icon">♫</span>
        <span id="music-button-text">Ascolta</span>
    </button>
    <span class="music-status" id="music-status">
        La nostra musica ♡
    </span>
`;

// Inseriamo il lettore nella pagina
document.body.appendChild(player);

// Recuperiamo i suoi elementi
const musicButton = document.getElementById("music-button");
const musicButtonText = document.getElementById("music-button-text");
const musicStatus = document.getElementById("music-status");

// Quando i dati della canzone sono disponibili,
// ripristiniamo il punto raggiunto nella pagina precedente
music.addEventListener("loadedmetadata", () => {
    if (savedPosition > 0 && savedPosition < music.duration) {
        music.currentTime = savedPosition;
        musicStatus.textContent = "Pronta a riprendere ♡";
    }
});

// Salviamo periodicamente la posizione della canzone
music.addEventListener("timeupdate", () => {
    sessionStorage.setItem(
        MUSIC_POSITION_KEY,
        String(music.currentTime)
    );
});

// Gestiamo il pulsante di riproduzione
musicButton.addEventListener("click", async () => {

    if (music.paused) {
        try {
            await music.play();
            musicButtonText.textContent = "Pausa";
            musicStatus.textContent = "La nostra musica ♡";
            player.classList.add("playing");
        } catch (error) {
            musicStatus.textContent = "Aggiungi canzone.mp3";
        }

    } else {
        music.pause();
        musicButtonText.textContent = "Ascolta";
        musicStatus.textContent = "In pausa ♡";
        player.classList.remove("playing");
    }
});

// Aggiorniamo l'interfaccia quando la musica si interrompe
music.addEventListener("pause", () => {
    musicButtonText.textContent = "Ascolta";
    player.classList.remove("playing");
});

// Se il file audio non è ancora presente
music.addEventListener("error", () => {
    musicButton.disabled = true;
    musicButtonText.textContent = "In arrivo";
    musicStatus.textContent = "La nostra musica arriverà ♡";
});

// Funzione globale per mettere in pausa la musica
// Verrà utilizzata anche dalla pagina del regalo
window.pauseSiteMusic = function () {
    music.pause();
};

// Salviamo la posizione anche quando si cambia pagina
window.addEventListener("pagehide", () => {
    if (!music.error && Number.isFinite(music.currentTime)) {
        sessionStorage.setItem(
            MUSIC_POSITION_KEY,
            String(music.currentTime)
        );
    }
});
