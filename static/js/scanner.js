"use strict";

(() => {
    const form = document.getElementById("scanner-form");
    const input = document.getElementById("image-input");
    const preview = document.getElementById("image-preview");
    const dropZone = document.getElementById("drop-zone");
    const status = document.getElementById("upload-status");
    const button = document.getElementById("identify-button");
    const progress = document.getElementById("upload-progress");

    function showFile(file) {
        if (!file) {
            preview.src = "";
            preview.classList.add("d-none");
            return;
        }
        const validTypes = ["image/png", "image/jpeg", "image/webp"];
        if (!validTypes.includes(file.type) || file.size > 5 * 1024 * 1024) {
            input.value = "";
            preview.classList.add("d-none");
            status.textContent = "Choose a PNG, JPG, or WEBP image under 5 MB.";
            status.className = "alert alert-danger mt-3";
            return;
        }
        preview.src = URL.createObjectURL(file);
        preview.classList.remove("d-none");
        status.textContent = "";
        status.className = "";
    }

    input.addEventListener("change", () => showFile(input.files[0]));
    ["dragenter", "dragover"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.add("is-dragging");
        });
    });
    ["dragleave", "drop"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.remove("is-dragging");
        });
    });
    dropZone.addEventListener("drop", (event) => {
        if (!event.dataTransfer.files.length) return;
        input.files = event.dataTransfer.files;
        showFile(input.files[0]);
    });
    form.addEventListener("submit", () => {
        button.disabled = true;
        button.textContent = "Processing...";
        progress.classList.remove("d-none");
        status.textContent = "Uploading image, improving readability, and extracting text. First-time OCR setup may take a little longer.";
        status.className = "alert alert-info mt-3";
    });
    form.addEventListener("reset", () => {
        button.disabled = false;
        button.textContent = "Identify text";
        status.textContent = "";
        status.className = "";
        preview.classList.add("d-none");
        progress.classList.add("d-none");
    });
})();
