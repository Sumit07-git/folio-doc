if (token()) {
  location.href = "/dashboard.html";
}

let mode = "login";

const $ = (id) => document.getElementById(id);

function setMode(m) {
  mode = m;

  $("t-login").classList.toggle("on", m === "login");
  $("t-signup").classList.toggle("on", m === "signup");

  $("name-wrap").hidden = m === "login";
  $("name").required = m === "signup";

  $("title").textContent =
    m === "login" ? "Welcome back" : "Create your account";

  $("go").textContent =
    m === "login" ? "Log in" : "Create account";

  $("err").textContent = "";
}

$("t-login").onclick = () => setMode("login");
$("t-signup").onclick = () => setMode("signup");

if (location.hash === "#signup") {
  setMode("signup");
}

$("form").onsubmit = async (e) => {
  e.preventDefault();

  $("go").disabled = true;

  try {
    const body = {
      email: $("email").value,
      password: $("password").value
    };

    if (mode === "signup") {
      body.name = $("name").value;
    }

    const res = await (
      await api("/auth/" + mode, {
        method: "POST",
        body
      })
    ).json();

    localStorage.setItem("token", res.token);
    localStorage.setItem("name", res.name);

    location.href = "/dashboard.html";
  } catch (err) {
    $("err").textContent = err.message;
  }

  $("go").disabled = false;
};