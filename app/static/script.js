/**
 * static/script.js
 * ----------------
 * Handles all frontend interactions:
 *   - Health check on page load
 *   - POST /summarize on button click
 *   - Char counter, clear, copy-to-clipboard
 *   - Loading state, error toast
 */

// ── Element refs ───────────────────────────────────────────────────────────────
const dialogueInput  = document.getElementById("dialogue-input");
const summaryOutput  = document.getElementById("summary-output");
const emptyState     = document.getElementById("empty-state");
const btnSummarize   = document.getElementById("btn-summarize");
const btnClear       = document.getElementById("btn-clear");
const btnCopy        = document.getElementById("btn-copy");
const charCount      = document.getElementById("char-count");
const statusBadge    = document.getElementById("status-badge");
const badgeLabel     = statusBadge.querySelector(".badge-label");
const errorToast     = document.getElementById("error-toast");
const toastMsg       = document.getElementById("toast-msg");


// ── Health check on load ───────────────────────────────────────────────────────
async function checkHealth() {
  try {
    const res  = await fetch("/health");
    const data = await res.json();
    if (data.status === "ok") {
      statusBadge.classList.add("ready");
      badgeLabel.textContent = `ready · ${data.device}`;
    } else {
      setOffline();
    }
  } catch {
    setOffline();
  }
}

function setOffline() {
  statusBadge.classList.add("error");
  badgeLabel.textContent = "offline";
}

checkHealth();


// ── Char counter ───────────────────────────────────────────────────────────────
dialogueInput.addEventListener("input", () => {
  const len = dialogueInput.value.length;
  charCount.textContent = `${len.toLocaleString()} char${len !== 1 ? "s" : ""}`;
});


// ── Clear button ───────────────────────────────────────────────────────────────
btnClear.addEventListener("click", () => {
  dialogueInput.value = "";
  charCount.textContent = "0 chars";
  dialogueInput.focus();
  resetOutput();
});

function resetOutput() {
  summaryOutput.innerHTML = `
    <div class="empty-state" id="empty-state">
      <div class="empty-icon" aria-hidden="true">◈</div>
      <p>Your summary will appear here.</p>
    </div>`;
  btnCopy.disabled = true;
}


// ── Copy button ────────────────────────────────────────────────────────────────
btnCopy.addEventListener("click", async () => {
  const text = summaryOutput.querySelector(".summary-text")?.textContent?.trim();
  if (!text) return;

  try {
    await navigator.clipboard.writeText(text);
    const original = btnCopy.textContent;
    btnCopy.textContent = "copied!";
    setTimeout(() => { btnCopy.textContent = original; }, 1800);
  } catch {
    showToast("Clipboard access denied.");
  }
});


// ── Summarize ──────────────────────────────────────────────────────────────────
btnSummarize.addEventListener("click", summarize);

// Also trigger on Ctrl+Enter / Cmd+Enter inside the textarea
dialogueInput.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") summarize();
});

async function summarize() {
  const dialogue = dialogueInput.value.trim();

  if (!dialogue) {
    showToast("Please paste a dialogue first.");
    dialogueInput.focus();
    return;
  }

  if (dialogue.length < 10) {
    showToast("Dialogue is too short to summarize.");
    return;
  }

  setLoading(true);

  try {
    const res = await fetch("/summarize", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ dialogue }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    const data = await res.json();
    showSummary(data.summary);

  } catch (err) {
    showToast(err.message || "Something went wrong. Is the server running?");
  } finally {
    setLoading(false);
  }
}


// ── UI helpers ─────────────────────────────────────────────────────────────────
function setLoading(on) {
  btnSummarize.disabled = on;
  btnSummarize.classList.toggle("loading", on);

  if (on) {
    summaryOutput.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon" style="animation-duration:1.2s" aria-hidden="true">◈</div>
        <p>generating summary…</p>
      </div>`;
    btnCopy.disabled = true;
  }
}

function showSummary(text) {
  summaryOutput.innerHTML = `<p class="summary-text">${escapeHtml(text)}</p>`;
  btnCopy.disabled = false;
}

function showToast(message, duration = 3200) {
  toastMsg.textContent = message;
  errorToast.classList.add("show");
  setTimeout(() => errorToast.classList.remove("show"), duration);
}

function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}