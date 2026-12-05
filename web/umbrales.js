/* El BOE en llano — con umbral fijo (umbrales.html): tres reglas medidas con el BOE y el Congreso, cada una con un
   umbral fijo y toda la serie histórica, de datos/umbrales.json (alerta/ en el repositorio; boe.exportar).
   Decisión del 05/12/2026: solo «por encima / por debajo del umbral», sin «alerta», «rojo» ni estado general.
   Usa lo común de app.js e informe.js. */

"use strict";

const UMBRAL_DIAS = 365;
const TRES_QUINTOS = 210;
const fechaNumerica = (iso) => (iso ? iso.split("-").reverse().join("/") : "");
const decimalEs = (n) => n.toLocaleString("es-ES", { maximumFractionDigits: 1 });
const enlaceBoeId = (id) => el("a", { href: `https://www.boe.es/buscar/doc.php?id=${id}`, texto: id });
const textoMarcador = (encima) => (encima ? "Por encima del umbral" : "Por debajo del umbral");

function marcador(id, encima) {
  const m = $(id);
  m.textContent = textoMarcador(encima);
  m.className = `marcador-umbral ${encima ? "encima" : "debajo"}`;
}

function tablaUmbral(id, cabecera, filas) {
  $(id).replaceChildren(
    el("thead", {}, el("tr", {}, ...cabecera.map((c) => el("th", { texto: c })))),
    el("tbody", {}, ...filas.map((f) => el("tr", {}, ...f.map((c) => el("td", {}, c))))));
}

// Barras con la serie y una línea discontinua con el umbral; las barras que lo pasan, en otro color.
function graficoUmbral(clave, etiquetas, valores, umbral, serie, horizontal = false) {
  const valoresEje = { ...ejeValores(), ticks: { precision: 0, color: variable("--tinta-2"), callback: (v) => miles(v) } };
  const nombresEje = { ticks: { color: variable("--tinta-2"), autoSkip: !horizontal, autoSkipPadding: 8 }, grid: { display: false } };
  nuevoGrafico(clave, $(clave), {
    data: { labels: etiquetas, datasets: [
      { type: "bar", label: serie, data: valores, order: 2, maxBarThickness: 22,
        backgroundColor: valores.map((v) => variable(v > umbral ? "--s2" : "--s1")) },
      { type: "line", label: "Umbral", data: etiquetas.map(() => umbral), order: 1, borderColor: variable("--tinta-2"),
        borderDash: [6, 4], borderWidth: 1.5, pointRadius: 0 } ] },
    options: { indexAxis: horizontal ? "y" : "x", responsive: true, maintainAspectRatio: false,
      plugins: { legend: leyendaArriba(),
        tooltip: { callbacks: { label: (c) => `${c.dataset.label}: ${decimalEs(c.parsed[horizontal ? "x" : "y"])}` } } },
      scales: horizontal ? { x: valoresEje, y: nombresEje } : { x: nombresEje, y: valoresEje } },
  });
}

// Una lista de años o casos: «: 1977, 1978.» o nada si está vacía (sin «: .»).
const listaAnios = (xs) => (xs.length ? `: ${xs.join(", ")}.` : ".");

// Cada bloque sin datos se queda oculto y no sale en el resumen (devuelve null).
function pintarDecretos(D, hoy) {
  if (!D || !D.serie || !D.serie.length) return null;
  const anio = Number(hoy.slice(0, 4));
  const actual = (D.serie.find((f) => f.anio === anio) || { n: 0 }).n;
  const encima = D.serie.filter((f) => f.n > D.umbral);
  marcador("marcador-decretos", D.encima);
  $("esencial-decretos").textContent = `En ${anio} el BOE ha publicado ${plural(actual, "real decreto-ley", "reales decretos-ley")} ` +
    `(hasta el ${fechaNumerica(hoy)}). El umbral es de ${decimalEs(D.umbral)} al año.`;
  $("historia-decretos").textContent = `Desde ${D.serie[0].anio}, ${miles(encima.length)} de ${miles(D.serie.length)} años han pasado del umbral` +
    listaAnios(encima.map((f) => f.anio));
  if (window.Chart) graficoUmbral("grafico-umbral-decretos", D.serie.map((f) => f.anio), D.serie.map((f) => f.n), D.umbral, "Decretos-ley");
  tablaUmbral("tabla-umbral-decretos", ["Año", "Decretos-ley", "Números sin encontrar en el BOE"],
    [...D.serie].reverse().map((f) => [String(f.anio), miles(f.n), f.faltan.join(", ")]));
  $("decretos").hidden = false;
  return { id: "decretos", titulo: "Decretos-ley al año", encima: D.encima, cifra: `${miles(actual)} en ${anio}`,
    serie: `${miles(encima.length)} de ${miles(D.serie.length)} años desde ${D.serie[0].anio}` };
}

const nombreOrgano = (f) => (f.organo === "CGPJ" ? "CGPJ" :
  `Tribunal Constitucional, tercio ${f.serie === "Gobierno y CGPJ" ? "del Gobierno y el CGPJ" : `del ${f.serie}`}`);

function pintarOrganos(O) {
  if (!O || !O.filas || !O.filas.length) return null;
  const pendiente = O.filas.filter((f) => f.pendiente).sort((a, b) => b.dias_retraso - a.dias_retraso)[0];
  const pasadas = O.filas.filter((f) => !f.pendiente);
  const largas = pasadas.filter((f) => f.dias_retraso > UMBRAL_DIAS);
  marcador("marcador-organos", O.encima);
  $("esencial-organos").textContent = pendiente
    ? `${nombreOrgano(pendiente)}: el mandato venció el ${fechaNumerica(pendiente.fin_mandato)} y lleva ${plural(pendiente.dias_retraso, "día", "días")} sin renovarse. El umbral es de un año.`
    : "Ningún mandato del CGPJ ni del Tribunal Constitucional está vencido sin renovar. El umbral es de un año.";
  // Sin renovaciones pasadas, Math.min/max darían «Infinity»: se dice que aún no hay serie.
  $("historia-organos").textContent = pasadas.length
    ? `De las ${miles(pasadas.length)} renovaciones medidas desde ${Math.min(...pasadas.map((f) => Number(f.renovado.slice(0, 4))))}, ` +
      `${miles(largas.length)} llegaron con más de un año de retraso; ` +
      `la más larga, ${plural(Math.max(...pasadas.map((f) => f.dias_retraso)), "día", "días")}.`
    : "Todavía no hay renovaciones pasadas medidas con las que comparar.";
  const etiqueta = (f) => `${f.organo === "CGPJ" ? "CGPJ" : `TC, ${f.serie}`} (${f.fin_mandato.slice(0, 4)})`;
  if (window.Chart) graficoUmbral("grafico-umbral-organos", O.filas.map(etiqueta), O.filas.map((f) => f.dias_retraso), UMBRAL_DIAS, "Días de retraso", true);
  tablaUmbral("tabla-umbral-organos", ["Órgano", "Fin del mandato", "Renovado", "Días de retraso", "BOE"],
    O.filas.map((f) => [nombreOrgano(f), fechaNumerica(f.fin_mandato), f.renovado ? fechaNumerica(f.renovado) : "sin renovar",
      miles(f.dias_retraso), el("span", {}, ...(f.ids || []).flatMap((r, k) => (k ? [" ", enlaceBoeId(r)] : [enlaceBoeId(r)])))]));
  $("organos").hidden = false;
  return { id: "organos", titulo: "Renovación de órganos", encima: O.encima,
    cifra: pendiente ? `${plural(pendiente.dias_retraso, "día", "días")} sin renovar` : "Sin mandatos vencidos",
    serie: `${miles(largas.length)} de ${miles(pasadas.length)} renovaciones con más de un año de retraso` };
}

function pintarReglas(R) {
  if (!R || !R.filas || !R.filas.length) return null;
  const filas = R.filas, cerca = filas.filter((f) => f.cerca), ultima = filas[filas.length - 1];
  const desde = filas[0].vigor.slice(0, 4);
  const v = ultima.votacion;
  marcador("marcador-reglas", R.encima);
  $("esencial-reglas").textContent = `La última reforma de la ley electoral, la ${ultima.norma}, entró en vigor el ${fechaNumerica(ultima.vigor)}` +
    (ultima.elecciones ? `: ${plural(ultima.dias_antes, "día", "días")} antes de las elecciones generales del ${fechaNumerica(ultima.elecciones)}.` : ", y no ha habido elecciones generales después.") +
    " El umbral es de un año." + (v ? ` Se aprobó con ${miles(v.a_favor)} votos a favor de 350.` : "");
  $("historia-reglas").textContent = `Desde ${desde}, ${miles(cerca.length)} de las ${miles(filas.length)} reformas de la ley electoral entraron en vigor a menos de un año de unas generales.`;
  const corta = (n) => n.replace(/^Ley Orgánica (\d+\/\d{4}).*/, "LO $1");
  if (window.Chart) graficoUmbral("grafico-umbral-reglas", filas.map((f) => corta(f.norma)), filas.map((f) => f.dias_antes ?? 0), UMBRAL_DIAS, "Días antes de las elecciones generales");
  tablaUmbral("tabla-umbral-reglas", ["Norma", "En vigor", "Elecciones siguientes", "Días antes", "Votación final (solo XV)"],
    [...filas].reverse().map((f) => [el("a", { href: `https://www.boe.es/buscar/doc.php?id=${f.id}`, texto: f.norma }),
      fechaNumerica(f.vigor), fechaNumerica(f.elecciones), f.dias_antes == null ? "" : miles(f.dias_antes),
      f.votacion ? el("a", { href: f.votacion.fuente, texto: `${miles(f.votacion.a_favor)} sí, ${miles(f.votacion.en_contra)} no ` +
        `(${f.votacion.a_favor >= TRES_QUINTOS ? "tres quintos o más" : "menos de tres quintos"})` }) : ""]));
  $("reglas").hidden = false;
  return { id: "reglas", titulo: "Ley electoral y elecciones", encima: R.encima,
    cifra: ultima.elecciones ? `${plural(ultima.dias_antes, "día", "días")} antes de unas generales` : "Sin elecciones después",
    serie: `${miles(cerca.length)} de ${miles(filas.length)} reformas desde ${desde}` };
}

function pintarResumen(tarjetas) {
  $("resumen-umbrales").replaceChildren(...tarjetas.filter(Boolean).map((t) => el("a", { href: `#${t.id}`, clase: "tarjeta-umbral" },
    el("span", { clase: "tarjeta-umbral-titulo", texto: t.titulo }),
    el("strong", { texto: t.cifra }),
    el("span", { clase: `marcador-umbral ${t.encima ? "encima" : "debajo"}`, texto: textoMarcador(t.encima) }),
    el("span", { clase: "tarjeta-umbral-serie", texto: `En toda la serie: ${t.serie}` }))));
}

let umbralesCargados;
async function cargarUmbrales() {
  if (umbralesCargados === undefined) {
    try { umbralesCargados = await cargarJson("umbrales.json"); } catch (e) { umbralesCargados = null; }
  }
  return umbralesCargados;
}

function pintarPaginaUmbrales(U) {
  const tarjetas = U ? [pintarDecretos(U.decretos, U.calculado), pintarOrganos(U.organos), pintarReglas(U.reglas)] : [];
  $("umbrales-sin-datos").hidden = tarjetas.some(Boolean);
  pintarResumen(tarjetas);
}

window.PAGINA = {
  sinEdicion: true,
  preparar() { repintarAlCambiar(() => cargarUmbrales().then(pintarPaginaUmbrales)); },
  pintar() {
    pintarEtiquetaLegislatura();
    cargarUmbrales().then(pintarPaginaUmbrales).then(irAlAncla);
  },
};
