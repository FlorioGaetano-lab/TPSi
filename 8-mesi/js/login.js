
// ==========================================
// CONFIGURAZIONE
// ==========================================

// TODO: inserisci qui il codice segreto
const PASSCODE = "280326";


// ==========================================
// ELEMENTI DELLA PAGINA
// ==========================================

const loginContainer = document.querySelector(".login-container");
const questionScreen = document.querySelector("#question-screen");

const passcodeForm = document.querySelector("#passcode-form");
const passcodeInput = document.querySelector("#passcode");
const feedback = document.querySelector("#feedback");

const couplePhoto = document.querySelector("#couple-photo");
const photoPlaceholder = document.querySelector("#photo-placeholder");

const questionCard = document.querySelector(".question-card");
const sadCard = document.querySelector("#sad-card");

const yesButton = document.querySelector("#yes-button");
const noButton = document.querySelector("#no-button");
const backButton = document.querySelector("#back-button");

// ==========================================
// GESTIONE DELLA FOTO INIZIALE
// ==========================================

couplePhoto.addEventListener("error", function () {
    couplePhoto.style.display = "none";
    photoPlaceholder.style.display = "flex";
});

couplePhoto.addEventListener("load", function () {
    couplePhoto.style.display = "block";
    photoPlaceholder.style.display = "none";
});

// Controlla anche se la foto è già stata caricata
if (couplePhoto.complete) {
    if (couplePhoto.naturalWidth > 0) {
        couplePhoto.style.display = "block";
        photoPlaceholder.style.display = "none";
    } else {
        couplePhoto.style.display = "none";
        photoPlaceholder.style.display = "flex";
    }
}


// ==========================================
// CONTROLLO DEL CODICE SEGRETO
// ==========================================

passcodeForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const insertedCode = passcodeInput.value.trim();

    if (insertedCode === PASSCODE) {

    feedback.textContent =
        "Hai trovato la chiave... benvenuta amore mio! ❤️";

    feedback.className = "success";
    sessionStorage.setItem("sito-sbloccato", "true");
    setTimeout(function () {

        loginContainer.hidden = true;
        questionScreen.hidden = false;

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });

    }, 900);
    }else {

        feedback.textContent =
            "Mmm... non è questa la chiave, riprova tesoro ♡";

        feedback.className = "";

        passcodeInput.value = "";
        passcodeInput.focus();
    }
});


// Accetta solamente numeri, massimo 8 cifre
passcodeInput.addEventListener("input", function () {
    this.value = this.value.replace(/\D/g, "").slice(0, 8);
});


// ==========================================
// RISPOSTA: NO
// ==========================================

noButton.addEventListener("click", function () {
    questionCard.hidden = true;
    sadCard.hidden = false;
});


// ==========================================
// RITORNO ALLA DOMANDA
// ==========================================

backButton.addEventListener("click", function () {
    sadCard.hidden = true;
    questionCard.hidden = false;
});
// ==========================================
// RISPOSTA: SI - APERTURA HOMEPAGE
// ==========================================

const homeScreen = document.querySelector("#home-screen");

yesButton.addEventListener("click", function () {

    // Nasconde la schermata della domanda
    questionScreen.hidden = true;

    // Mostra la homepage
    homeScreen.hidden = false;

    // Torna all'inizio della pagina
    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

});
// ==========================================
// RIPRISTINO DELLA HOMEPAGE
// ==========================================

// Se il codice è già stato inserito in questa
// sessione, mostra direttamente la homepage.

if (sessionStorage.getItem("sito-sbloccato") === "true") {

    loginContainer.hidden = true;
    questionScreen.hidden = true;
    homeScreen.hidden = false;

}
