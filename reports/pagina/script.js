const evidence = {
  temperature: {
    src: "assets/images/temperatura_mensual.png",
    alt: "Distribución mensual de temperatura en municipios agrícolas",
    caption: "La temperatura muestra la estacionalidad y la diversidad de ambientes agrícolas del país.",
  },
  rain: {
    src: "assets/images/precipitacion_mensual.png",
    alt: "Distribución mensual de precipitación en municipios agrícolas",
    caption: "La mayor parte de la lluvia se concentra en verano, aunque la cantidad varía ampliamente entre territorios.",
  },
  soil: {
    src: "assets/images/suelos_dominantes.png",
    alt: "Distribución de los grupos de suelo dominantes en las zonas agrícolas",
    caption: "Los grupos dominantes resumen un mosaico edafológico diverso bajo las zonas agrícolas.",
  },
};

const menuButton = document.querySelector(".menu-button");
const navigation = document.querySelector("#navigation");

menuButton?.addEventListener("click", () => {
  const open = menuButton.getAttribute("aria-expanded") === "true";
  menuButton.setAttribute("aria-expanded", String(!open));
  navigation.classList.toggle("open", !open);
});

navigation?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => {
    navigation.classList.remove("open");
    menuButton?.setAttribute("aria-expanded", "false");
  });
});

const progressBar = document.querySelector(".progress span");
function updateProgress() {
  const height = document.documentElement.scrollHeight - window.innerHeight;
  const value = height > 0 ? Math.min((window.scrollY / height) * 100, 100) : 0;
  if (progressBar) progressBar.style.width = `${value}%`;
}
window.addEventListener("scroll", updateProgress, { passive: true });
updateProgress();

const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    entry.target.classList.add("visible");
    revealObserver.unobserve(entry.target);
  });
}, { threshold: .12, rootMargin: "0px 0px -35px" });

document.querySelectorAll(".reveal").forEach((element) => {
  if (element.dataset.delay) element.style.setProperty("--delay", `${element.dataset.delay}ms`);
  revealObserver.observe(element);
});

const sectionObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    navigation?.querySelectorAll("a").forEach((link) => {
      link.classList.toggle("active", link.getAttribute("href") === `#${entry.target.id}`);
    });
  });
}, { threshold: .35 });

document.querySelectorAll("main section[id]").forEach((section) => sectionObserver.observe(section));

document.querySelectorAll(".evidence-switch button").forEach((button) => {
  button.addEventListener("click", () => {
    const item = evidence[button.dataset.view];
    if (!item) return;
    document.querySelectorAll(".evidence-switch button").forEach((candidate) => {
      const active = candidate === button;
      candidate.classList.toggle("active", active);
      candidate.setAttribute("aria-selected", String(active));
    });
    const image = document.querySelector("#evidence-image");
    const caption = document.querySelector("#evidence-caption");
    image.classList.add("switching");
    window.setTimeout(() => {
      image.src = item.src;
      image.alt = item.alt;
      caption.textContent = item.caption;
      image.classList.remove("switching");
    }, 120);
  });
});

const dialog = document.querySelector("#image-dialog");
const dialogImage = dialog?.querySelector("img");
const dialogCaption = dialog?.querySelector("p");

document.querySelectorAll("figure img").forEach((image) => {
  if (image.closest(".hero-image") || image.closest(".turn-visual")) return;
  image.addEventListener("click", () => {
    if (!dialog || !dialogImage || !dialogCaption) return;
    dialogImage.src = image.src;
    dialogImage.alt = image.alt;
    dialogCaption.textContent = image.closest("figure")?.querySelector("figcaption")?.textContent || image.alt;
    dialog.showModal();
  });
});

dialog?.querySelector("button")?.addEventListener("click", () => dialog.close());
dialog?.addEventListener("click", (event) => {
  if (event.target === dialog) dialog.close();
});
