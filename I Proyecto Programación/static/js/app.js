function isValidEmail(email) {
    return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email);
}

function openPopup({
    title = "Aviso",
    message = "",
    type = "info",
    confirmText = "Aceptar",
    cancelText = "Cancelar",
    showCancel = false,
} = {}) {
    const backdrop = document.getElementById("popupBackdrop");
    const titleElement = document.getElementById("popupTitle");
    const messageElement = document.getElementById("popupMessage");
    const acceptButton = document.getElementById("popupAccept");
    const cancelButton = document.getElementById("popupCancel");
    const closeButton = document.getElementById("popupClose");

    if (!backdrop || !titleElement || !messageElement || !acceptButton || !cancelButton || !closeButton) {
        return Promise.resolve(false);
    }

    return new Promise((resolve) => {
        const close = (result) => {
            backdrop.hidden = true;
            backdrop.classList.remove("popup-error", "popup-success", "popup-warning", "popup-info");
            acceptButton.onclick = null;
            cancelButton.onclick = null;
            closeButton.onclick = null;
            document.removeEventListener("keydown", handleKeydown);
            resolve(result);
        };

        const handleKeydown = (event) => {
            if (event.key === "Escape") close(false);
        };

        
        titleElement.textContent = title;
        messageElement.textContent = message;
        acceptButton.textContent = confirmText;
        cancelButton.textContent = cancelText;
        cancelButton.hidden = !showCancel;

        backdrop.hidden = false;
        backdrop.classList.add(`popup-${type}`);

        acceptButton.onclick = () => close(true);
        cancelButton.onclick = () => close(false);
        closeButton.onclick = () => close(false);
        document.addEventListener("keydown", handleKeydown);
        acceptButton.focus();
    });
}

function showMessage(message, type = "info") {
    const titles = {
        error: "Revise la información",
        success: "Operación realizada con exito",
        warning: "¿Desea continuar?",
        info: "Aviso",
    };

    return openPopup({
        title: titles[type] || "Aviso",
        message,
        type,
        confirmText: type === "success" ? "Volver" : "Aceptar",
        showCancel: false,
    });
}

function getRecentSearches() {
    try {
        return JSON.parse(localStorage.getItem("recentSearches") || "[]");
    } catch {
        return [];
    }
}

function saveRecentSearch(query) {
    const cleanQuery = query.trim();
    if (!cleanQuery) return;

    const searches = getRecentSearches().filter((item) => item.toLowerCase() !== cleanQuery.toLowerCase());
    searches.unshift(cleanQuery);
    localStorage.setItem("recentSearches", JSON.stringify(searches.slice(0, 5)));
}

function setupRecentSearches() {
    const form = document.querySelector(".top-search");
    const input = document.getElementById("topSearchInput");
    const panel = document.getElementById("recentSearches");

    if (!form || !input || !panel) return;

    const render = () => {
        const searches = getRecentSearches().slice(0, 5);
        panel.innerHTML = "";

        if (!searches.length) {
            panel.hidden = true;
            return;
        }

        searches.forEach((item) => {
            const button = document.createElement("button");
            button.type = "button";
            button.innerHTML = `<span>${item}</span><span>x</span>`;
            button.addEventListener("mousedown", (event) => {
                event.preventDefault();
                input.value = item;
                form.requestSubmit();
            });
            panel.appendChild(button);
        });

        panel.hidden = document.activeElement !== input;
    };

    input.addEventListener("focus", render);
    input.addEventListener("input", render);
    input.addEventListener("blur", () => {
        window.setTimeout(() => {
            panel.hidden = true;
        }, 120);
    });

    form.addEventListener("submit", (event) => {
        const query = input.value.trim();
        if (!query) {
            event.preventDefault();
            input.focus();
            return;
        }
        saveRecentSearch(query);
    });
}

document.addEventListener("DOMContentLoaded", () => {
    const profileToggle = document.getElementById("profileToggle");
    const profileMenu = document.getElementById("profileMenu");
    const menuToggle = document.getElementById("menuToggle");
    const mainMenu = document.getElementById("mainMenu");

    const closeProfileMenu = () => {
        if (!profileToggle || !profileMenu) return;
        profileToggle.setAttribute("aria-expanded", "false");
        profileMenu.classList.remove("is-open");
    };

    if (profileToggle && profileMenu) {
        profileToggle.addEventListener("click", (event) => {
            event.stopPropagation();
            const isOpen = profileMenu.classList.toggle("is-open");
            profileToggle.setAttribute("aria-expanded", String(isOpen));
        });
    }

    if (menuToggle && mainMenu) {
        const closeMenu = () => {
            menuToggle.classList.remove("is-open");
            mainMenu.classList.remove("is-open");
            menuToggle.setAttribute("aria-expanded", "false");
        };

        menuToggle.addEventListener("click", (event) => {
            event.stopPropagation();
            const isOpen = mainMenu.classList.toggle("is-open");
            menuToggle.classList.toggle("is-open", isOpen);
            menuToggle.setAttribute("aria-expanded", String(isOpen));
        });

        mainMenu.addEventListener("click", (event) => {
            if (event.target.closest("a")) closeMenu();
        });
    }

    document.addEventListener("click", (event) => {
        if (!event.target.closest(".profile-menu")) closeProfileMenu();
        if (mainMenu && menuToggle && !event.target.closest(".navbar")) {
            menuToggle.classList.remove("is-open");
            mainMenu.classList.remove("is-open");
            menuToggle.setAttribute("aria-expanded", "false");
        }
    });

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") closeProfileMenu();
    });

    setupRecentSearches();

    document.querySelectorAll('input[name="telefono"]').forEach((input) => {
        input.addEventListener("input", () => {
            input.value = input.value.replace(/\D/g, "").slice(0, 8);
        });
    });

    document.querySelectorAll("[data-contact-form]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            const requiredFields = Array.from(form.querySelectorAll("[required]"));
            const missingField = requiredFields.find((field) => !field.value.trim());

            if (missingField) {
                event.preventDefault();
                showMessage("Todos los campos son obligatorios.", "error");
                missingField.focus();
                return;
            }

            const phoneInput = form.querySelector('input[name="telefono"]');
            const emailInput = form.querySelector('input[name="correo"]');

            if (phoneInput && !/^\d{8}$/.test(phoneInput.value.trim())) {
                event.preventDefault();
                showMessage("El numero de telefono debe tener exactamente 8 digitos.", "error");
                phoneInput.focus();
                return;
            }

            if (emailInput && !isValidEmail(emailInput.value.trim())) {
                event.preventDefault();
                showMessage("El correo electronico debe tener un formato valido.", "error");
                emailInput.focus();
            }
        });
    });

    document.querySelectorAll("form[data-confirm]").forEach((form) => {
        form.addEventListener("submit", async (event) => {
            if (event.defaultPrevented || form.dataset.confirmed === "true") return;

            event.preventDefault();
            const accepted = await openPopup({
                title: form.dataset.confirmTitle,
                message: form.dataset.confirm,
                type: "warning",
                confirmText: form.dataset.confirmAction || "Aceptar",
                cancelText: "Cancelar",
                showCancel: true,
            });

            if (accepted) {
                form.dataset.confirmed = "true";
                form.submit();
            }
        });
    });

    document.querySelectorAll("a[data-confirm-link]").forEach((link) => {
        link.addEventListener("click", async (event) => {
            event.preventDefault();
            const accepted = await openPopup({
                title: link.dataset.confirmTitle,
                message: link.dataset.confirmLink,
                type: "warning",
                confirmText: link.dataset.confirmAction || "Salir",
                cancelText: "Cancelar",
                showCancel: true,
            });

            if (accepted) {
                window.location.href = link.href;
            }
        });
    });

    const flashMessages = window.flashMessages || [];
    (async () => {
        for (const [category, message] of flashMessages) {
            await showMessage(message, category);
        }
    })();
});
