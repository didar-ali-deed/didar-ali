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

function bindSectionIndicator() {
  if (!document.body.classList.contains("home-page") || !("IntersectionObserver" in window)) return;

  const links = [...document.querySelectorAll(".desktop-nav .nav-link, .mobile-nav-panel .nav-link")];
  const sections = [...document.querySelectorAll(".portfolio-page > section[id]")];
  if (!links.length || !sections.length) return;

  const observer = new IntersectionObserver((entries) => {
    const visible = entries
      .filter((entry) => entry.isIntersecting)
      .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
    if (!visible) return;

    links.forEach((link) => {
      if (link.getAttribute("href") === `#${visible.target.id}`) {
        link.setAttribute("aria-current", "location");
      } else if (link.getAttribute("aria-current") === "location") {
        link.removeAttribute("aria-current");
      }
    });
  }, { rootMargin: "-18% 0px -68% 0px", threshold: [0, .2, .5, .8] });

  sections.forEach((section) => observer.observe(section));
}

bindSectionIndicator();
