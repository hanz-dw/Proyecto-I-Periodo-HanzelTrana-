const input = document.getElementById("searchInput");
const historyBox = document.getElementById("searchHistory");
const results = document.getElementById("results");

let searchHistory =
    JSON.parse(localStorage.getItem("searchHistory")) || [];

// Mostrar historial
function renderHistory() {
    if (searchHistory.length === 0) {
        historyBox.style.display = "none";
        return;
    }

    historyBox.innerHTML = "";

    searchHistory.forEach((item, index) => {
        const div = document.createElement("div");
        div.classList.add("history-item");

        div.innerHTML = `
            <div class="history-left">
                🕒 <span>${item}</span>
            </div>
            <span class="delete-history" data-index="${index}">
                ✕
            </span>
        `;

        // Buscar al hacer click
        div.querySelector(".history-left").addEventListener("click", () => {
            input.value = item;
            performSearch(item);
            historyBox.style.display = "none";
        });

        // Eliminar del historial
        div.querySelector(".delete-history").addEventListener("click", (e) => {
            e.stopPropagation();

            searchHistory.splice(index, 1);

            localStorage.setItem(
                "searchHistory",
                JSON.stringify(searchHistory)
            );

            renderHistory();
        });

        historyBox.appendChild(div);
    });

    historyBox.style.display = "block";
}

// Guardar búsqueda
function saveSearch(query) {
    if (!query.trim()) return;

    searchHistory = searchHistory.filter(item => item !== query);

    searchHistory.unshift(query);

    if (searchHistory.length > 5) {
        searchHistory.pop();
    }

    localStorage.setItem(
        "searchHistory",
        JSON.stringify(searchHistory)
    );
}

// Realizar búsqueda
async function performSearch(query) {
    if (!query.trim()) return;

    saveSearch(query);

    const res = await fetch(`/search?q=${encodeURIComponent(query)}`);
    const html = await res.text();

    results.innerHTML = html;
}

// Mostrar historial al hacer click
input.addEventListener("focus", () => {
    renderHistory();
});

// Ocultar historial
document.addEventListener("click", (e) => {
    if (!e.target.closest(".search-box")) {
        historyBox.style.display = "none";
    }
});

// Buscar al presionar Enter
input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
        performSearch(input.value);
        historyBox.style.display = "none";
    }
});