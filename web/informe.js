/* El BOE en llano — lo común de los informes de toda la legislatura (legislatura.html,
   dinero.html y tribunales.html): carga de datos/informe.json, ayudas para los gráficos de
   Chart.js y la etiqueta de la cabecera. Va después de app.js y antes del script de cada página. */

"use strict";

function pintarEtiquetaLegislatura() {
  const L = estado.indice.legislatura;
  $("legislatura-etiqueta").textContent = L
    ? `${L.legislatura} legislatura · desde el ${fechaMedia(L.desde)} hasta la disolución, el ${fechaMedia(L.hasta_pleno)}`
    : "Todavía no hay datos de la legislatura.";
}

// Repintar con los colores del modo claro/oscuro, o al cruzar el corte de pantalla estrecha
// (los nombres largos pasan a partirse en líneas o dejan de hacerlo).
function repintarAlCambiar(repintar) {
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", repintar);
  window.matchMedia("(max-width: 560px)").addEventListener("change", repintar);
}

// Las secciones están ocultas hasta que llegan los datos: el navegador no puede bajar solo al ancla
// de la URL (p. ej. tribunales.html#sentencias-tc), así que se baja al terminar de pintar.
// Si el ancla está dentro de un «Detalle y fuente» plegado (<details>), se despliega antes de bajar.
function abrirHasta(destino) {
  for (let d = destino.closest("details"); d; d = d.parentElement && d.parentElement.closest("details")) d.open = true;
}
function irAlAncla() {
  const destino = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
  if (destino) { abrirHasta(destino); destino.scrollIntoView(); }
}
// Lo mismo con los enlaces de la propia página (el índice «En esta página»).
document.addEventListener("click", (e) => {
  const a = e.target.closest && e.target.closest('a[href^="#"]');
  const destino = a && a.getAttribute("href").length > 1 && document.getElementById(a.getAttribute("href").slice(1));
  if (destino) abrirHasta(destino);
});
// Un gráfico dibujado con su «Detalle y fuente» plegado mide 0: al desplegarlo, se ajusta a su caja.
document.addEventListener("toggle", (e) => {
  if (!e.target.open || !window.Chart) return;
  Object.values(Chart.instances).forEach((g) => { if (e.target.contains(g.canvas)) g.resize(); });
}, true);

// ---------- Imágenes sencillas de «lo esencial» (las usan vistazo.html, dinero.html y tribunales.html) ----------
const cuadradosEn = (caja, total, conClase) =>
  caja.replaceChildren(...Array.from({ length: total }, (_, k) => el("i", conClase(k) ? { clase: conClase(k) } : {})));

// «¿Hay Presupuestos nuevos?»: una fila por ejercicio (orden para elaborarlos / ley de Presupuestos) y un
// pictograma con los reales decretos-ley (un cuadrado cada uno; los que conceden créditos, de color).
// S = informe.sin_presupuestos; e = { ejercicios, creditos, cuadros, proporcion?, anio? } (los elementos donde pintar).
// Devuelve false si no hay decretos-ley que dibujar (la tabla por ejercicio se pinta igualmente).
function pintarImagenSinPresupuestos(S, e) {
  const ordenes = S.ordenes_elaboracion;
  e.ejercicios.hidden = !ordenes.length;
  const marcada = (marca, texto) => [el("span", { clase: "vistazo-marca", texto: marca, "aria-hidden": "true" }), ` ${texto}`];
  const cabecera = ["Para", "Orden para elaborarlos", "Ley de Presupuestos"].map((t) => el("th", { scope: "col", texto: t }));
  const filas = ordenes.map((o) => {
    const ley = S.leyes.find((l) => String(l.ejercicio) === String(o.ejercicio));
    let celdaLey = []; // hay leyes, pero no la de este año: la celda queda vacía
    if (ley) celdaLey = marcada("✓", `publicada${ley.fecha ? ` · ${fechaMedia(ley.fecha)}` : ""}`);
    else if (!S.leyes.length) celdaLey = marcada("✗", "no publicada");
    return el("tr", {}, el("th", { scope: "row", texto: o.ejercicio }), el("td", {}, ...marcada("✓", fechaMedia(o.fecha))), el("td", {}, ...celdaLey));
  });
  e.ejercicios.replaceChildren(el("caption", { clase: "solo-lectores", texto: "Orden para elaborar los Presupuestos y ley de Presupuestos de cada año" }),
    el("thead", {}, el("tr", {}, ...cabecera)), el("tbody", {}, ...filas));

  e.creditos.hidden = !S.rdl;
  if (!S.rdl) return false;
  const ultimo = S.por_anio[S.por_anio.length - 1];
  cuadradosEn(e.cuadros, S.rdl, (k) => (k < S.rdl_con_creditos ? "" : "sin"));
  if (e.proporcion) e.proporcion.textContent = `${miles(S.rdl_con_creditos)} de los ${miles(S.rdl)} decretos-ley conceden créditos extraordinarios o suplementos de crédito: el gasto no previsto se aprueba norma a norma.`;
  if (e.anio) e.anio.textContent = ultimo ? `En ${ultimo.anio}, ${miles(ultimo.con_creditos)} de ${miles(ultimo.rdl)}.` : "";
  e.cuadros.setAttribute("aria-label", `${S.rdl} decretos-ley, ${S.rdl_con_creditos} con créditos.`);
  return true;
}

// Barra horizontal partida en tramos (dinero.html, «lo esencial»): cada tramo mide su parte del total, con su
// cifra y su porcentaje en la leyenda. tramos = [{ nombre, valor, tono (variable CSS, p. ej. "--s1"), cifra, porcentaje }].
// El ancho va en una propiedad CSS (--ancho) puesta desde aquí: la CSP no admite «style=» en el HTML.
function pintarBarraEsencial(caja, tramos, total, aria) {
  const visibles = tramos.filter((t) => t.valor > 0);
  const pista = el("div", { clase: "barra-esencial-pista", "aria-hidden": "true" }, ...visibles.map((t) => {
    const s = el("span", { clase: "barra-esencial-tramo" });
    s.style.setProperty("--ancho", (100 * t.valor) / total);
    s.style.setProperty("--tono", `var(${t.tono})`);
    return s;
  }));
  const leyenda = el("ul", { clase: "barra-esencial-leyenda", "aria-hidden": "true" }, ...visibles.map((t) => {
    const muestra = el("i", { clase: "barra-esencial-muestra" });
    muestra.style.setProperty("--tono", `var(${t.tono})`);
    return el("li", {}, muestra, el("strong", { texto: t.nombre }), ` ${t.cifra} · ${t.porcentaje}`);
  }));
  caja.setAttribute("role", "img");
  caja.setAttribute("aria-label", aria);
  caja.replaceChildren(pista, leyenda);
}

// «¿Cuánto tarda el Constitucional?»: un cuadrado por recurso o cuestión admitido (los que ya tienen sentencia, de
// color) y una regla con lo más rápido, la mediana y lo más lento. S = informe.sentencias_tc; e = { admisiones, cuadros,
// con, sin, regla, tick: {min, mediana, max}, rotulo: {min, mediana, max} } (los elementos donde pintar).
function pintarImagenTribunales(S, e) {
  if (!S || !S.admisiones) { e.admisiones.hidden = true; e.regla.hidden = true; return; }
  const sin = S.admisiones - S.admisiones_resueltas, d = S.dias;
  e.admisiones.hidden = false;
  cuadradosEn(e.cuadros, S.admisiones, (k) => (k < S.admisiones_resueltas ? "" : "vacia"));
  e.cuadros.setAttribute("aria-label", `${S.admisiones} recursos y cuestiones admitidos: ${S.admisiones_resueltas} con sentencia y ${sin} sin sentencia publicada.`);
  e.con.textContent = `con sentencia (${miles(S.admisiones_resueltas)})`;
  e.sin.textContent = `sin sentencia publicada (${miles(sin)})`;

  e.regla.hidden = !(d && d.n && d.max);
  if (e.regla.hidden) return;
  const poner = (clave, valor, texto) => {
    e.tick[clave].style.setProperty("--p", (100 * valor) / d.max);
    e.rotulo[clave].style.setProperty("--p", (100 * valor) / d.max);
    e.rotulo[clave].textContent = texto;
  };
  poner("min", d.min, `el más rápido: ${plural(d.min, "día", "días")}`);
  poner("mediana", d.mediana, `la mitad, ${plural(d.mediana, "día", "días")} o menos`);
  poner("max", d.max, `el más lento: ${plural(d.max, "día", "días")}`);
  e.regla.setAttribute("aria-label", `Días entre la admisión y la sentencia: el más rápido, ${d.min}; la mitad, ${d.mediana} o menos; el más lento, ${d.max}.`);
}

const graficosInforme = {};
const pct = (parte, total) => (total ? Math.round((100 * parte) / total) : 0);
const nombreMes = (m) => aFecha(`${m}-01`).toLocaleDateString("es-ES", { month: "long", year: "numeric" });
const unos = (x) => (Number.isInteger(x) ? miles(x) : `unos ${miles(Math.round(x))}`);

function nuevoGrafico(clave, lienzo, config) {
  if (graficosInforme[clave]) graficosInforme[clave].destroy();
  graficosInforme[clave] = new Chart(lienzo, config);
}

const leyendaArriba = () => ({ position: "top", align: "start", labels: { color: variable("--tinta"), boxWidth: 12, boxHeight: 12 } });
const ejeValores = (extra = {}) => ({ beginAtZero: true, ticks: { precision: 0, color: variable("--tinta-2"), ...extra }, grid: { color: variable("--linea") } });
const ejeNombres = () => ({ ticks: { color: variable("--tinta"), autoSkip: false }, grid: { display: false } });
const estrecho = () => window.matchMedia("(max-width: 560px)").matches; // el mismo corte que estilos.css
const enLineas = (texto, ancho = 18) => texto.split(" ").reduce((lineas, palabra) => {
  const ultima = lineas[lineas.length - 1];
  if (ultima && (ultima + " " + palabra).length <= ancho) lineas[lineas.length - 1] = `${ultima} ${palabra}`;
  else lineas.push(palabra);
  return lineas;
}, []);

const lista = (xs) => (xs.length > 1 ? `${xs.slice(0, -1).join(", ")} y ${xs[xs.length - 1]}` : xs.join(""));
const recortar = (texto, n = 140) => (texto.length > n ? `${texto.slice(0, n).replace(/\s+\S*$/, "")}…` : texto);
const mayuscula = (t) => t.charAt(0).toUpperCase() + t.slice(1);

let informeCargado;
async function cargarInforme() {
  if (informeCargado === undefined) {
    try { informeCargado = await cargarJson("informe.json"); } catch (e) { informeCargado = null; }
  }
  return informeCargado;
}

// ---------- Con umbral fijo: lo común a umbrales.html y «En un vistazo» (datos/umbrales.json) ----------
const UMBRAL_DIAS = 365;
const fechaNumerica = (iso) => (iso ? iso.split("-").reverse().join("/") : "");
const decimalEs = (n) => n.toLocaleString("es-ES", { maximumFractionDigits: 1 });
const textoMarcador = (encima) => (encima ? "Por encima del umbral" : "Por debajo del umbral");
const nombreOrgano = (f) => (f.organo === "CGPJ" ? "CGPJ" :
  `Tribunal Constitucional, tercio ${f.serie === "Gobierno y CGPJ" ? "del Gobierno y el CGPJ" : `del ${f.serie}`}`);

let umbralesCargados;
async function cargarUmbrales() {
  if (umbralesCargados === undefined) {
    try { umbralesCargados = await cargarJson("umbrales.json"); } catch (e) { umbralesCargados = null; }
  }
  return umbralesCargados;
}

// Las tres tarjetas de resumen {id, titulo, encima, cifra, serie}; null si la regla no tiene datos.
function tarjetaDecretos(D, hoy) {
  if (!D || !D.serie || !D.serie.length) return null;
  const anio = Number(hoy.slice(0, 4));
  const actual = (D.serie.find((f) => f.anio === anio) || { n: 0 }).n;
  const encima = D.serie.filter((f) => f.n > D.umbral);
  return { id: "decretos", titulo: "Decretos-ley al año", encima: D.encima, cifra: `${miles(actual)} en ${anio}`,
    serie: `${miles(encima.length)} de ${miles(D.serie.length)} años desde ${D.serie[0].anio}` };
}

function tarjetaOrganos(O) {
  if (!O || !O.filas || !O.filas.length) return null;
  const pendiente = O.filas.filter((f) => f.pendiente).sort((a, b) => b.dias_retraso - a.dias_retraso)[0];
  const pasadas = O.filas.filter((f) => !f.pendiente);
  const largas = pasadas.filter((f) => f.dias_retraso > UMBRAL_DIAS);
  return { id: "organos", titulo: "Renovación de órganos", encima: O.encima,
    cifra: pendiente ? `${plural(pendiente.dias_retraso, "día", "días")} sin renovar` : "Sin mandatos vencidos",
    serie: `${miles(largas.length)} de ${miles(pasadas.length)} renovaciones con más de un año de retraso` };
}

function tarjetaReglas(R) {
  if (!R || !R.filas || !R.filas.length) return null;
  const filas = R.filas, cerca = filas.filter((f) => f.cerca), ultima = filas[filas.length - 1];
  return { id: "reglas", titulo: "Ley electoral y elecciones", encima: R.encima,
    cifra: ultima.elecciones ? `${plural(ultima.dias_antes, "día", "días")} antes de unas generales` : "Sin elecciones después",
    serie: `${miles(cerca.length)} de ${miles(filas.length)} reformas desde ${filas[0].vigor.slice(0, 4)}` };
}

const tarjetasUmbral = (U) => (U ? [tarjetaDecretos(U.decretos, U.calculado), tarjetaOrganos(U.organos), tarjetaReglas(U.reglas)] : []).filter(Boolean);
