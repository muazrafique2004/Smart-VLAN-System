const button = document.getElementById("menu-button");
const menu = document.getElementById("menu");

button.addEventListener("click", () => {
    const isOpen = menu.classList.toggle("open");
    button.setAttribute("aria-expanded", isOpen);
});