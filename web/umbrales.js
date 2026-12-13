/* El BOE en llano — con umbral fijo (umbrales.html): tres reglas medidas con el BOE y el Congreso, cada una con un
   umbral fijo y toda la serie histórica, de datos/umbrales.json (alerta/ en el repositorio; boe.exportar).
   Decisión del 05/12/2026: solo «por encima / por debajo del umbral», sin «alerta», «rojo» ni estado general.
   La ley electoral dice «a menos de un año / a un año o más»: ahí superar el umbral es quedarse por debajo en días.
   Usa lo común de app.js e informe.js (donde vive la carga de umbrales.json). */

"use strict";

const TRES_QUINTOS = 210;
const enlaceBoeId = (id) => el("a", { href: `https://www.boe.es/buscar/doc.php?id=${id}`, texto: id });

function marcador(id, encima, texto = textoMarcador(encima)) {
  const m = $(id);
  m.textContent = texto;
  m.className = `marcador-umbral ${encima ? "encima" : "debajo"}`;
}

function tablaUmbral(id, cabecera, filas) {
  $(id).replaceChildren(
    el("thead", {}, el("tr", {}, ...cabecera.map((c) => el("th", { texto: c })))),
    el("tbody", {}, ...filas.map((f) => el("tr", {}, ...f.map((c) => el("td", {}, c))))));
}

// Leyenda con una entrada más, en el azul de las barras que no pasan el umbral (la de la serie sale en el color de las que sí).
function leyendaConBajo(rotulo) {
  const base = leyendaArriba();
  base.labels.generateLabels = (chart) => {
    const hechas = Chart.defaults.plugins.legend.labels.generateLabels(chart);
    const barras = hechas.find((l) => l.datasetIndex === 0);
    if (!barras) return hechas;
    const bajo = { ...barras, text: rotulo, fillStyle: variable("--s1"), strokeStyle: variable("--s1"), datasetIndex: 0, hidden: false };
    barras.text = "Decretos-ley por encima del umbral";
    barras.fillStyle = barras.strokeStyle = variable("--s2");
    return [barras, bajo, ...hechas.filter((l) => l !== barras)];
  };
  // Pulsar en la leyenda no oculta nada: la entrada añadida no es una serie.
  base.onClick = () => {};
  return base;
}

// Barras con la serie y una línea discontinua con el umbral; en otro color las que marca `destaca`
// (por defecto, las que lo pasan).
function graficoUmbral(clave, etiquetas, valores, umbral, serie, horizontal = false, destaca = valores.map((v) => v > umbral), serieBajo = "") {
  const valoresEje = { ...ejeValores(), ticks: { precision: 0, color: variable("--tinta-2"), callback: (v) => miles(v) } };
  const nombresEje = { ticks: { color: variable("--tinta-2"), autoSkip: !horizontal, autoSkipPadding: 8, ...ticksConUltima(etiquetas) }, grid: { display: false } };
  nuevoGrafico(clave, $(clave), {
    data: { labels: etiquetas, datasets: [
      { type: "bar", label: serie, data: valores, order: 2, maxBarThickness: 22,
        backgroundColor: destaca.map((d) => variable(d ? "--s2" : "--s1")) },
      { type: "line", label: "Umbral", data: etiquetas.map(() => umbral), order: 1, borderColor: variable("--tinta-2"),
        borderDash: [6, 4], borderWidth: 1.5, pointRadius: 0 } ] },
    options: { indexAxis: horizontal ? "y" : "x", responsive: true, maintainAspectRatio: false,
      plugins: { legend: serieBajo ? leyendaConBajo(serieBajo) : leyendaArriba(),
        tooltip: { callbacks: { title: (items) => String(items[0].label).replace(/\*$/, ""), label: (c) => `${c.dataset.label}: ${decimalEs(c.parsed[horizontal ? "x" : "y"])}` } } },
      scales: horizontal ? { x: valoresEje, y: nombresEje } : { x: nombresEje, y: valoresEje } },
  });
}

// Una lista de años o casos: «: 1977, 1978.» o nada si está vacía (sin «: .»).
const listaAnios = (xs) => (xs.length ? `: ${xs.join(", ")}.` : ".");

// Cada bloque sin datos se queda oculto (devuelve false).
function pintarDecretos(D, hoy) {
  if (!D || !D.serie || !D.serie.length) return false;
  const anio = Number(hoy.slice(0, 4));
  const actual = (D.serie.find((f) => f.anio === anio) || { n: 0 }).n;
  const encima = D.serie.filter((f) => f.n > D.umbral);
  marcador("marcador-decretos", D.encima);
  $("esencial-decretos").textContent = `En ${anio} el BOE ha publicado ${plural(actual, "real decreto-ley", "reales decretos-ley")} ` +
    `(hasta el ${fechaNumerica(hoy)}). El umbral es de ${decimalEs(D.umbral)} al año.`;
  $("historia-decretos").textContent = `Desde ${D.serie[0].anio}, ${miles(encima.length)} de ${miles(D.serie.length)} años han pasado del umbral` +
    listaAnios(encima.map((f) => f.anio));
  if (window.Chart) graficoUmbral("grafico-umbral-decretos",
    marcarIncompleto($("grafico-umbral-decretos"), D.serie.map((f) => f.anio), D.serie[D.serie.length - 1].anio, hoy),
    D.serie.map((f) => f.n), D.umbral, "Decretos-ley", false, undefined, "Decretos-ley por debajo del umbral");
  tablaUmbral("tabla-umbral-decretos", ["Año", "Decretos-ley", "Números sin encontrar en el BOE"],
    [...D.serie].reverse().map((f) => [String(f.anio), miles(f.n), f.faltan.join(", ")]));
  $("decretos").hidden = false;
  return true;
}

function pintarOrganos(O) {
  if (!O || !O.filas || !O.filas.length) return false;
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
  return true;
}

function pintarReglas(R) {
  if (!R || !R.filas || !R.filas.length) return false;
  const filas = R.filas, cerca = filas.filter((f) => f.cerca), ultima = filas[filas.length - 1];
  const desde = filas[0].vigor.slice(0, 4);
  const v = ultima.votacion;
  // Mismo criterio que «Cómo se calculan»: una reforma de los últimos doce meses, a menos de un año de unas generales.
  marcador("marcador-reglas", R.encima, R.encima ? "A menos de un año" : "Ninguna en el último año");
  $("esencial-reglas").textContent = `La última reforma de la ley electoral, la ${ultima.norma}, entró en vigor el ${fechaNumerica(ultima.vigor)}` +
    (ultima.elecciones ? `: ${plural(ultima.dias_antes, "día", "días")} antes de las elecciones generales del ${fechaNumerica(ultima.elecciones)}.` : ", y no ha habido elecciones generales después.") +
    " El umbral es de un año." + (v ? ` Se aprobó con ${miles(v.a_favor)} votos a favor de 350.` : "");
  $("historia-reglas").textContent = `Desde ${desde}, ${miles(cerca.length)} de las ${miles(filas.length)} reformas de la ley electoral entraron en vigor a menos de un año de unas generales.`;
  const corta = (n) => n.replace(/^Ley Orgánica (\d+\/\d{4}).*/, "LO $1");
  if (window.Chart) graficoUmbral("grafico-umbral-reglas", filas.map((f) => corta(f.norma)), filas.map((f) => f.dias_antes ?? 0), UMBRAL_DIAS, "Días antes de las elecciones generales",
    false, filas.map((f) => f.cerca));
  tablaUmbral("tabla-umbral-reglas", ["Norma", "En vigor", "Elecciones siguientes", "Días antes", "Votación final (solo XV)"],
    [...filas].reverse().map((f) => [el("a", { href: `https://www.boe.es/buscar/doc.php?id=${f.id}`, texto: f.norma }),
      fechaNumerica(f.vigor), fechaNumerica(f.elecciones), f.dias_antes == null ? "" : miles(f.dias_antes),
      f.votacion ? el("a", { href: f.votacion.fuente, texto: `${miles(f.votacion.a_favor)} sí, ${miles(f.votacion.en_contra)} no ` +
        `(${f.votacion.a_favor >= TRES_QUINTOS ? "tres quintos o más" : "menos de tres quintos"})` }) : ""]));
  $("reglas").hidden = false;
  return true;
}

function pintarPaginaUmbrales(U) {
  const pintados = U ? [pintarDecretos(U.decretos, U.calculado), pintarOrganos(U.organos), pintarReglas(U.reglas)] : [];
  $("umbrales-sin-datos").hidden = pintados.some(Boolean);
}

window.PAGINA = {
  sinEdicion: true,
  preparar() { repintarAlCambiar(() => cargarUmbrales().then(pintarPaginaUmbrales)); },
  pintar() {
    cargarUmbrales().then(pintarPaginaUmbrales).then(irAlAncla);
  },
};
