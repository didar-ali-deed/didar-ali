const roleTyping = document.querySelector("#role-typing");

const sections = document.querySelectorAll("main section[id]");
const navigationLinks = document.querySelectorAll('.site-header .nav-link[href^="#"]');
if ("IntersectionObserver" in window && sections.length && navigationLinks.length) {
  const sectionObserver = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      navigationLinks.forEach((link) => {
        if (link.getAttribute("href") === `#${entry.target.id}`) {
          link.setAttribute("aria-current", "location");
        } else {
          link.removeAttribute("aria-current");
        }
      });
    }
  }, { rootMargin: "-20% 0px -65% 0px" });
  sections.forEach((section) => sectionObserver.observe(section));
}

document.querySelectorAll(".mobile-nav-panel a").forEach((link) => {
  link.addEventListener("click", () => { link.closest("details")?.removeAttribute("open"); });
});

document.body.addEventListener("htmx:beforeSwap", (event) => {
  if (event.detail.xhr.status === 429 && event.detail.target.id === "contact-status") {
    event.detail.shouldSwap = true;
    event.detail.isError = false;
  }
});

if (roleTyping && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const roles = roleTyping.textContent.split(/\s*·\s*/).filter(Boolean);
  roleTyping.textContent = "";
  roleTyping.classList.add("typing-active");
  let roleIndex = 0;
  let position = 0;
  let deleting = false;

  function animateRole() {
    const role = roles[roleIndex];
    if (!deleting) {
      position += 1;
      roleTyping.textContent = role.slice(0, position);
      if (position === role.length) {
        deleting = true;
        window.setTimeout(animateRole, 1300);
        return;
      }
      window.setTimeout(animateRole, 55);
      return;
    }

    position -= 1;
    roleTyping.textContent = role.slice(0, position);
    if (position === 0) {
      deleting = false;
      roleIndex = (roleIndex + 1) % roles.length;
      window.setTimeout(animateRole, 280);
      return;
    }
    window.setTimeout(animateRole, 28);
  }

  window.setTimeout(animateRole, 350);
}

const form = document.querySelector("#sentiment-form");

if (form) {
  const input = document.querySelector("#demo-text");
  const submit = document.querySelector("#sentiment-submit");
  const status = document.querySelector("#demo-loading");
  const title = document.querySelector("#demo-output h3");
  const message = document.querySelector("#demo-result-message");
  let classifierPromise;

  document.querySelectorAll(".demo-prompt-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      input.value = btn.dataset.prompt || "";
      input.focus();
    });
  });

  function getClassifier() {
    if (!classifierPromise) {
    classifierPromise = import("/static/vendors/transformers/transformers.min.js")
        .then(({ pipeline, env }) => {
          env.backends.onnx.wasm.wasmPaths = "/static/vendors/transformers/";
          return pipeline(
          "text-classification",
          "JustMon1kAa/bert-tiny-sst2-homework",
          { dtype: "fp32", revision: "811252bebec91ba0cfe35f4aaaf5a74becef06b0" },
        );
      });
    }
    return classifierPromise;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    submit.disabled = true;
    form.setAttribute("aria-busy", "true");
    status.classList.add("is-visible");
    status.textContent = "Downloading the demo model (~18 MB, first use only)…";
    title.textContent = "Analyzing your text…";
    message.textContent = "The model runs locally in your browser; your text is not sent to a server.";

    try {
      const classifier = await getClassifier();
      status.textContent = "Classifying text…";
      const [prediction] = await classifier(text.slice(0, 2000), { truncation: true });
      title.textContent = prediction.label === "POSITIVE" ? "Positive sentiment" : "Negative sentiment";
      message.textContent = `Confidence: ${(prediction.score * 100).toFixed(1)}%`;
      status.textContent = "Analysis complete.";
    } catch (error) {
      console.error("Sentiment demo failed to load or run.", error);
      title.textContent = "Demo unavailable";
      message.textContent = "The model could not load. Please check your connection and try again.";
      status.textContent = "Model loading failed.";
      classifierPromise = undefined;
    } finally {
      submit.disabled = false;
      form.removeAttribute("aria-busy");
    }
  });
}
