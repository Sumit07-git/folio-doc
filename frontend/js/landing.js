const nav = document.getElementById("nav");

addEventListener(
  "scroll",
  () => nav.classList.toggle("s", scrollY > 20),
  { passive: true }
);

const io = new IntersectionObserver(
  (es) =>
    es.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add("in");
        io.unobserve(e.target);
      }
    }),
  { threshold: 0.15 }
);

document.querySelectorAll(".rv").forEach((el) => io.observe(el));

const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

const typed = document.getElementById("typed");
const cite = document.getElementById("cite");

const text =
  "Either party can end the agreement with 60 days' written notice.";

if (reduce) {
  typed.textContent = text;
  typed.classList.remove("cur");
  cite.classList.add("on");
} else {
  setTimeout(() => {
    let i = 0;

    const t = setInterval(() => {
      typed.textContent = text.slice(0, ++i);

      if (i >= text.length) {
        clearInterval(t);
        typed.classList.remove("cur");
        cite.classList.add("on");
      }
    }, 30);
  }, 800);
}

const st = document.getElementById("state");

st.innerHTML = st.textContent
  .split(" ")
  .map((w) => `<span>${w}</span>`)
  .join(" ");

const words = [...st.children];

function paint() {
  const r = st.getBoundingClientRect();
  const vh = innerHeight;

  const p = Math.min(
    1,
    Math.max(0, (vh * 0.85 - r.top) / (vh * 0.55 + r.height * 0.5))
  );

  words.forEach((w, i) => {
    w.classList.toggle("on", i / words.length < p);
  });
}

addEventListener("scroll", paint, { passive: true });

paint();
