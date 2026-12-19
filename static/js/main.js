/*
 * main.js - all the browser-side behaviour for Startup Job Matcher.
 *
 *  - showToast(): pop-up notifications (also used for Flask flash messages)
 *  - Upload form: PDF/size validation, show file name, loading spinner
 *  - initResultsPage(): add/remove skills, call /rematch, sort cards
 *  - initEmailPage(): copy to clipboard + build the mailto: link
 */

const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5 MB, same limit as the server

/* ------------------------------------------------------------------ toasts */

/** Show a Bootstrap toast. type = success | danger | warning | info | primary */
function showToast(message, type = "primary") {
  const area = document.getElementById("toastArea");
  const toast = document.createElement("div");
  toast.className = `toast align-items-center text-bg-${type} border-0`;
  toast.setAttribute("role", "alert");

  const wrap = document.createElement("div");
  wrap.className = "d-flex";
  const body = document.createElement("div");
  body.className = "toast-body";
  body.textContent = message; // textContent = never interpreted as HTML
  const close = document.createElement("button");
  close.type = "button";
  close.className = "btn-close btn-close-white me-2 m-auto";
  close.setAttribute("data-bs-dismiss", "toast");
  close.setAttribute("aria-label", "Close");

  wrap.append(body, close);
  toast.append(wrap);
  area.append(toast);
  new bootstrap.Toast(toast, { delay: 4000 }).show();
  toast.addEventListener("hidden.bs.toast", () => toast.remove());
}

// Show any toasts that Flask rendered into the page (flashed messages).
document.querySelectorAll(".toast[data-autoshow]").forEach((el) => {
  new bootstrap.Toast(el, { delay: 5000 }).show();
});

/* ------------------------------------------------------------- upload form */

(function setUpUploadForm() {
  const form = document.getElementById("uploadForm");
  if (!form) return; // not on the home page

  const fileInput = document.getElementById("resume");
  const fileName = document.getElementById("fileName");
  const fileError = document.getElementById("fileError");
  const dropZone = document.getElementById("dropZone");

  /** Returns an error message, or "" if the chosen file is OK. */
  function checkFile() {
    const file = fileInput.files[0];
    if (!file) return "Please choose your resume PDF.";
    const isPdf = file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
    if (!isPdf) return "Only PDF files are accepted.";
    if (file.size > MAX_FILE_SIZE) return "That file is larger than 5 MB.";
    return "";
  }

  function showFileState() {
    const file = fileInput.files[0];
    const error = checkFile();
    fileName.textContent = file
      ? `${file.name} (${(file.size / 1024).toFixed(0)} KB)`
      : "Click to choose a PDF";
    fileError.textContent = file ? error : "";
    dropZone.classList.toggle("has-file", Boolean(file) && !error);
    dropZone.classList.toggle("has-error", Boolean(file) && Boolean(error));
  }

  fileInput.addEventListener("change", showFileState);

  // Drag and drop onto the drop zone.
  ["dragenter", "dragover"].forEach((evt) =>
    dropZone.addEventListener(evt, (e) => { e.preventDefault(); dropZone.classList.add("dragging"); }));
  ["dragleave", "drop"].forEach((evt) =>
    dropZone.addEventListener(evt, (e) => { e.preventDefault(); dropZone.classList.remove("dragging"); }));
  dropZone.addEventListener("drop", (e) => {
    if (e.dataTransfer.files.length) {
      fileInput.files = e.dataTransfer.files;
      showFileState();
    }
  });

  form.addEventListener("submit", (e) => {
    const fileProblem = checkFile();
    fileError.textContent = fileProblem;
    form.classList.add("was-validated"); // turns on Bootstrap's red/green styles

    if (fileProblem || !form.checkValidity()) {
      e.preventDefault(); // stop the upload
      showToast(fileProblem || "Please fill in all the fields.", "danger");
      return;
    }
    // Valid: show the spinner while the server works. The form still submits.
    document.getElementById("loadingOverlay").classList.remove("d-none");
    document.getElementById("submitSpinner").classList.remove("d-none");
    document.getElementById("submitText").textContent = "Processing…";
    document.getElementById("submitBtn").disabled = true;
  });

  // If the user presses Back after submitting, the browser may restore the
  // page from cache with the spinner still showing: hide it again.
  window.addEventListener("pageshow", () => {
    document.getElementById("loadingOverlay").classList.add("d-none");
    document.getElementById("submitSpinner").classList.add("d-none");
    document.getElementById("submitText").textContent = "Find my matches";
    document.getElementById("submitBtn").disabled = false;
  });
})();

/* ------------------------------------------------------------ results page */

function initResultsPage(initialSkills, rematchUrl) {
  let skills = [...initialSkills];
  const list = document.getElementById("skillList");
  const cards = document.getElementById("jobCards");
  const sortSelect = document.getElementById("sortSelect");
  const spinner = document.getElementById("rematchSpinner");
  const input = document.getElementById("newSkill");

  /** Draw one badge per skill, each with a remove (×) button. */
  function renderSkills() {
    list.replaceChildren();
    if (skills.length === 0) {
      const empty = document.createElement("span");
      empty.className = "text-muted small";
      empty.textContent = "No skills yet. Add a few below.";
      list.append(empty);
      return;
    }
    skills.forEach((skill) => {
      const badge = document.createElement("span");
      badge.className = "badge skill-badge text-bg-primary me-1 mb-1";
      badge.textContent = skill;
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "btn-close btn-close-white ms-1";
      remove.setAttribute("aria-label", `Remove ${skill}`);
      remove.addEventListener("click", () => {
        updateSkills(skills.filter((s) => s !== skill), `Removed ${skill}`);
      });
      badge.append(remove);
      list.append(badge);
    });
  }

  /** Sort the cards already on the page, using their data-* attributes. */
  function sortCards() {
    const items = [...cards.querySelectorAll(".job-col")];
    const byScore = (a, b) => b.dataset.score - a.dataset.score;
    const byDate = (a, b) => b.dataset.date.localeCompare(a.dataset.date); // ISO dates sort as text
    items.sort((a, b) =>
      sortSelect.value === "date" ? byDate(a, b) || byScore(a, b) : byScore(a, b) || byDate(a, b));
    items.forEach((el) => cards.append(el)); // re-appending moves them into the new order
  }

  /** Send the new skill list to the server and swap in the new cards. */
  async function updateSkills(newSkills, successMessage) {
    const previous = skills;
    skills = newSkills;
    renderSkills();
    spinner.classList.remove("d-none");
    try {
      const response = await fetch(rematchUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ skills }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Something went wrong.");

      skills = data.skills; // the server may tidy names, e.g. "js" -> "JavaScript"
      renderSkills();
      cards.innerHTML = data.html; // trusted HTML rendered by our own Jinja template
      document.getElementById("matchCount").textContent = data.count;
      sortCards();
      showToast(`${successMessage}. ${data.count} matches found.`, "success");
    } catch (err) {
      skills = previous; // undo the change on failure
      renderSkills();
      showToast(err.message, "danger");
    } finally {
      spinner.classList.add("d-none");
    }
  }

  document.getElementById("addSkillForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const value = input.value.trim();
    if (!value) return;
    if (skills.some((s) => s.toLowerCase() === value.toLowerCase())) {
      showToast(`${value} is already in your list.`, "warning");
      return;
    }
    input.value = "";
    updateSkills([...skills, value], `Added ${value}`);
  });

  sortSelect.addEventListener("change", sortCards);
  renderSkills();
}

/* -------------------------------------------------------------- email page */

function initEmailPage() {
  const to = document.getElementById("emailTo");
  const subject = document.getElementById("emailSubject");
  const body = document.getElementById("emailBody");

  document.getElementById("copyBtn").addEventListener("click", async () => {
    const text = `Subject: ${subject.value}\n\n${body.value}`;
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // Older browsers / non-HTTPS pages: fall back to selecting a hidden textarea.
      const temp = document.createElement("textarea");
      temp.value = text;
      document.body.append(temp);
      temp.select();
      document.execCommand("copy");
      temp.remove();
    }
    showToast("Email copied to clipboard.", "success");
  });

  // Build the mailto: link when clicked, so it always uses the EDITED text.
  // encodeURIComponent turns spaces, newlines, & and ? into safe %XX codes.
  document.getElementById("mailtoBtn").addEventListener("click", (e) => {
    e.preventDefault();
    // The address itself is left as-is (encoding "@" confuses some mail apps).
    const url = `mailto:${to.value}`
      + `?subject=${encodeURIComponent(subject.value)}`
      + `&body=${encodeURIComponent(body.value)}`;
    window.location.href = url;
  });
}
