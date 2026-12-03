const themeToggle = document.querySelector("[data-theme-toggle]");

if (themeToggle && document.documentElement.dataset.theme === "system") {
  themeToggle.addEventListener("submit", () => {
    const prefersLight = window.matchMedia("(prefers-color-scheme: light)").matches;
    themeToggle.elements.theme.value = prefersLight ? "dark" : "light";
  });
}
