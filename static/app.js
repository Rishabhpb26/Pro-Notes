(() => {
    const themeToggle = document.getElementById("themeToggle");
    const root = document.documentElement;
    const storedTheme = localStorage.getItem("theme");
    const preferredTheme = storedTheme || "light";

    root.setAttribute("data-theme", preferredTheme);
    if (themeToggle) {
        themeToggle.textContent = preferredTheme === "dark" ? "Light Mode" : "Dark Mode";
        themeToggle.addEventListener("click", () => {
            const nextTheme = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
            root.setAttribute("data-theme", nextTheme);
            localStorage.setItem("theme", nextTheme);
            themeToggle.textContent = nextTheme === "dark" ? "Light Mode" : "Dark Mode";
        });
    }

    const searchInput = document.getElementById("searchInput");
    const notes = document.querySelectorAll(".note-item");
    const noteContentInput = document.getElementById("noteContentInput");
    const contentCounter = document.getElementById("contentCounter");

    if (noteContentInput && contentCounter) {
        const updateCounter = () => {
            const maxLength = noteContentInput.getAttribute("maxlength") || "0";
            contentCounter.textContent = `${noteContentInput.value.length}/${maxLength}`;
        };
        noteContentInput.addEventListener("input", updateCounter);
        updateCounter();
    }

    const noteToggles = document.querySelectorAll(".note-toggle");
    noteToggles.forEach((toggle) => {
        toggle.addEventListener("click", () => {
            const noteBody = toggle.nextElementSibling;
            const indicator = toggle.querySelector(".toggle-indicator");
            if (!noteBody) {
                return;
            }
            const isHidden = noteBody.hasAttribute("hidden");
            if (isHidden) {
                noteBody.removeAttribute("hidden");
                toggle.setAttribute("aria-expanded", "true");
                if (indicator) {
                    indicator.textContent = "-";
                }
            } else {
                noteBody.setAttribute("hidden", "");
                toggle.setAttribute("aria-expanded", "false");
                if (indicator) {
                    indicator.textContent = "+";
                }
            }
        });
    });

    if (!searchInput || notes.length === 0) {
        return;
    }

    searchInput.addEventListener("input", (event) => {
        const query = event.target.value.trim().toLowerCase();
        notes.forEach((note) => {
            const haystack = note.getAttribute("data-search") || "";
            note.style.display = haystack.includes(query) ? "" : "none";
        });
    });
})();
