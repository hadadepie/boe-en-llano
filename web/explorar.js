/* El BOE en llano — Explorar (datos.html): la semana de un vistazo (embudo en cifras),
   mosaico de las normas por tema (app.js), «La semana en datos», gráfico por día por sección, qué ha
   pasado con normas anteriores y lista filtrable. Los tres primeros estaban en la portada hasta el 25/11/2026. Usa lo común de app.js.
   Las votaciones están en la ficha de cada decreto-ley y en «La legislatura»; el método, en como.html. */

"use strict";

// «Cómo se ha hecho» estaba en esta página (datos.html#como): los enlaces antiguos van a su página.
if (location.hash === "#como") location.replace("como.html");

const explorar = {
  filtros: { fecha: "", tema: "", impacto: "", ambito: "", decision: "", dinero: "", accion: "", colectivo: "", social: "" },
  grafico: null,
  piezaAbierta: null,
  verTodas: false, // la lista enseña NORMAS_A_LA_VISTA hasta que se pide ver todas
};
const NORMAS_A_LA_VISTA = 10;

// ---------- La semana de un vistazo: embudo en cifras ----------
// Una barra con todo lo publicado en la semana, con la astilla de las normas generales iluminada, y
// cuántas de ellas afectan a quién. Un cuadrado por norma solo hay en «Por tema», debajo.

function porcentaje(parte, total) {
  const v = (100 * parte) / (total || 1);
  return `${v < 10 ? v.toFixed(1).replace(".", ",") : Math.round(v)} %`;
}

function pintarEmbudo() {
  const r = edicionActual().resumen;
  const total = r.total_publicaciones;
  const normas = estado.normas;
  const resto = total - normas.length;
  const cuenta = (i) => normas.filter((n) => n.impacto === i).length;
  const afectan = cuenta("Directo");
  const proporcion = (100 * normas.length) / (total || 1);

  // Nivel 1: todo el BOE de la semana.
  const barra = el("div", { clase: "embudo-barra", role: "img",
    "aria-label": `${miles(total)} publicaciones en el BOE ${cuandoEdicion()}; ${miles(normas.length)} son normas generales (${porcentaje(normas.length, total)}).` });
  const astilla = el("span", { clase: "embudo-astilla" });
  astilla.style.width = `${proporcion}%`;
  barra.append(astilla);

  // Cada fila de la leyenda filtra la lista de abajo por «A quién afecta».
  const fila = (impacto, cifra, texto) => el("li", {}, el("span", { clase: `muestra tesela-${impacto}` }),
    el("strong", { texto: miles(cifra) }), " ",
    el("button", { type: "button", clase: "enlace-boton", onclick: () => filtrarLista("impacto", impacto), texto }));
  $("embudo").replaceChildren(
    el("p", { clase: "embudo-titular" }, el("strong", { texto: miles(afectan) }),
      ` de ${miles(total)} publicaciones ${afectan === 1 ? "afecta" : "afectan"} a mucha gente.`),
    el("p", { clase: "embudo-etiqueta" }, el("strong", { texto: miles(total) }), ` publicaciones en el BOE ${cuandoEdicion()}`),
    barra,
    el("p", { clase: "embudo-pie-barra" },
      el("span", { clase: "embudo-pie-normas", texto: `${miles(normas.length)} normas generales (${porcentaje(normas.length, total)})` }),
      el("span", { texto: `${miles(resto)} nombramientos, oposiciones, justicia y anuncios` })),
    el("p", { clase: "embudo-etiqueta" }, "De las ", el("strong", { texto: miles(normas.length) }), " normas generales:"),
    el("ul", { clase: "embudo-leyenda" },
      fila("Directo", afectan, afectan === 1 ? "afecta a mucha gente" : "afectan a mucha gente"),
      fila("Colectivos", cuenta("Colectivos"), "afectan a ciertos grupos"),
      fila("Técnico", cuenta("Técnico"), "son de gestión interna")),
    el("p", { clase: "nota", texto: "Gestión interna: trámites, organización de la Administración y subvenciones a entidades " +
      "concretas; no suelen afectar directamente a la ciudadanía. Pulsa una fila para ver esas normas en la lista." }));
}

// ---------- Mosaico: todas las normas de la semana por tema ----------

function pintarMosaico(normas) {
  $("mosaico-seccion").hidden = normas.length === 0;
  $("t-mosaico").textContent = `Las ${normas.length} normas de la semana, por tema`;
  $("mosaico-pista").textContent = "Toca un cuadrado para ver de qué trata.";
  pintarMosaicoPorTema(normas, { contenedor: $("mosaico"), leyenda: $("mosaico-leyenda"), pista: $("mosaico-pista") });
}

// ---------- El dinero, por tema (acumulado de todas las normas guardadas) ----------

async function pintarDineroPorTema() {
  const seccion = $("dinero-tema-seccion");
  const d = estado.indice.dinero_por_tema;
  seccion.hidden = true;
  if (!d || !d.filas || !d.filas.length) return;
  const leyenda = ((await cargarLeyendaUnVistazo()) || {}).d || {};
  const maximo = Math.max(1, ...d.filas.flatMap((f) => d.columnas.map((c) => f.celdas[c] || 0)));
  const total = (c) => d.filas.reduce((s, f) => s + (f.celdas[c] || 0), 0);
  const suma = (f) => d.columnas.reduce((s, c) => s + (f.celdas[c] || 0), 0);
  const celda = (n) => {
    const td = el("td", { texto: miles(n) });
    if (n) td.style.background = `color-mix(in srgb, var(--acento-suave) ${Math.round(25 + 75 * n / maximo)}%, transparent)`;
    return td;
  };
  $("tabla-dinero-tema").replaceChildren(
    el("caption", { texto: "Normas que mueven dinero, por tema y tipo de dinero" }),
    el("thead", {}, el("tr", {},
      el("th", { scope: "col", texto: "Tema" }),
      ...d.columnas.map((c) => el("th", { scope: "col", texto: leyenda[c] || c })),
      el("th", { scope: "col", texto: "Total con dinero" }),
      el("th", { scope: "col", texto: "Normas del tema" }))),
    el("tbody", {}, ...d.filas.map((f) => el("tr", {},
      el("th", { scope: "row", texto: f.tema }),
      ...d.columnas.map((c) => celda(f.celdas[c] || 0)),
      el("td", { texto: miles(suma(f)) }),
      el("td", { texto: miles(f.total) })))),
    el("tfoot", {}, el("tr", {},
      el("th", { scope: "row", texto: "Total" }),
      ...d.columnas.map((c) => el("td", { texto: miles(total(c)) })),
      el("td", { texto: miles(d.filas.reduce((s, f) => s + suma(f), 0)) }),
      el("td", { texto: miles(d.normas) }))));
  seccion.hidden = false;
}

// ---------- La semana en datos ----------

function pintarPiezas() {
  const piezas = edicionActual().piezas || [];
  const porId = Object.fromEntries(estado.normas.map((n) => [n.id, n]));
  $("piezas-seccion").hidden = piezas.length === 0;
  const detalle = $("pieza-detalle");
  const botones = piezas.map((p, i) => {
    const boton = el("button", {
      type: "button", clase: p.votaciones ? "pieza pieza-congreso" : "pieza", "aria-expanded": "false", "aria-controls": "pieza-detalle",
    }, el("span", { clase: "pieza-cifra", texto: miles(p.cifra) }), el("span", { clase: "pieza-texto", texto: p.texto }));
    boton.addEventListener("click", () => abrirPieza(i));
    return boton;
  });
  const abrirPieza = (i) => {
    const abierta = explorar.piezaAbierta === i ? null : i;
    explorar.piezaAbierta = abierta;
    botones.forEach((b, k) => b.setAttribute("aria-expanded", String(k === abierta)));
    detalle.hidden = abierta === null;
    if (abierta === null) return;
    const p = piezas[abierta];
    const normas = p.ids.map((id) => porId[id]).filter(Boolean);
    // Decretos-ley votados esta semana pero publicados antes: enlace a su ficha, con la votación por grupos.
    const otras = (p.otras || []).map((o) => el("li", {}, el("a", {
      href: `#${o.id}`, clase: "titular-lista", onclick: (e) => { e.preventDefault(); abrirArticulo(o.id); },
      texto: `Real Decreto-ley ${o.rdl} (${o.resultado}): ${o.titulo}`,
    })));
    detalle.replaceChildren(
      el("p", { clase: "pieza-detalle-titulo", texto: `${miles(p.cifra)} ${p.texto}` }),
      normas.length || otras.length
        ? el("ul", {}, ...normas.map((n) => el("li", {}, enlaceNorma(n, "titular-lista", [titular(n)]))), ...otras)
        : el("p", { clase: "nota", texto: "No hay más detalle de estas normas." }));
  };
  explorar.piezaAbierta = null;
  detalle.hidden = true;
  $("piezas").replaceChildren(...botones);
}


// ---------- Frases de lectura ----------

function nombreCorto(seccion) {
  const nombres = { I: "normas generales", "II.A": "nombramientos", "II.B": "oposiciones y concursos",
    III: "otras disposiciones", IV: "decisiones de justicia", V: "anuncios",
    TC: "sentencias del Tribunal Constitucional" };
  return nombres[seccion.codigo] || seccion.nombre;
}

function fraseGrafico(dias) {
  if (!dias.length) return "";
  const totales = estado.indice.secciones.map((s) => ({ ...s, total: dias.reduce((a, d) => a + d.recuento[s.codigo], 0) }));
  const total = totales.reduce((a, s) => a + s.total, 0);
  const pct = (n) => {
    const v = (100 * n) / total;
    return `${v < 10 ? v.toFixed(1).replace(".", ",") : Math.round(v)} %`;
  };
  const [primera, segunda] = [...totales].sort((a, b) => b.total - a.total);
  const normas = totales.find((s) => s.codigo === "I");
  return `Lo que más publica el BOE son ${nombreCorto(primera)} (${pct(primera.total)}) y ${nombreCorto(segunda)} ` +
    `(${pct(segunda.total)}). Las normas generales son solo el ${pct(normas.total)}.`;
}

// ---------- Gráfico por día ----------

function pintarGrafico() {
  const dias = diasEdicion();
  $("lectura-grafico").textContent = fraseGrafico(dias);
  if (!window.Chart) {
    $("grafico").closest(".grafico").replaceChildren(el("p", { clase: "ayuda", texto: "No se ha podido cargar la librería del gráfico. Los datos están en la tabla de abajo." }));
    return;
  }
  if (explorar.grafico) explorar.grafico.destroy();
  const superficie = variable("--superficie");
  const secciones = estado.indice.secciones;
  explorar.grafico = new Chart($("grafico"), {
    type: "bar",
    data: {
      labels: dias.map((d) => aFecha(d.fecha).toLocaleDateString("es-ES", { weekday: "short", day: "numeric" })),
      datasets: secciones.map((s, i) => ({
        label: s.nombre,
        data: dias.map((d) => d.recuento[s.codigo]),
        backgroundColor: variable(`--s${i + 1}`),
        borderColor: superficie, borderWidth: { top: 2 }, borderSkipped: "start",
        borderRadius: i === secciones.length - 1 ? { topLeft: 3, topRight: 3 } : 0,
        maxBarThickness: 24,
      })),
    },
    options: {
      responsive: true, maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
      scales: {
        x: { stacked: true, grid: { display: false }, ticks: { color: variable("--tinta-2") }, border: { color: variable("--linea") } },
        y: { stacked: true, beginAtZero: true, grid: { color: variable("--linea") }, ticks: { color: variable("--tinta-2"), precision: 0 }, border: { display: false } },
      },
      plugins: {
        legend: { position: "top", align: "start", labels: { color: variable("--tinta"), boxWidth: 12, boxHeight: 12, useBorderRadius: true, borderRadius: 2 } },
        tooltip: {
          callbacks: {
            title: (items) => fechaLarga(dias[items[0].dataIndex].fecha),
            label: (item) => ` ${miles(item.raw)}  ${item.dataset.label}`,
            footer: (items) => `Total: ${miles(items.reduce((s, i) => s + i.raw, 0))}`,
          },
        },
      },
    },
  });
}

function pintarTablaDias() {
  const { secciones } = estado.indice;
  $("tabla-dias").replaceChildren(
    el("thead", {}, el("tr", {}, el("th", { texto: "Día" }), ...secciones.map((s) => el("th", { texto: s.codigo })), el("th", { texto: "Total" }))),
    el("tbody", {}, ...diasEdicion().map((d) => el("tr", {},
      el("td", { texto: fechaCorta(d.fecha) }),
      ...secciones.map((s) => el("td", { texto: miles(d.recuento[s.codigo]) })),
      el("td", { texto: miles(Object.values(d.recuento).reduce((a, b) => a + b, 0)) }),
    ))),
  );
}

// ---------- Qué ha pasado con normas anteriores ----------
// Lo repetido se agrupa («La Diputación Permanente convalidó 7 decretos-ley» y la lista
// de títulos al desplegar) y solo se ven MAX_SEGUIMIENTO elementos; el resto, tras «Ver todos».

const MAX_SEGUIMIENTO = 4;
const seguimientoEstado = { todos: false };

function enlaceHecho(h) {
  // Si la norma está en nuestros datos, se abre su ficha; si no, el texto oficial en el BOE.
  const enlace = h.en_web
    ? enlaceNorma({ id: h.id, titular: h.titular, titulo: h.titular }, "titular-lista", [h.titular])
    : enlaceBoe(h.id, h.titular);
  enlace.classList.add("titular-lista");
  return enlace;
}

function agruparSeguimiento(hechos) {
  // Votaciones de la Diputación Permanente (mismo órgano y mismo verbo): se juntan si son 3 o más.
  const clave = (h) => {
    const m = h.texto.match(/^La Diputación Permanente del Congreso (convalidó|derogó) /);
    return m ? `${h.tipo}|${m[1]}` : null;
  };
  const grupos = new Map();
  for (const h of hechos) {
    const k = clave(h);
    if (k) grupos.set(k, [...(grupos.get(k) || []), h]);
  }
  const elementos = [];
  const yaPuestos = new Set();
  for (const h of hechos) {
    const k = clave(h);
    if (k && grupos.get(k).length >= 3) {
      if (yaPuestos.has(k)) continue;
      yaPuestos.add(k);
      const g = grupos.get(k);
      const fechas = g.map((x) => x.fecha).sort();
      elementos.push({ grupo: g, tipo: h.tipo, etiqueta: h.etiqueta, verbo: k.split("|")[1],
        fecha: fechas[0], hasta: fechas[fechas.length - 1] });
    } else {
      elementos.push({ hecho: h });
    }
  }
  return elementos;
}

function elementoSeguimiento(e) {
  if (e.hecho) {
    const h = e.hecho;
    return el("li", { clase: "hecho" },
      el("p", { clase: "hecho-cabeza" },
        el("span", { clase: `hecho-etiqueta hecho-${h.tipo}`, texto: h.etiqueta }),
        el("span", { clase: "hecho-fecha", texto: fechaMedia(h.fecha) })),
      enlaceHecho(h),
      el("p", { clase: "hecho-texto", texto: `${h.texto} Publicada el ${fechaMedia(h.publicada)}.` }));
  }
  const n = e.grupo.length;
  return el("li", { clase: "hecho hecho-grupo" },
    el("p", { clase: "hecho-cabeza" },
      el("span", { clase: `hecho-etiqueta hecho-${e.tipo}`, texto: e.etiqueta }),
      el("span", { clase: "hecho-fecha", texto: e.fecha === e.hasta ? fechaMedia(e.fecha) : `del ${fechaMedia(e.fecha)} al ${fechaMedia(e.hasta)}` })),
    el("p", { clase: "hecho-resumen", texto: `La Diputación Permanente del Congreso ${e.verbo} ${n} reales decretos-ley.` }),
    el("details", { clase: "hecho-lista" }, el("summary", { texto: `Ver los ${n}` }),
      el("ul", {}, ...e.grupo.map((h) => el("li", {}, enlaceHecho(h))))));
}

// Lo esencial: cuántas novedades y de qué tipo (la etiqueta de cada hecho); la lista va en «Detalle y fuente».
const ETIQUETA_ESENCIAL = {
  Modificada: ["modificada", "modificadas"], Derogada: ["derogada", "derogadas"],
  "Sin efecto": ["dejada sin efecto", "dejadas sin efecto"],
  "Derogación (total o parcial)": ["derogación (total o parcial)", "derogaciones (totales o parciales)"],
  "Anulación (total o parcial)": ["anulación (total o parcial)", "anulaciones (totales o parciales)"],
  "Suspensión (total o parcial)": ["suspensión (total o parcial)", "suspensiones (totales o parciales)"],
  "Nulidad (total o parcial)": ["declaración de nulidad (total o parcial)", "declaraciones de nulidad (total o parcial)"],
  Inconstitucionalidad: ["declaración de inconstitucionalidad", "declaraciones de inconstitucionalidad"],
  Convalidado: ["decreto-ley convalidado", "decretos-ley convalidados"], Derogado: ["decreto-ley derogado", "decretos-ley derogados"],
};
function pintarSeguimientoEsencial(hechos) {
  const cuentas = new Map();
  for (const h of hechos) cuentas.set(h.etiqueta, (cuentas.get(h.etiqueta) || 0) + 1);
  const partes = [...cuentas].map(([etiqueta, n]) => {
    const [uno, varios] = ETIQUETA_ESENCIAL[etiqueta] || [etiqueta.toLowerCase(), etiqueta.toLowerCase()];
    return plural(n, uno, varios);
  });
  $("seguimiento-esencial").textContent =
    `${mayusculaInicial(cuandoEdicion())}, el BOE y el Congreso registran ${plural(hechos.length, "novedad", "novedades")} sobre normas ya publicadas: ${partes.length > 1 ? `${partes.slice(0, -1).join(", ")} y ${partes.at(-1)}` : partes[0]}.`;
}

function pintarSeguimiento() {
  const hechos = edicionActual().seguimiento || [];
  $("seguimiento-seccion").hidden = hechos.length === 0;
  if (hechos.length) pintarSeguimientoEsencial(hechos);
  const elementos = agruparSeguimiento(hechos).map((e) => ({ e, nodo: elementoSeguimiento(e) }));
  const lista = $("seguimiento");
  seguimientoEstado.todos = false;
  const boton = el("button", { type: "button", clase: "ver-todos", "aria-controls": "seguimiento" });
  const aplicar = () => {
    elementos.forEach(({ nodo }, i) => { nodo.hidden = !seguimientoEstado.todos && i >= MAX_SEGUIMIENTO; });
    boton.textContent = seguimientoEstado.todos ? "Ver menos" : `Ver todos (${elementos.length})`;
    boton.setAttribute("aria-expanded", String(seguimientoEstado.todos));
  };
  boton.addEventListener("click", () => { seguimientoEstado.todos = !seguimientoEstado.todos; aplicar(); });
  lista.replaceChildren(...elementos.map(({ nodo }) => nodo));
  aplicar();
  const anterior = $("seguimiento-seccion").querySelector(".ver-todos");
  if (anterior) anterior.remove();
  if (elementos.length > MAX_SEGUIMIENTO) lista.after(boton);
}

// ---------- Filtros ----------

function normasFiltradas({ ignorar = [] } = {}) {
  const f = explorar.filtros;
  return estado.normas.filter((n) =>
    (ignorar.includes("fecha") || !f.fecha || n.fecha === f.fecha) &&
    (ignorar.includes("tema") || !f.tema || n.tema === f.tema) &&
    (ignorar.includes("impacto") || !f.impacto || n.impacto === f.impacto) &&
    (ignorar.includes("ambito") || !f.ambito || n.ambito === f.ambito) &&
    (ignorar.includes("decision") || !f.decision || n.decision === f.decision) &&
    cumpleUnVistazo(n.etiquetas, f)); // «De un vistazo»: dinero, qué hace, a quién llega y social (app.js)
}

function rellenarSelect(select, todas, opciones, formato = (x) => x) {
  select.replaceChildren(el("option", { value: "", texto: todas }), ...opciones.map((o) => el("option", { value: o, texto: formato(o) })));
}

function rellenarFiltros() {
  const normas = estado.normas;
  const fechas = [...new Set(normas.map((n) => n.fecha))].sort().reverse();
  const ambitos = [...new Set(normas.map((n) => n.ambito))].sort((a, b) => (a === "Estatal" ? -1 : b === "Estatal" ? 1 : a.localeCompare(b, "es")));
  rellenarSelect($("f-fecha"), "Todos los días", fechas, diaSemana);
  rellenarSelect($("f-tema"), "Todos los temas", estado.indice.temas);
  rellenarSelect($("f-impacto"), "Todos", estado.indice.impactos, nombreImpacto);
  rellenarSelect($("f-ambito"), "Todos", ambitos);
  rellenarSelect($("f-decision"), "Todas", estado.indice.decisiones, nombreDecision);
  rellenarFiltrosUnVistazo(normas);
}

// «De un vistazo»: solo se ofrecen los valores que hay esta semana (así ningún filtro devuelve «No hay normas»),
// en el orden de la leyenda. Sin leyenda (no cargó) el bloque se oculta.
function rellenarFiltrosUnVistazo(normas) {
  const leyenda = estado.leyendaDV || {};
  const hay = (eje, de) => Object.keys(leyenda[eje] || {}).filter((c) => normas.some((n) => de(n.etiquetas || {}, c)));
  rellenarSelect($("f-dinero"), "Todos", hay("d", (e, c) => e.d === c), (c) => leyenda.d[c]);
  rellenarSelect($("f-accion"), "Todo", hay("a", (e, c) => (e.a || []).includes(c)), (c) => leyenda.a[c]);
  rellenarSelect($("f-colectivo"), "Todos", hay("c", (e, c) => (e.c || []).includes(c)), (c) => leyenda.c[c]);
  rellenarSelect($("f-social"), "Todas", normas.some((n) => (n.etiquetas || {}).s) ? ["1"] : [], () => "Solo las sociales");
  $("filtros-dv").hidden = !leyenda.d;
}

function filtrarLista(clave, valor) {
  for (const k of Object.keys(explorar.filtros)) explorar.filtros[k] = "";
  explorar.filtros[clave] = valor;
  actualizar();
  $("normas").scrollIntoView({ behavior: "smooth", block: "start" });
}

function actualizar() {
  explorar.verTodas = false;
  for (const [clave, valor] of Object.entries(explorar.filtros)) $(`f-${clave}`).value = valor;
  // Si hay un filtro de «De un vistazo» en marcha, su bloque se queda abierto para que se vea.
  if (["dinero", "accion", "colectivo", "social"].some((k) => explorar.filtros[k])) $("filtros-dv").open = true;
  pintarLista();
}

// ---------- Lista ----------

function pintarLista() {
  // Por alcance (mucha gente, ciertos grupos, gestión) y, dentro, de la más reciente a la más antigua.
  const normas = normasFiltradas().sort((a, b) =>
    ORDEN_IMPACTO[a.impacto] - ORDEN_IMPACTO[b.impacto] || b.fecha.localeCompare(a.fecha) || porRelevancia(a, b));
  const total = estado.normas.length;
  $("contador").textContent = normas.length === total
    ? `${total} normas generales ${cuandoEdicion()}.`
    : `${normas.length} de ${total} normas con estos filtros.`;
  const lista = $("lista");
  const boton = $("ver-normas");
  boton.hidden = normas.length <= NORMAS_A_LA_VISTA;
  boton.textContent = explorar.verTodas ? "Ver menos" : `Ver las ${miles(normas.length)}`;
  boton.setAttribute("aria-expanded", String(explorar.verTodas));
  if (normas.length === 0) {
    lista.replaceChildren(el("li", {}, el("p", { clase: "ayuda", texto: "No hay normas con estos filtros." })));
    return;
  }
  const aLaVista = explorar.verTodas ? normas : normas.slice(0, NORMAS_A_LA_VISTA);
  lista.replaceChildren(...aLaVista.map((n) => el("li", {}, tarjetaNorma(n, { unVistazo: true }))));
}

window.PAGINA = {
  preparar() {
    for (const clave of Object.keys(explorar.filtros)) {
      $(`f-${clave}`).addEventListener("change", (e) => { explorar.filtros[clave] = e.target.value; actualizar(); });
    }
    $("filtros").addEventListener("reset", () => {
      setTimeout(() => { for (const k of Object.keys(explorar.filtros)) explorar.filtros[k] = ""; actualizar(); });
    });
    $("ver-normas").addEventListener("click", () => { explorar.verTodas = !explorar.verTodas; pintarLista(); });
    // Repintar con los colores del modo claro/oscuro cuando cambie.
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => pintarGrafico());
  },
  pintar() {
    for (const k of Object.keys(explorar.filtros)) explorar.filtros[k] = "";
    // Al llegar con un filtro en la URL (p. ej. ?impacto=Técnico desde la portada), se aplica una vez.
    if (!explorar.filtroUrlAplicado) {
      explorar.filtroUrlAplicado = true;
      const params = new URLSearchParams(location.search);
      if (estado.indice.impactos.includes(params.get("impacto"))) explorar.filtros.impacto = params.get("impacto");
      if (estado.indice.temas.includes(params.get("tema"))) explorar.filtros.tema = params.get("tema");
      if (estado.indice.decisiones.includes(params.get("decision"))) explorar.filtros.decision = params.get("decision");
    }
    pintarEmbudo();
    pintarMosaico(estado.normas);
    pintarDineroPorTema();
    pintarPiezas();
    pintarGrafico();
    pintarTablaDias();
    pintarSeguimiento();
    rellenarFiltros();
    actualizar();
    // Quien llega a «#normas» (desde la portada) llegó antes de que se pintara lo de arriba: se vuelve a colocar.
    if (!explorar.anclaColocada) {
      explorar.anclaColocada = true;
      if (location.hash === "#normas") $("normas").scrollIntoView();
    }
  },
};
