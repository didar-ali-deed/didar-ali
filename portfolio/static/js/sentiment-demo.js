const roleTyping = document.querySelector("#role-typing");

if (roleTyping && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const roleText = roleTyping.textContent.trim();
  roleTyping.textContent = "";
  roleTyping.classList.add("typing-active");
  let position = 0;

  function typeNextCharacter() {
    position += 1;
    roleTyping.textContent = roleText.slice(0, position);
    if (position < roleText.length) {
      window.setTimeout(typeNextCharacter, 38);
    } else {
      roleTyping.classList.remove("typing-active");
    }
  }

  window.setTimeout(typeNextCharacter, 350);
}

const form = document.querySelector("#sentiment-form");

if (form) {
  const input = document.querySelector("#demo-text");
  const submit = document.querySelector("#sentiment-submit");
  const status = document.querySelector("#demo-loading");
  const title = document.querySelector("#demo-output h3");
  const message = document.querySelector("#demo-result-message");
  let classifierPromise;

  function getClassifier() {
    if (!classifierPromise) {
      classifierPromise = import("https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.7.2")
        .then(({ pipeline }) => pipeline(
          "text-classification",
          "Xenova/distilbert-base-uncased-finetuned-sst-2-english",
          { dtype: "q8" },
        ));
    }
    return classifierPromise;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    submit.disabled = true;
    status.classList.add("is-visible");
    status.textContent = "Loading the model (first use may take a moment)…";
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
    }
  });
}
