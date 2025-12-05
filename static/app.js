
// Utility to select by data-testid (stable for tests)
const byTestId = (id) => document.querySelector(`[data-testid="${id}"]`);

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Request failed: ${res.status} ${res.statusText} - ${text}`);
  }
  return res.json();
}

async function getVotes() {
  return fetchJSON("/api/votes");
}

async function sendVote(choice) {
  return fetchJSON("/api/vote", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ choice }),
  });
}

function setBusy(isBusy) {
  // Prevent double-click bursts while a request is in flight
  ["btn-thumbs", "btn-heart", "btn-lol", "btn-reset"].forEach((id) => {
    const el = byTestId(id);
    if (el) el.disabled = isBusy;
  });
}

function showError(message) {
  const status = byTestId("status");
  if (!status) return;
  status.textContent = message || "";
  status.dataset.visible = message ? "1" : "0";
}

function wireHandlers() {
  byTestId("btn-thumbs").addEventListener("click", async () => {
    try {
      setBusy(true);
      const votes = await sendVote("thumbs");
      render(votes);
      showError("");
    } catch (e) {
      console.error(e);
      showError("Failed to submit 👍 vote. Please try again.");
    } finally {
      setBusy(false);
    }
  });

  byTestId("btn-heart").addEventListener("click", async () => {
    try {
      setBusy(true);
      const votes = await sendVote("heart");
      render(votes);
      showError("");
    } catch (e) {
      console.error(e);
      showError("Failed to submit 😍 vote. Please try again.");
    } finally {
      setBusy(false);
    }
  });

  byTestId("btn-lol").addEventListener("click", async () => {
    try {
      setBusy(true);
      const votes = await sendVote("lol");
      render(votes);
      showError("");
    } catch (e) {
      console.error(e);
      showError("Failed to submit 😂 vote. Please try again.");
    } finally {
      setBusy(false);
    }
  });

  // Reset counts (useful for tests)
  const resetBtn = byTestId("btn-reset");
  if (resetBtn) {
    resetBtn.addEventListener("click", async () => {
      try {
        setBusy(true);
        const res = await fetchJSON("/api/reset", { method: "POST" });
        render(res);
        showError("");
      } catch (e) {
        console.error(e);
        showError("Failed to reset votes.");
      } finally {
        setBusy(false);
      }
    });
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  try {
    setBusy(true);
    // Optional: ping healthz first (useful when running tests right after server starts)
    await fetchJSON("/healthz").catch(() => {});
    render(await getVotes());
    wireHandlers();
    showError("");
  } catch (e) {
    console.error("Initialization failed:", e);
    showError("Failed to load votes. Check server status.");
  } finally {
    setBusy(false);
  }

  });

function render(votes) {
  byTestId("count-thumbs").textContent = String(votes.thumbs ?? 0);
  byTestId("count-heart").textContent  = String(votes.heart  ?? 0);
  byTestId("count-lol").textContent    = String(votes.lol    ?? 0);
}