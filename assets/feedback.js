const form = document.getElementById("feedback-form");

async function loadFeedbackEndpoint() {
  try {
    const response = await fetch("inventory.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    return data.feedbackEndpoint || null;
  } catch (error) {
    console.error("Failed to load the feedback endpoint:", error);
    return null;
  }
}

if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitButton = form.querySelector("button[type='submit']");
    const status = document.getElementById("feedback-status");
    const formData = new FormData(form);
    const payload = { message: String(formData.get("message") || "").trim() };
    const email = String(formData.get("email") || "").trim();
    if (email) payload.email = email;

    submitButton.disabled = true;
    status.textContent = "Submitting...";

    try {
      const endpoint = await loadFeedbackEndpoint();
      if (!endpoint) throw new Error("Comments endpoint is unavailable.");

      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        throw new Error(await response.text() || `HTTP ${response.status}`);
      }

      form.reset();
      status.textContent = "Comment submitted. Thank you.";
    } catch (error) {
      status.textContent = error.message || "The comment could not be submitted. Please try again.";
      console.error("Feedback submission failed:", error);
    } finally {
      submitButton.disabled = false;
    }
  });
}
