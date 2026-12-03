function bindDisclosureMenu(selector) {
  const menu = document.querySelector(selector);
  if (!menu) return;
  const summary = menu.querySelector("summary");

  menu.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      menu.removeAttribute("open");
    });
  });

  document.addEventListener("click", (event) => {
    if (menu.open && !menu.contains(event.target)) {
      menu.removeAttribute("open");
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.open) {
      menu.removeAttribute("open");
      summary?.focus();
    }
  });
}

bindDisclosureMenu(".mobile-nav");
bindDisclosureMenu(".resume-menu");
