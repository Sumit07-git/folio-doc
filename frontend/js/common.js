const API = "/api";

const token = () => localStorage.getItem("token");

async function api(path, opts = {}) {
  const headers = { ...(opts.headers || {}) };

  if (token()) {
    headers.Authorization = "Bearer " + token();
  }

  let body = opts.body;

  if (body && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }

  const res = await fetch(API + path, {
    ...opts,
    headers,
    body,
  });

  if (res.status === 401 && !location.pathname.includes("login")) {
    logout();
  }

  if (!res.ok) {
    const e = await res.json().catch(() => ({}));
    throw new Error(e.detail || "Something went wrong. Try again.");
  }

  return res;
}

function requireAuth() {
  if (!token()) {
    location.href = "/login.html";
  }
}

function logout() {
  localStorage.clear();
  location.href = "/login.html";
}

function esc(s) {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}
