/* El BOE en llano — los tribunales (tribunales.html): qué publicó el BOE de los tribunales sobre
   normas (sección I) y qué decidió el Tribunal Constitucional (sección T), de datos/informe.json.
   Más abajo, el histórico de renovaciones del Constitucional (tc_renovaciones.json). Estaba en «La legislatura» hasta el 25/11/2026. Cada bloque va en dos capas: «lo esencial» (frase, barra o dibujo,
   este último en informe.js) y «Detalle y fuente». Usa lo común de app.js e informe.js. */

"use strict";

// Lo esencial de «Qué dijeron los tribunales»: una frase con quién más acude y una barra Constitucional / Supremo.
function pintarEsencialTribunales(T) {
  const visibles = T.promotores.filter((p) => p.categoria !== "No consta en el BOE");
  const nombre = (p) => `«${p.categoria}»${p.categoria === "Un órgano judicial" ? ", un juez que duda de una ley que tiene que aplicar" : ""}`;
  $("esencial-tribunales").textContent =
    `En la legislatura, la sección I del BOE publicó ${miles(T.total)} decisiones de tribunales sobre normas: ${miles(T.constitucional)} del Tribunal Constitucional y ${miles(T.supremo)} del Tribunal Supremo.` +
    (visibles.length >= 2 ? ` Quienes más acuden a los tribunales son ${nombre(visibles[0])} (${plural(visibles[0].n, "asunto", "asuntos")}) y ${nombre(visibles[1])} (${miles(visibles[1].n)}).` : "");
  const caja = $("barra-tribunales");
  const ok = T.total > 0 && [T.constitucional, T.supremo].every((n) => Number.isFinite(n) && n >= 0);
  caja.hidden = !ok;
  if (!ok) return;
  const tramo = (nombre, n, tono) => ({ nombre, valor: n, tono, cifra: plural(n, "decisión", "decisiones"), porcentaje: `${pct(n, T.total)} %` });
  pintarBarraEsencial(caja, [tramo("Constitucional", T.constitucional, "--s2"), tramo("Supremo", T.supremo, "--s1")], T.total,
    `Decisiones de tribunales sobre normas: ${plural(T.constitucional, "decisión", "decisiones")} del Constitucional y ${plural(T.supremo, "decisión", "decisiones")} del Supremo.`);
}

function pintarTribunales(I) {
  const T = I.tribunales;
  $("tribunales").hidden = !T;
  if (!T) return;
  const tc = T.tipos_tc, ts = T.decisiones_ts;
  const estima = (ts.Estima || 0) + (ts["Estima en parte"] || 0);
  $("lectura-tribunales").textContent =
    `La sección I del BOE publicó ${miles(T.total)} decisiones de tribunales sobre normas: ${miles(T.constitucional)} del Tribunal Constitucional y ${miles(T.supremo)} del Tribunal Supremo. ` +
    `Del Constitucional son sobre todo admisiones a trámite: ${miles(tc["Recurso de inconstitucionalidad"] || 0)} recursos de inconstitucionalidad y ${miles(tc["Cuestión de inconstitucionalidad"] || 0)} cuestiones de inconstitucionalidad` +
    (T.suspension_161_2 ? `; en ${miles(T.suspension_161_2)}, el Gobierno de España invocó el artículo 161.2 de la Constitución, que suspende la norma autonómica recurrida hasta que el Tribunal ratifique o levante la suspensión (en un plazo de cinco meses). ` : ". ") +
    (estima ? `Del Supremo, ${miles(estima)} sentencias dan la razón, en todo o en parte, a quien recurrió una norma.` : "") +
    (T.mas_recurridas.length ? ` La norma más citada: ${recortar(T.mas_recurridas[0].norma, 90)} (${plural(T.mas_recurridas[0].n, "publicación", "publicaciones")}).` : "");
  pintarEsencialTribunales(T);
  $("tabla-recurridas").replaceChildren(
    el("thead", {}, el("tr", {}, el("th", { texto: "Norma" }), el("th", { texto: "Publicaciones" }))),
    el("tbody", {}, ...T.mas_recurridas.map((x) => el("tr", {},
      el("td", { clase: "celda-titular", texto: recortar(x.norma) }), el("td", { texto: miles(x.n) })))));
  pintarSentenciasTc(I);
  $("tribunales-nota").textContent =
    "El BOE no publica todo lo que deciden los tribunales. Del Constitucional, la sección I publica sobre todo las admisiones a trámite y sus sentencias van en la sección «T»; " +
    "del Supremo se publican sobre todo las sentencias que anulan una norma, porque la ley obliga a publicar su fallo para que tenga efectos para todos, " +
    "y por eso casi todas dan la razón a quien recurre. " +
    `En ${plural(T.sin_norma, "publicación", "publicaciones")} no se ha podido leer qué norma se recurre. ` +
    "Datos: sección I del BOE; tipo de asunto, decisión y quién recurre se leen con reglas sobre el texto, sin IA, y pueden fallar.";
}

// ---------- Qué decidió el Tribunal Constitucional (informe.sentencias_tc) ----------
const NOMBRE_RESULTADO_TC = {
  nulidad: "Nulidad (en todo o en parte)", inconstitucional_sin_nulidad: "Inconstitucional sin nulidad", desestima: "Desestima",
  pierde_objeto: "Pérdida de objeto", extinguido: "Extinción", inadmite: "Inadmisión", constitucional: "Constitucional",
};

function pintarSentenciasTc(I) {
  const S = I.sentencias_tc;
  $("bloque-sentencias-tc").hidden = !S;
  if (!S) return;
  const r = S.resultados, d = S.dias;
  const sinFondo = r.pierde_objeto + r.extinguido + r.inadmite;
  const otros = (r.inconstitucional_sin_nulidad || 0) + (r.constitucional || 0);
  const decisiones = Object.values(r).reduce((s, v) => s + v, 0);
  $("lectura-sentencias-tc").textContent =
    `Entre el ${fechaMedia(S.desde)} y el ${fechaMedia(S.hasta)}, el BOE publicó ${plural(S.sentencias, "sentencia", "sentencias")} del Tribunal Constitucional sobre normas. ` +
    // Se cuenta por norma juzgada: una sentencia puede decidir sobre varias normas (por eso salen más decisiones que sentencias).
    `Una sentencia puede decidir sobre varias normas, así que se cuenta cada norma juzgada: ${plural(decisiones, "decisión", "decisiones")} en total. ` +
    `Declararon la nulidad en todo o en parte ${plural(r.nulidad, "vez", "veces")}, desestimaron el recurso o la cuestión ${plural(r.desestima, "vez", "veces")}, ` +
    `${plural(sinFondo, "vez", "veces")} lo dieron por terminado sin entrar en el fondo` +
    (otros ? ` y ${plural(otros, "vez", "veces")} decidieron otra cosa (inconstitucional sin anularla o constitucional)` : "") + ". " +
    `De los ${miles(S.admisiones)} recursos y cuestiones de inconstitucionalidad que el BOE publicó como admitidos en la legislatura, ${miles(S.admisiones_resueltas)} tienen ya sentencia` +
    (d.n ? `: la mitad tardó ${plural(d.mediana, "día", "días")} o menos entre la admisión y la sentencia (el más rápido, ${miles(d.min)}; el más lento, ${miles(d.max)})` : "") +
    `; ${miles(S.admisiones - S.admisiones_resueltas)} siguen sin sentencia publicada. Solo ${plural(S.normas_juzgadas.length, "norma publicada", "normas publicadas")} en la legislatura tiene${S.normas_juzgadas.length === 1 ? "" : "n"} ya sentencia; las demás sentencias juzgan normas anteriores.`;
  const esencial = $("esencial-sentencias-tc");
  esencial.parentElement.hidden = !S.admisiones;
  $("no-dice-sentencias-tc").hidden = !S.admisiones;
  esencial.textContent = `De los ${miles(S.admisiones)} recursos y cuestiones de inconstitucionalidad que el BOE publicó como admitidos en la legislatura, ${miles(S.admisiones_resueltas)} tienen ya sentencia.` +
    (d.n ? ` La mitad tardó ${plural(d.mediana, "día", "días")} o menos entre la admisión y la sentencia.` : "");
  pintarImagenTribunales(S, { admisiones: $("et-admisiones"), cuadros: $("et-cuadros"), con: $("et-con"), sin: $("et-sin"), regla: $("et-regla"),
    tick: { min: $("et-tick-min"), mediana: $("et-tick-mediana"), max: $("et-tick-max") },
    rotulo: { min: $("et-min"), mediana: $("et-mediana"), max: $("et-max") } });
  $("resumen-sentencias-tc").textContent = `Ver las ${plural(S.normas_juzgadas.length, "norma", "normas")} de la legislatura con sentencia`;
  $("tabla-sentencias-tc").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Norma", "Sentencias", "Qué decidieron"].map((x) => el("th", { texto: x })))),
    el("tbody", {}, ...S.normas_juzgadas.map((x) => el("tr", {},
      el("td", { clase: "celda-titular" }, el("a", { href: `index.html#${x.id}`, texto: recortar(x.titulo, 160) })),
      el("td", { texto: miles(x.sentencias) }),
      el("td", { texto: Object.entries(x.resultados).map(([k, v]) => `${NOMBRE_RESULTADO_TC[k] || k}${x.sentencias > 1 ? ` (${v})` : ""}`).join(", ") })))));
}

function pintarPromotores(I) {
  const T = I.tribunales;
  if (!T) return;
  const datos = T.promotores;
  nuevoGrafico("promotores", $("grafico-promotores"), {
    type: "bar",
    data: { labels: datos.map((p) => (estrecho() ? enLineas(p.categoria, 16) : p.categoria)),
      datasets: [{ label: "Asuntos", data: datos.map((p) => p.n), backgroundColor: variable("--s1"), borderRadius: 4, maxBarThickness: 22 }] },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: { x: ejeValores(), y: ejeNombres() },
      plugins: { legend: { display: false },
        tooltip: { callbacks: { title: (items) => datos[items[0].dataIndex].categoria,
          label: (item) => `${plural(item.raw, "publicación", "publicaciones")} (${pct(item.raw, T.total)} %)` } } },
    },
  });
}

// ---------- Cómo se ha renovado el Tribunal Constitucional (datos/tc_renovaciones.json, de boe.tc_renovaciones) ----------
// Una burbuja por órgano que propone y fecha de Real Decreto; el tamaño es cuántos magistrados entran. Sin nombres.
const ORGANOS_RENOVACION = ["Senado", "Congreso", "Gobierno", "CGPJ", "Salida sola"];
// Los mismos colores por papel que la guía (variables de estilos.css; todas en hexadecimal de 6 cifras, para añadir la transparencia).
const COLOR_ORGANO_RENOVACION = { Senado: "--fn-voto-b", Congreso: "--fn-voto-b", Gobierno: "--fn-gob-b", CGPJ: "--s2", "Salida sola": "--tinta-tenue" };
const TIPO_RENOVACION = { renovacion: "Renovación", nombramiento_individual: "Nombramiento individual", cese_sin_nombramiento: "Cese sin nombramiento" };
const CORTE_RENOVACIONES = "(max-width: 640px)"; // el mismo corte que el CSS del bloque: por debajo, el gráfico se gira
const verticalRenovaciones = () => window.matchMedia(CORTE_RENOVACIONES).matches;
const anioFraccion = (iso) => { const d = new Date(`${iso}T00:00:00Z`); return d.getUTCFullYear() + (d - Date.UTC(d.getUTCFullYear(), 0, 1)) / (365.25 * 864e5); };
const propuestoPor = (n, o) => `${n === 1 ? "propuesto" : "propuestos"} por ${o === "CGPJ" ? "el CGPJ" : o === "Gobierno" ? "el Gobierno" : o === "Senado" ? "el Senado" : "el Congreso"}`;

let renovacionesCargadas; // la promesa, como el informe: se descarga una sola vez
function cargarRenovacionesTc() {
  if (renovacionesCargadas === undefined) renovacionesCargadas = cargarJson("tc_renovaciones.json").catch(() => null);
  return renovacionesCargadas;
}

// Una fila por órgano y fecha. «mixta»: el decreto nombra a propuestos de más de un órgano; entonces «salen» es el total del decreto.
function filasRenovaciones(R) {
  const filas = [];
  for (const r of R.renovaciones) {
    const por = r.entran.por_organo, organos = Object.keys(por), mixta = organos.length > 1;
    if (!organos.length) filas.push({ fecha: r.fecha, organo: "Salida sola", entran: 0, salen: r.salen.n, tipo: r.tipo, mixta });
    for (const o of organos) filas.push({ fecha: r.fecha, organo: o, entran: por[o], salen: r.salen.n, tipo: r.tipo, mixta });
  }
  return filas;
}
const salenRenovacion = (f) => (f.mixta ? `${f.salen} (total del decreto)` : String(f.salen));
function textoDetalleRenovacion(f) {
  if (f.organo === "Salida sola") return `${fechaNumerica(f.fecha)} · ${TIPO_RENOVACION[f.tipo]} · sale ${f.salen} · sin nombramiento`;
  return `${fechaNumerica(f.fecha)} · ${TIPO_RENOVACION[f.tipo]} · ${propuestoPor(f.entran, f.organo)} · entran ${f.entran} · salen ${salenRenovacion(f)}`;
}

// Números dentro de las burbujas y año junto a las cruces (sin depender del hover).
const etiquetasRenovaciones = { id: "etiquetasRenovaciones", afterDatasetsDraw(ch) {
  const c = ch.ctx, tinta = variable("--tinta"), fondo = variable("--superficie"), vertical = ch.options.vertical;
  c.save(); c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round";
  const escribir = (t, x, y) => { c.strokeStyle = fondo; c.lineWidth = 3; c.strokeText(t, x, y); c.fillStyle = tinta; c.fillText(t, x, y); };
  ch.getDatasetMeta(0).data.forEach((punto, i) => {
    const q = ch.data.datasets[0].data[i];
    c.font = `700 ${q.sin ? 11 : 12}px system-ui,sans-serif`;
    if (q.sin) {
      const anio = String(Math.floor(anioFraccion(q.f.fecha)));
      if (vertical) { c.textAlign = "left"; escribir(anio, punto.x + 9, punto.y); c.textAlign = "center"; } else escribir(anio, punto.x, punto.y - 13);
      return;
    }
    escribir(String(q.f.entran), punto.x, punto.y + (q.f.organo === "Congreso" ? 2 : 0));
  });
  c.restore();
} };

function pintarRenovacionesTc(R) {
  const seccion = $("bloque-renovaciones-tc");
  const filas = R && R.renovaciones && R.renovaciones.length ? filasRenovaciones(R) : [];
  seccion.hidden = !filas.length;
  if (!filas.length) return;
  $("tabla-renovaciones").replaceChildren(
    el("caption", { clase: "nota", texto: "Una fila por órgano y fecha." }),
    el("thead", {}, el("tr", {}, ...["Fecha", "Órgano", "Entran", "Salen", "Tipo"].map((x) => el("th", { scope: "col", texto: x })))),
    el("tbody", {}, ...filas.map((f) => el("tr", {},
      el("td", { texto: fechaNumerica(f.fecha) }), el("td", { texto: f.organo === "Salida sola" ? "— (solo sale)" : f.organo }),
      el("td", { texto: String(f.entran) }), el("td", { texto: salenRenovacion(f) }), el("td", { texto: TIPO_RENOVACION[f.tipo] })))));
  const vertical = verticalRenovaciones(), detalle = $("detalle-renovaciones");
  detalle.textContent = "Toca una burbuja para ver el detalle.";
  const color = (o) => variable(COLOR_ORGANO_RENOVACION[o]);
  const puntos = filas.map((f) => {
    const t = anioFraccion(f.fecha), k = ORGANOS_RENOVACION.indexOf(f.organo);
    return { x: vertical ? k : t, y: vertical ? t : k, r: f.organo === "Salida sola" ? 5 : 4 + 3.2 * f.entran, f,
      ind: f.tipo === "nombramiento_individual", sin: f.organo === "Salida sola" };
  });
  const tinta2 = variable("--tinta-2"), filete = variable("--filete");
  const marcas = (eje) => { eje.ticks = []; for (let v = 2010; v <= 2026; v += 2) eje.ticks.push({ value: v }); };
  const ejeTiempo = { type: "linear", afterBuildTicks: marcas, ticks: { color: tinta2, stepSize: 2, callback: (v) => (Number.isInteger(v) ? v : ""), maxRotation: 0 }, grid: { color: filete } };
  const rotulo = (o) => (o === "Salida sola" ? ["Salida", "sola"] : o);
  const ejeOrganos = { type: "linear", afterBuildTicks: (eje) => { eje.ticks = [0, 1, 2, 3, 4].map((value) => ({ value })); },
    ticks: { color: tinta2, stepSize: 1, callback: (v) => rotulo(ORGANOS_RENOVACION[v]) || "", font: { size: vertical ? 10 : 13 }, maxRotation: 0 }, grid: { color: filete } };
  const scales = vertical
    ? { x: { ...ejeOrganos, min: -0.5, max: 4.5, position: "top" }, y: { ...ejeTiempo, min: 2009.3, max: 2026.7, reverse: true } }
    : { x: { ...ejeTiempo, min: 2010, max: 2027 }, y: { ...ejeOrganos, min: -0.6, max: 4.6, reverse: true } };
  nuevoGrafico("renovaciones", $("grafico-renovaciones"), {
    type: "bubble", plugins: [etiquetasRenovaciones],
    data: { datasets: [{
      data: puntos, hitRadius: 22, hoverRadius: 0,
      backgroundColor: (p) => { const q = p.raw; return !q || q.ind ? "#0000" : q.sin ? color("Salida sola") : `${color(q.f.organo)}b3`; },
      borderColor: (p) => (p.raw ? color(p.raw.f.organo) : "#0000"),
      borderWidth: (p) => (p.raw && p.raw.ind ? 2.5 : 1.5),
      pointStyle: (p) => { const q = p.raw; return !q ? "circle" : q.sin ? "crossRot" : q.f.organo === "Congreso" ? "triangle" : "circle"; },
    }] },
    options: { vertical, responsive: true, maintainAspectRatio: false, animation: false,
      layout: { padding: { right: vertical ? 30 : 12, top: 8 } },
      interaction: { mode: "nearest", intersect: true },
      onClick: (e, elementos, ch) => { if (elementos.length) detalle.textContent = textoDetalleRenovacion(ch.data.datasets[0].data[elementos[0].index].f); },
      scales,
      plugins: { legend: { display: false }, tooltip: { enabled: !vertical, callbacks: {
        title: (items) => { const f = items[0].raw.f; return `${fechaNumerica(f.fecha)} · ${f.organo === "Salida sola" ? "solo sale" : f.organo}`; },
        label: (item) => { const f = item.raw.f; return [`Entran ${f.entran}`, `Salen ${salenRenovacion(f)}`, TIPO_RENOVACION[f.tipo]]; } } } } },
  });
}

// ---------- Cuándo se han renovado CGPJ, Fiscal General, Tribunal de Cuentas y Defensor del Pueblo (renovaciones_instituciones.json) ----------
const TIPO_RENOVACION_INST = { presidencia: "Presidencia", vocales: "Vocales", consejeros: "Consejeros", nombramiento: "Nombramiento", cese: "Cese", vacante: "Vacante" };

// Línea de tiempo. La banda (mandato teórico) solo se dibuja donde la ficha da una duración fija y una cadencia:
// CGPJ (vocales, 5 años), consejeros del Tribunal de Cuentas (9) y Defensor del Pueblo (5). Fiscal General y presidencia
// del Tribunal de Cuentas, sin banda. «tipo» es el de los eventos que abren banda; «dos» separa en dos pistas vocales y presidencia.
const LINEA_INST = {
  cgpj: { orden: 0, banda: { tipo: "vocales", anios: 5 }, dos: true, nota: "mandato de 5 años" },
  fiscal_general: { orden: 1, nota: "sin mandato fijo de 4 años: cesa con el Gobierno que lo propuso" },
  tribunal_cuentas_consejeros: { orden: 2, banda: { tipo: "consejeros", anios: 9 }, nota: "mandato de 9 años" },
  tribunal_cuentas_presidencia: { orden: 3, nota: "mandato de 3 años" },
  defensor_pueblo: { orden: 4, banda: { tipo: "nombramiento", anios: 5 }, nota: "mandato de 5 años" },
  tc_presidencia: { orden: 5, nota: "mandato de 3 años" },
};
const FORMA_MARCA = { presidencia: "pres", vacante: "vac" };
const FECHA_UTC = (f) => new Date(`${f}T00:00:00Z`);
const SUMA_ANIOS = (f, n) => { const d = FECHA_UTC(f); d.setUTCFullYear(d.getUTCFullYear() + n); return d; };
const COMO_ANIO = (d) => d.getUTCFullYear() + (d - Date.UTC(d.getUTCFullYear(), 0, 1)) / (365.25 * 864e5);

function descripcionRenovacion(inst, e) {
  return `${inst.nombre} · ${fechaNumerica(e.fecha)} · ${TIPO_RENOVACION_INST[e.tipo] || e.tipo} · ${e.boe.map((b) => b.id).join(", ")}${e.nota ? ` · ${e.nota}` : ""}`;
}

function pintarLineaRenovaciones(R, lista) {
  const caja = $("linea-renovaciones-inst");
  const filas = lista.filter((i) => LINEA_INST[i.clave]).sort((a, b) => LINEA_INST[a.clave].orden - LINEA_INST[b.clave].orden);
  if (!filas.length) { caja.replaceChildren(); return; }
  const fechas = filas.flatMap((i) => i.eventos.map((e) => e.fecha));
  const ini = Number((R.desde || fechas.slice().sort()[0]).slice(0, 4));
  const fin = Math.max(new Date().getFullYear(), ...fechas.map((f) => Number(f.slice(0, 4))));
  const FIN = fin + 1;
  const pos = (a) => Math.max(0, Math.min(100, ((a - ini) / (FIN - ini)) * 100));
  const colocar = (nodo, izq, arriba) => { nodo.style.left = `${izq}%`; if (arriba) nodo.style.top = arriba; return nodo; };
  const detalle = el("p", { clase: "lt-detalle", "aria-live": "polite", texto: "Toca o enfoca una marca para ver la fecha y la disposición." });
  const eje = el("div", { clase: "lt-eje", "aria-hidden": "true" });
  for (let y = ini; y <= fin; y++) eje.append(colocar(el("span", { clase: y % 2 ? "impar" : "", texto: String(y) }), pos(y)));
  const hijos = filas.map((i) => {
    const c = LINEA_INST[i.clave];
    const pista = el("div", { clase: `lt-pista${c.dos ? " dos" : ""}` });
    for (let y = ini; y <= fin; y += 2) pista.append(colocar(el("i", { clase: "rej" }), pos(y)));
    const orden = i.eventos.slice().sort((a, b) => a.fecha.localeCompare(b.fecha));
    if (c.banda) orden.filter((e) => e.tipo === c.banda.tipo).forEach((e) => {
      const siguiente = orden.find((x) => x.fecha > e.fecha && (x.tipo === c.banda.tipo || x.tipo === "vacante"));
      const finTeorico = siguiente && siguiente.fecha < SUMA_ANIOS(e.fecha, c.banda.anios).toISOString().slice(0, 10) ? siguiente.fecha : SUMA_ANIOS(e.fecha, c.banda.anios).toISOString().slice(0, 10);
      const hasta = Math.min(COMO_ANIO(FECHA_UTC(finTeorico)), FIN);
      const rotuloBanda = `Mandato teórico de ${fechaNumerica(e.fecha)} a ${fechaNumerica(finTeorico)}`;
      const desde = COMO_ANIO(FECHA_UTC(e.fecha));
      const banda = colocar(el("span", { clase: "lt-banda", title: rotuloBanda, "aria-label": rotuloBanda, role: "img" }), pos(desde));
      banda.style.width = `${pos(hasta) - pos(desde)}%`;
      pista.append(banda);
    });
    orden.filter((e) => e.tipo !== "cese").forEach((e) => {
      const forma = FORMA_MARCA[e.tipo] || "";
      const d = descripcionRenovacion(i, e);
      const marca = colocar(el("button", { type: "button", clase: `lt-marca ${forma}`.trim(), "aria-label": d }), pos(COMO_ANIO(FECHA_UTC(e.fecha))), c.dos ? (e.tipo === "presidencia" ? "74%" : "28%") : "50%");
      const mostrar = () => { caja.querySelectorAll(".lt-marca.sel").forEach((x) => x.classList.remove("sel")); marca.classList.add("sel"); detalle.textContent = d; };
      marca.addEventListener("click", mostrar);
      marca.addEventListener("focus", mostrar);
      pista.append(marca);
    });
    return el("div", { clase: "lt-fila" }, el("p", { clase: "lt-nombre" }, i.nombre, el("small", { texto: ` (${c.nota})` })), pista);
  });
  const leyenda = el("ul", { clase: "esq-leyenda", "aria-label": "Leyenda" },
    el("li", {}, el("span", { clase: "lt-marca lt-m" }), "Nombramiento o renovación de vocales o consejeros"),
    el("li", {}, el("span", { clase: "lt-marca lt-m pres" }), "Presidencia"),
    el("li", {}, el("span", { clase: "lt-marca lt-m vac" }), "Solo declara una vacante"),
    el("li", {}, el("span", { clase: "lt-banda lt-b" }), "Mandato teórico"));
  caja.replaceChildren(
    el("h3", { clase: "subtitulo-grafico", texto: "Línea de tiempo" }),
    el("p", { clase: "nota", texto: `Cada marca es una disposición publicada en el BOE, sin nombres (los ceses solo figuran en la tabla). La banda es el mandato teórico que dan las fichas, contado desde la fecha de la marca y cortado si llega un nuevo nombramiento de la misma serie, una vacante o al acabar ${fin}; solo se dibuja donde la ficha da una duración fija y una cadencia. El Fiscal General no lleva banda: cesa con el Gobierno que lo propuso.` }),
    leyenda, eje, ...hijos, detalle,
    el("p", { clase: "nota", texto: "Los huecos entre bandas son tramos sin disposición localizada en el BOE: no se interpretan." }),
    ...filas.filter((i) => i.nota_tramos).map((i) => el("p", { clase: "nota", texto: `${i.nombre}: ${i.nota_tramos}` })),
    el("p", { clase: "nota", texto: "Fuente: BOE (las disposiciones citadas en la tabla)." }),
    el("p", { clase: "nota", texto: "Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial." }));
}

function pintarRenovacionesInstituciones(R) {
  const seccion = $("bloque-renovaciones-inst");
  const lista = R && R.instituciones ? R.instituciones.filter((i) => i.eventos.length) : [];
  seccion.hidden = !lista.length;
  if (!lista.length) return;
  pintarLineaRenovaciones(R, lista);
  $("lista-renovaciones-inst").replaceChildren(...lista.map((i) => el("details", { clase: "tabla-datos ficha-organo" },
    el("summary", { texto: i.nombre }),
    el("p", { texto: i.mandato }), el("p", { texto: i.decide }),
    el("div", { clase: "desplazable" }, el("table", { clase: "tabla-legislatura" },
      el("thead", {}, el("tr", {}, ...["Fecha", "Tipo", "BOE"].map((x) => el("th", { scope: "col", texto: x })))),
      el("tbody", {}, ...i.eventos.map((e) => el("tr", {},
        el("td", { texto: fechaNumerica(e.fecha) }),
        el("td", { texto: TIPO_RENOVACION_INST[e.tipo] || e.tipo }),
        el("td", {}, ...e.boe.map((b) => el("a", { href: b.url, texto: b.id })), ...(e.nota ? [el("span", { clase: "nota", texto: ` ${e.nota}` })] : []))))))))));
}

// Devuelve la promesa del histórico de renovaciones: irAlAncla espera a que esa sección ya no esté oculta.
function pintarPaginaTribunales(I) {
  const instituciones = cargarJson("renovaciones_instituciones.json").catch(() => null).then(pintarRenovacionesInstituciones).catch(() => { $("bloque-renovaciones-inst").hidden = true; });
  const renovaciones = cargarRenovacionesTc().then((R) => { if (!window.Chart) $("bloque-renovaciones-tc").hidden = true; else pintarRenovacionesTc(R); }).catch(() => {});
  const ambas = Promise.all([instituciones, renovaciones]);
  if (!I) return ambas;
  pintarTribunales(I);
  if (window.Chart) pintarPromotores(I);
  return ambas;
}

// Esquema «Quién elige»: en escritorio todos los detalles abiertos; en móvil cerrados salvo el primero.
function ajustarEsquemaQuienElige() {
  const ancho = window.matchMedia("(min-width: 761px)");
  const detalles = Array.from(document.querySelectorAll("details.via-tri"));
  const ajustar = () => detalles.forEach((d, i) => {
    d.open = ancho.matches || i === 0;
    const s = d.querySelector("summary");
    if (!s) return;
    if (ancho.matches) s.tabIndex = -1; else s.removeAttribute("tabindex");
  });
  ajustar();
  ancho.addEventListener("change", ajustar);
  detalles.forEach((d) => {
    d.addEventListener("toggle", () => { if (ancho.matches && !d.open) d.open = true; });
    const s = d.querySelector("summary");
    if (!s) return;
    s.addEventListener("click", (e) => { if (ancho.matches) e.preventDefault(); });
    s.addEventListener("keydown", (e) => { if (ancho.matches && (e.key === "Enter" || e.key === " ")) e.preventDefault(); });
  });
}

window.PAGINA = {
  sinEdicion: true,
  preparar() {
    repintarAlCambiar(() => cargarInforme().then(pintarPaginaTribunales));
    window.matchMedia(CORTE_RENOVACIONES).addEventListener("change", () => window.Chart && cargarRenovacionesTc().then(pintarRenovacionesTc)); // gira el gráfico
  },
  pintar() {
    ajustarEsquemaQuienElige();
    pintarEtiquetaLegislatura();
    cargarInforme().then(pintarPaginaTribunales).then(irAlAncla);
  },
};
