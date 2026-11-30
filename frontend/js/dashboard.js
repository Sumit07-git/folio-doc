requireAuth();

const $ = (id) => document.getElementById(id);

$("who").textContent = localStorage.getItem("name") || "";

$("hello").textContent =
  "Welcome, " +
  ((localStorage.getItem("name") || "").split(" ")[0] || "there");

$("logout").onclick = (e) => {
  e.preventDefault();
  logout();
};

let timer;

async function load() {
  const docs = await (await api("/documents")).json();

  $("list").innerHTML = docs.length
    ? docs
        .map(
          (d) => `
            <div class="row">
              <div class="name">
                ${
                  d.status === "ready"
                    ? `<a href="/chat.html?id=${d.id}">${esc(d.name)}</a>`
                    : `<strong>${esc(d.name)}</strong>`
                }
                <small>
                  ${
                    d.status === "ready"
                      ? `${d.pages} pages, ${d.chunks} passages indexed`
                      : d.status === "failed"
                        ? "Could not read this file. Check the server log, or try another copy."
                        : "Indexing… scanned pages take longer"
                  }
                </small>
              </div>

              <span class="pill ${d.status}">
                ${
                  d.status === "ready"
                    ? "Ready"
                    : d.status === "failed"
                      ? "Failed"
                      : "Processing"
                }
              </span>

              ${
                d.status === "ready"
                  ? `<a class="btn" href="/chat.html?id=${d.id}">Ask questions</a>`
                  : ""
              }

              <button class="btn danger" data-del="${d.id}">
                Delete
              </button>
            </div>
          `
        )
        .join("")
    : `<div class="empty">No documents yet. Upload one above to get started.</div>`;

  const n = (f) => docs.filter(f).length;

  $("kpis").innerHTML = [
    ["Documents", docs.length],
    ["Ready to ask", n((d) => d.status === "ready")],
    [
      "Pages indexed",
      docs.reduce((a, d) => a + (d.pages || 0), 0),
    ],
  ]
    .map(
      ([l, v]) => `
        <div class="kpi">
          <b>${v}</b>
          <span>${l}</span>
        </div>
      `
    )
    .join("");

  clearTimeout(timer);

  if (docs.some((d) => d.status === "processing")) {
    timer = setTimeout(load, 2500);
  }
}

$("list").onclick = async (e) => {
  const id = e.target.dataset.del;

  if (id && confirm("Delete this document and its index?")) {
    await api("/documents/" + id, {
      method: "DELETE",
    });

    load();
  }
};

async function upload(file) {
  if (!file) return;

  $("err").textContent = "";

  const fd = new FormData();
  fd.append("file", file);

  try {
    await api("/documents/upload", {
      method: "POST",
      body: fd,
    });

    load();
  } catch (err) {
    $("err").textContent = err.message;
  }
}

const drop = $("drop");

drop.onclick = () => $("file").click();

drop.onkeydown = (e) => {
  if (e.key === "Enter" || e.key === " ") {
    $("file").click();
  }
};

$("file").onchange = (e) => {
  upload(e.target.files[0]);
  e.target.value = "";
};

drop.ondragover = (e) => {
  e.preventDefault();
  drop.classList.add("over");
};

drop.ondragleave = () => {
  drop.classList.remove("over");
};

drop.ondrop = (e) => {
  e.preventDefault();
  drop.classList.remove("over");
  upload(e.dataTransfer.files[0]);
};

load();
