
/* ==========================================
   GALLERIA FOTOGRAFICA
=========================================== */

// Recupera tutte le fotografie
const memoryPhotos = document.querySelectorAll(".memory-photo");

// Elementi della visualizzazione ingrandita
const lightbox = document.querySelector("#lightbox");
const lightboxImage = document.querySelector("#lightbox-image");

const closeButton = document.querySelector("#lightbox-close");
const previousButton = document.querySelector("#lightbox-prev");
const nextButton = document.querySelector("#lightbox-next");
const counter = document.querySelector("#lightbox-counter");

// Indice della fotografia attualmente visualizzata
let currentPhoto = 0;


// ==========================================
// APERTURA DI UNA FOTOGRAFIA
// ==========================================

function openPhoto(index) {

    currentPhoto = index;

    const selectedPhoto = memoryPhotos[currentPhoto];

    // Recupera il percorso dell'immagine selezionata
    lightboxImage.src = selectedPhoto.dataset.full;

    // Aggiorna il contatore
    counter.textContent =
        `${currentPhoto + 1} / ${memoryPhotos.length}`;

    // Mostra la visualizzazione ingrandita
    lightbox.hidden = false;

    // Impedisce lo scorrimento della pagina sottostante
    document.body.style.overflow = "hidden";
}


// Ogni fotografia apre la propria visualizzazione
memoryPhotos.forEach(function (photo, index) {

    photo.addEventListener("click", function () {
        openPhoto(index);
    });

});


// ==========================================
// CHIUSURA
// ==========================================

function closeLightbox() {

    lightbox.hidden = true;
    lightboxImage.src = "";

    document.body.style.overflow = "";

}

closeButton.addEventListener("click", closeLightbox);


// Chiude anche cliccando sullo sfondo
lightbox.addEventListener("click", function (event) {

    if (event.target === lightbox) {
        closeLightbox();
    }

});


// ==========================================
// FOTOGRAFIA PRECEDENTE
// ==========================================

previousButton.addEventListener("click", function () {

    const previousIndex =
        (currentPhoto - 1 + memoryPhotos.length) %
        memoryPhotos.length;

    openPhoto(previousIndex);

});


// ==========================================
// FOTOGRAFIA SUCCESSIVA
// ==========================================

nextButton.addEventListener("click", function () {

    const nextIndex =
        (currentPhoto + 1) % memoryPhotos.length;

    openPhoto(nextIndex);

});


// ==========================================
// TASTIERA
// ==========================================

document.addEventListener("keydown", function (event) {

    if (lightbox.hidden) return;

    if (event.key === "Escape") {
        closeLightbox();
    }

    if (event.key === "ArrowRight") {
        nextButton.click();
    }

    if (event.key === "ArrowLeft") {
        previousButton.click();
    }

});
