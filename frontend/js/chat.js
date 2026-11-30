requireAuth();

const $ = (id) => document.getElementById(id);
const docId = new URLSearchParams(location.search).get("id");

if (!docId) location.href = "/dashboard.html";

const md = (t) => DOMPurify.sanitize(marked.parse(t));
const SUGGEST = $("suggest").outerHTML;

const sourcesHtml = (src) =>
  src?.length
    ? `<details class="src"><summary>${src.length} sources</summary>` +
      src
        .map((s) => `<div><b>Page ${s.page}</b>: ${esc(s.text)}…</div>`)
        .join("") +
      "</details>"
    : "";

function add(cls, html) {
  const el = document.createElement("div");
  el.className = "msg " + cls;
  el.innerHTML = html;

  $("log").appendChild(el);
  $("msgs").scrollTop = $("msgs").scrollHeight;

  return el;
}

async function init() {
  try {
    const d = await (await api("/documents/" + docId)).json();

    $("title").textContent = d.name;
    document.title = d.name + " | Folio";

    if (d.status !== "ready") {
      $("q").disabled = $("send").disabled = true;
      $("q").placeholder = "This document is not ready yet.";
    }

    const history = await (
      await api(`/documents/${docId}/messages`)
    ).json();

    if (history.length) $("suggest")?.remove();

    history.forEach((m) =>
      m.role === "user"
        ? add("user", esc(m.content))
        : add("bot", md(m.content) + sourcesHtml(m.sources))
    );
  } catch {
    location.href = "/dashboard.html";
  }
}

async function ask(question) {
  $("suggest")?.remove();
  add("user", esc(question));

  const bot = add("bot", '<span class="dots"></span>');
  $("send").disabled = true;

  let text = "";

  try {
    const res = await api("/chat", {
      method: "POST",
      body: {
        doc_id: docId,
        question,
      },
    });

    const reader = res.body.getReader();
    const dec = new TextDecoder();

    let buf = "";

    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      buf += dec.decode(value, { stream: true });

      const lines = buf.split("\n");
      buf = lines.pop();

      for (const line of lines.filter(Boolean)) {
        const m = JSON.parse(line);

        if (m.t) {
          text += m.t;
          bot.innerHTML = md(text);
        }

        if (m.error) {
          bot.innerHTML += `<p class="err">${esc(m.error)}</p>`;
        }

        if (m.sources) {
          bot.insertAdjacentHTML("beforeend", sourcesHtml(m.sources));
        }

        $("msgs").scrollTop = $("msgs").scrollHeight;
      }
    }
  } catch (err) {
    bot.innerHTML = `<span class="err">${esc(err.message)}</span>`;
  }

  $("send").disabled = false;
  $("q").focus();
}

$("clear").onclick = async () => {
  if (!confirm("Delete the saved chat for this document?")) return;

  await api(`/documents/${docId}/messages`, {
    method: "DELETE",
  });

  $("log").innerHTML = SUGGEST;
};

$("form").onsubmit = (e) => {
  e.preventDefault();

  const q = $("q").value.trim();

  if (q) {
    $("q").value = "";
    ask(q);
  }
};

$("log").onclick = (e) => {
  if (e.target.closest("#suggest") && e.target.tagName === "BUTTON") {
    ask(e.target.textContent);
  }
};

init();
