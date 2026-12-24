document.addEventListener("DOMContentLoaded", () => {
    const dateInput = document.querySelector('input[name="booking_date"]');
    if (!dateInput) return;
    const today = new Date().toISOString().slice(0, 10);
    dateInput.min = today;
    if (!dateInput.value) {
        dateInput.value = today;
    }
});
