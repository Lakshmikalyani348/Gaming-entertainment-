document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.querySelector(".nav-toggle");
    const links = document.querySelector(".nav-links");
    if (toggle && links) {
        toggle.addEventListener("click", () => links.classList.toggle("open"));
    }

    setTimeout(() => {
        document.querySelectorAll(".flash").forEach((el) => {
            el.style.opacity = "0";
            el.style.transition = "opacity 400ms";
        });
    }, 4000);
});
