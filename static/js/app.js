document.addEventListener("click", (event) => {
    const confirmText = event.target.dataset.confirm;
    if (confirmText && !window.confirm(confirmText)) {
        event.preventDefault();
    }

    const button = event.target.closest(".js-fill");
    if (!button) {
        return;
    }
    const target = button.dataset.target;
    Object.entries(button.dataset).forEach(([key, value]) => {
        if (key === "target") {
            return;
        }
        const input = document.getElementById(`${target}-${key}`);
        if (input) {
            input.value = value;
        }
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
});
