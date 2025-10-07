// ===== COMPARE =====
document.getElementById("btn-compare").addEventListener("click", async () => {
  const ref = document.getElementById("cmp-ref").files[0];
  const act = document.getElementById("cmp-act").files[0];
  const tbody = document.getElementById("cmp-table");

  if (!ref || !act) {
    tbody.innerHTML = `<tr><td colspan="2" class="text-center text-muted">Upload both PDFs.</td></tr>`;
    return;
  }

  try {
    tbody.innerHTML = `<tr><td colspan="2" class="text-center">Comparing…</td></tr>`;

    const fd = new FormData();
    fd.append("reference", ref);
    fd.append("actual", act);

    // important: send credentials so Flask session cookie is included
    const res = await fetch("/compare", {
      method: "POST",
      body: fd,
      credentials: "same-origin" // <-- sends cookie for same-origin requests
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `HTTP ${res.status}`);
    }

    const json = await res.json();
    const rows = json.rows || [];

    if (!rows.length) {
      tbody.innerHTML = `<tr><td colspan="2" class="text-center text-muted">No differences found.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows
      .map((r) => {
        // be tolerant of different key names from LLM output
        const page = r.Page ?? r.page ?? r.page_num ?? r.page_no ?? "";
        const chg =
          r.Changes ??
          r.changes ??
          r.change ??
          r.diff ??
          (typeof r === "string" ? r : JSON.stringify(r));
        return `<tr><td>${page}</td><td>${chg}</td></tr>`;
      })
      .join("");
  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="2" class="text-center text-danger">Error: ${e.message || e}</td></tr>`;
  }
});
