/* El BOE en llano — «Cómo se ha hecho» (como.html): fuentes, método, límites,
   glosario y correcciones. No depende de la edición semanal. */

"use strict";

function pintarGlosario() {
  $("glosario-lista").replaceChildren(...Object.values(GLOSARIO)
    .sort((a, b) => a[0].localeCompare(b[0], "es"))
    .flatMap(([t, d]) => [el("dt", { texto: t }), el("dd", { texto: d })]));
}

function pintarEstadoFichas() {
  const n = estado.indice.num_normas;
  const ok = estado.indice.resumen.fichas_verificadas;
  $("estado-fichas").textContent = ok === 0
    ? `Ahora mismo las ${miles(n)} fichas están pendientes.`
    : `Ahora mismo ${miles(ok)} de ${miles(n)} fichas tienen resumen automático experimental; el resto están pendientes porque el resumen no superó las comprobaciones.`;
}

// «Correcciones» como línea de tiempo, con la misma tira que «El recorrido» de las fichas: un día por paso y,
// dentro, cada entrada con su tipo (data-tipo en como.html, puesto a mano: novedad, corrección o mejora). Arriba,
// cuántas hay de cada tipo. El texto de cada entrada no se toca; sin JavaScript queda la lista tal cual.
const TIPO_CORRECCION = {
  novedad: { nombre: "Novedad", icono: "+", plural: ["novedad", "novedades"] },
  correccion: { nombre: "Corrección", icono: "✎", plural: ["corrección", "correcciones"] },
  mejora: { nombre: "Mejora", icono: "↗", plural: ["mejora", "mejoras"] },
};

function pintarCorrecciones() {
  const lista = document.querySelector("#correcciones > ul");
  if (!lista) return;
  const entradas = [...lista.children].filter((li) => li.dataset.tipo && TIPO_CORRECCION[li.dataset.tipo]);
  if (!entradas.length) return;
  const dias = [];
  for (const li of entradas) {
    const fecha = li.querySelector("strong");
    const dia = fecha ? fecha.textContent.replace(/\.\s*$/, "") : "";
    if (!dias.length || dias[dias.length - 1].dia !== dia) dias.push({ dia, entradas: [] });
    dias[dias.length - 1].entradas.push(li);
  }
  const cuenta = (t) => entradas.filter((li) => li.dataset.tipo === t).length;
  const tambien = entradas.filter((li) => li.dataset.tambien === "correccion").length;
  const resumen = el("p", { clase: "correcciones-resumen" },
    `${plural(entradas.length, "entrada", "entradas")} desde el ${dias[dias.length - 1].dia}: `,
    Object.entries(TIPO_CORRECCION).map(([t, x]) => { const k = cuenta(t); return `${miles(k)} ${x.plural[k === 1 ? 0 : 1]}`; }).join(", "),
    tambien ? ` (y ${plural(tambien, "novedad que incluye", "novedades que incluyen")} además una corrección)` : "", ". ",
    "Corrección: algo estaba mal (un dato, un texto o un fallo). Mejora: no estaba mal, pero se entendía o funcionaba peor.");
  const linea = el("ol", { clase: "linea-correcciones" }, ...dias.map(({ dia, entradas: delDia }) =>
    el("li", { clase: "dia-correcciones" },
      el("p", { clase: "dia-fecha", texto: dia }),
      el("ul", { clase: "dia-entradas" }, ...delDia.map((li) => {
        const t = TIPO_CORRECCION[li.dataset.tipo];
        const fecha = li.querySelector("strong");
        if (fecha) fecha.remove();
        const contenido = el("div", { clase: "entrada-texto" }, ...li.childNodes);
        const primero = contenido.firstChild;
        if (primero && primero.nodeType === Node.TEXT_NODE) {
          // «Novedad: …» bajo la etiqueta «Novedad» se repetiría: se quita solo en pantalla.
          const etiqueta = `${t.nombre}:`;
          let sinEtiqueta = primero.textContent.replace(/^\s+/, "");
          if (sinEtiqueta.startsWith(etiqueta)) sinEtiqueta = sinEtiqueta.slice(etiqueta.length).replace(/^\s+/, "");
          primero.textContent = sinEtiqueta.charAt(0).toUpperCase() + sinEtiqueta.slice(1);
        }
        return el("li", { clase: `entrada entrada-${li.dataset.tipo}` },
          el("span", { clase: "entrada-icono", "aria-hidden": "true", texto: t.icono }),
          el("div", {},
            el("p", { clase: "entrada-tipo" }, t.nombre, li.dataset.tambien === "correccion" ? el("span", { clase: "entrada-tambien", texto: " · incluye una corrección" }) : ""),
            contenido));
      })))));
  lista.replaceWith(resumen, linea);
}

// Los enlaces «Cómo se calcula», «Limitaciones» o «Correcciones» llevan a un apartado (como.html#correcciones):
// se abre y se baja hasta él. Si el ancla es un párrafo de dentro (como.html#conflictos), se abre su apartado.
function abrirApartado() {
  const destino = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
  const apartado = destino && destino.closest("details.plegable");
  if (!apartado) return;
  apartado.open = true;
  destino.scrollIntoView();
}

window.PAGINA = {
  sinEdicion: true,
  preparar() { window.addEventListener("hashchange", abrirApartado); },
  pintar() {
    pintarGlosario();
    pintarEstadoFichas();
    pintarCorrecciones();
    abrirApartado();
  },
};
