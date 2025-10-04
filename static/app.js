// =========================
// GLOBAL CONFIG
// =========================
const API_BASE = ""; // same origin (FastAPI serves frontend)
let accessToken = null;

// =========================
// AUTH
// =========================
document.getElementById("btn-login")?.addEventListener("click", async () => {
  const username = document.getElementById("login-username").value.trim();
  const password = document.getElementById("login-password").value;

  const fd = new FormData();
  fd.append("username", username);
  fd.append("password", password);

  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      body: fd,
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.detail || "Login failed");

    accessToken = json.access_token;
    document.getElementById("auth-status").textContent = `Logged in as ${username}`;
    document.getElementById("auth-section").style.display = "none";
    document.getElementById("portal-section").style.display = "block";
    document.getElementById("user-label").textContent = username;
    document.getElementById("logout-box").style.display = "flex";
  } catch (e) {
    alert("Login failed: " + e.message);
  }
});

document.getElementById("btn-signup")?.addEventListener("click", async () => {
  const username = document.getElementById("signup-username").value.trim();
  const email = document.getElementById("signup-email").value.trim();
  const password = document.getElementById("signup-password").value;

  const fd = new FormData();
  fd.append("username", username);
  fd.append("email", email);
  fd.append("password", password);

  try {
    const res = await fetch(`${API_BASE}/auth/signup`, {
      method: "POST",
      body: fd,
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.detail || "Signup failed");

    alert("Signup successful, now login!");
  } catch (e) {
    alert("Signup failed: " + e.message);
  }
});

document.getElementById("btn-logout")?.addEventListener("click", () => {
  accessToken = null;
  document.getElementById("auth-section").style.display = "block";
  document.getElementById("portal-section").style.display = "none";
  document.getElementById("logout-box").style.display = "none";
  document.getElementById("auth-status").textContent = "Not logged in";
});

// =========================
// ANALYZE
// =========================
document.getElementById("btn-analyze")?.addEventListener("click", async () => {
  const file = document.getElementById("an-file").files[0];
  const out = document.getElementById("an-json");

  if (!file) {
    out.textContent = "Please upload a PDF.";
    return;
  }

  const fd = new FormData();
  fd.append("file", file);

  try {
    const res = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}` },
      body: fd,
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.detail || "Analysis failed");

    out.textContent = JSON.stringify(json, null, 2);
  } catch (e) {
    out.textContent = "Error: " + e.message;
  }
});

// =========================
// COMPARE
// =========================
document.getElementById("btn-compare")?.addEventListener("click", async () => {
  const ref = document.getElementById("cmp-ref").files[0];
  const act = document.getElementById("cmp-act").files[0];
  const tbody = document.getElementById("cmp-table");

  if (!ref || !act) {
    tbody.innerHTML = `<tr><td colspan="2" class="text-center text-muted">Upload both PDFs.</td></tr>`;
    return;
  }

  const fd = new FormData();
  fd.append("reference", ref);
  fd.append("actual", act);

  try {
    tbody.innerHTML = `<tr><td colspan="2" class="text-center">Comparing…</td></tr>`;
    const res = await fetch(`${API_BASE}/compare`, {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}` },
      body: fd,
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.detail || "Compare failed");

    const rows = json.rows || [];
    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="2" class="text-center text-muted">No differences</td></tr>`;
      return;
    }
    tbody.innerHTML = rows
      .map((r, i) => {
        return `<tr><td>${r.page ?? i + 1}</td><td>${r.changes ?? "NO CHANGE"}</td></tr>`;
      })
      .join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="2" class="text-center text-danger">Error: ${e.message}</td></tr>`;
  }
});

// =========================
// CHAT
// =========================
let currentSession = null;

document.getElementById("btn-build")?.addEventListener("click", async () => {
  const files = document.getElementById("chat-files").files;
  const sessionId = document.getElementById("chat-session").value.trim();
  const meta = document.getElementById("chat-meta");

  if (!files.length) {
    meta.textContent = "Please upload at least one file.";
    return;
  }

  const fd = new FormData();
  [...files].forEach((f) => fd.append("files", f));
  if (sessionId) fd.append("session_id", sessionId);

  try {
    meta.textContent = "Building index…";
    const res = await fetch(`${API_BASE}/chat/index`, {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}` },
      body: fd,
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.detail || "Indexing failed");

    currentSession = json.session_id;
    meta.textContent = `Index built. Session = ${currentSession}`;
  } catch (e) {
    meta.textContent = "Error: " + e.message;
  }
});

document.getElementById("btn-ask")?.addEventListener("click", async () => {
  const q = document.getElementById("chat-q").value.trim();
  const ans = document.getElementById("chat-answer");

  if (!q) {
    ans.textContent = "Please enter a question.";
    return;
  }
  if (!currentSession) {
    ans.textContent = "Build an index first.";
    return;
  }

  const fd = new FormData();
  fd.append("question", q);
  fd.append("session_id", currentSession);

  try {
    ans.textContent = "Thinking…";
    const res = await fetch(`${API_BASE}/chat/query`, {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}` },
      body: fd,
    });
    const json = await res.json();
    if (!res.ok) throw new Error(json.detail || "Query failed");

    ans.textContent = json.answer || "No answer.";
  } catch (e) {
    ans.textContent = "Error: " + e.message;
  }
});
