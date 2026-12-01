const pipelineContent = {
  agricultura: {
    title: "23 archivos agrícolas anuales",
    description: "La rutina solicita cada año del DGSIAP, conserva el CSV original y omite automáticamente los años ya descargados.",
    flow: ["consultar", "validar", "guardar raw", "normalizar"],
    code: "descargar_datos_agricolas(anios=range(2003, 2026))",
  },
  geografia: {
    title: "26,054 puntos dentro de zonas agrícolas",
    description: "Las series de Uso del Suelo y Vegetación de INEGI delimitan el territorio agrícola histórico. Los puntos se muestrean con separación mínima y reciben una celda NASA.",
    flow: ["descargar cartas", "filtrar agricultura", "muestrear puntos", "asignar celda"],
    code: "preparar_zonas_agricolas_inegi(distancia_minima_m=9_000)",
  },
  clima: {
    title: "634 solicitudes espaciales reutilizables",
    description: "Los puntos que caen en la misma cuadrícula meteorológica comparten consulta. Cada JSON completo actúa como caché y permite reanudar después de una desconexión.",
    flow: ["agrupar celdas", "consultar API", "reintentar", "agregar por mes"],
    code: "descargar_clima_nasa_celdas_mensual(inicio=2002, fin=2025)",
  },
  suelo: {
    title: "Suelo descrito bajo cobertura agrícola",
    description: "INEGI aporta la edafología y MapBiomas define máscaras anuales de cultivos y pastizales. La integración conserva el grupo dominante y la composición porcentual.",
    flow: ["descargar", "extraer", "recortar máscara", "resumir municipio"],
    code: "integrar_edafologia_mapbiomas(anios=range(2003, 2026))",
  },
};

const motionGallery = {
  anual: {
    src: "../figures/cultivos_anual_2003_2025.gif",
    alt: "Animación del cultivo predominante por municipio y año",
    caption: "El cultivo con mayor superficie cosechada en cada municipio cambia a través de los años.",
  },
  ciclos: {
    src: "../figures/cultivos_ciclos_2003_2025.gif",
    alt: "Animación de cultivos predominantes por ciclo agrícola",
    caption: "Otoño–Invierno, Primavera–Verano y Perennes dibujan geografías productivas distintas.",
  },
  clima: {
    src: "../figures/clima_mensual_mexico_2003_2025.gif",
    alt: "Animación mensual de temperatura y precipitación en México",
    caption: "La temperatura y la precipitación mensual muestran la estacionalidad y la heterogeneidad climática nacional.",
  },
};

const evidenceGallery = {
  temperatura: {
    src: "../figures/eda_inicial_box_temperatura_mensual.png",
    alt: "Distribución mensual de temperatura en municipios agrícolas",
    caption: "La estacionalidad térmica se observa sin repetir el clima por cada cultivo registrado.",
  },
  precipitacion: {
    src: "../figures/eda_inicial_box_precipitacion_mensual.png",
    alt: "Distribución mensual de precipitación en municipios agrícolas",
    caption: "La temporada de lluvias se concentra entre junio y septiembre, con una dispersión territorial amplia.",
  },
  suelo: {
    src: "../figures/eda_inicial_barras_suelo_dominante.png",
    alt: "Distribución de grupos de suelo dominantes en las zonas agrícolas",
    caption: "Los grupos dominantes resumen el territorio; no reemplazan la composición porcentual conservada en el dataset.",
  },
  composicion: {
    src: "../figures/eda_inicial_heatmap_composicion_suelo.png",
    alt: "Composición de grupos de suelo según máscara agrícola",
    caption: "Las máscaras anual, perenne y de pastizal presentan mezclas edafológicas distintas.",
  },
};

const menuButton = document.querySelector(".menu-toggle");
const navigation = document.querySelector(".site-nav");

menuButton?.addEventListener("click", () => {
  const expanded = menuButton.getAttribute("aria-expanded") === "true";
  menuButton.setAttribute("aria-expanded", String(!expanded));
  navigation.classList.toggle("is-open", !expanded);
});

navigation?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => {
    navigation.classList.remove("is-open");
    menuButton?.setAttribute("aria-expanded", "false");
  });
});

const progressBar = document.querySelector(".reading-progress span");
const updateProgress = () => {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const progress = scrollable > 0 ? (window.scrollY / scrollable) * 100 : 0;
  if (progressBar) progressBar.style.width = `${Math.min(progress, 100)}%`;
};
window.addEventListener("scroll", updateProgress, { passive: true });
updateProgress();

const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add("is-visible");
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.12, rootMargin: "0px 0px -40px" });

document.querySelectorAll(".reveal").forEach((element) => {
  const delay = element.dataset.delay;
  if (delay) element.style.setProperty("--delay", `${delay}ms`);
  revealObserver.observe(element);
});

const sectionObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    document.querySelectorAll(".site-nav a").forEach((link) => {
      link.classList.toggle("is-active", link.getAttribute("href") === `#${entry.target.id}`);
    });
  });
}, { threshold: 0.35 });

document.querySelectorAll("main section[id]").forEach((section) => sectionObserver.observe(section));

document.querySelectorAll(".pipeline-step").forEach((button) => {
  button.addEventListener("click", () => {
    const key = button.dataset.pipeline;
    const content = pipelineContent[key];
    if (!content) return;
    document.querySelectorAll(".pipeline-step").forEach((item) => {
      const active = item === button;
      item.classList.toggle("is-active", active);
      item.setAttribute("aria-selected", String(active));
    });
    document.querySelector("#pipeline-title").textContent = content.title;
    document.querySelector("#pipeline-description").textContent = content.description;
    document.querySelector("#pipeline-code").textContent = content.code;
    const flow = document.querySelector("#pipeline-flow");
    flow.replaceChildren();
    content.flow.forEach((step, index) => {
      const label = document.createElement("span");
      label.textContent = step;
      flow.append(label);
      if (index < content.flow.length - 1) flow.append(document.createElement("i"));
    });
  });
});

function setupGallery(buttonSelector, data, imageSelector, captionSelector) {
  document.querySelectorAll(buttonSelector).forEach((button) => {
    button.addEventListener("click", () => {
      const key = button.dataset.gallery || button.dataset.evidence;
      const item = data[key];
      if (!item) return;
      document.querySelectorAll(buttonSelector).forEach((candidate) => {
        const active = candidate === button;
        candidate.classList.toggle("is-active", active);
        candidate.setAttribute("aria-selected", String(active));
      });
      const image = document.querySelector(imageSelector);
      image.classList.add("is-switching");
      window.setTimeout(() => {
        image.src = item.src;
        image.alt = item.alt;
        document.querySelector(captionSelector).textContent = item.caption;
        image.classList.remove("is-switching");
      }, 120);
    });
  });
}

setupGallery(".gallery-tabs button", motionGallery, "#motion-image", "#motion-caption");
setupGallery(".evidence-tabs button", evidenceGallery, "#evidence-image", "#evidence-caption");

const lightbox = document.querySelector("#lightbox");
const lightboxImage = lightbox?.querySelector("img");
const lightboxCaption = lightbox?.querySelector("p");

document.querySelectorAll("figure img").forEach((image) => {
  if (image.closest(".hero-map") || image.closest(".motion-stage")) return;
  image.addEventListener("click", () => {
    if (!lightbox || !lightboxImage || !lightboxCaption) return;
    lightboxImage.src = image.src;
    lightboxImage.alt = image.alt;
    lightboxCaption.textContent = image.closest("figure")?.querySelector("figcaption")?.textContent || image.alt;
    lightbox.showModal();
  });
});

lightbox?.querySelector(".lightbox-close")?.addEventListener("click", () => lightbox.close());
lightbox?.addEventListener("click", (event) => {
  if (event.target === lightbox) lightbox.close();
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && lightbox?.open) lightbox.close();
});
