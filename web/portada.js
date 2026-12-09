/* El BOE en llano — portada (index.html): primero la semana (cifra, cuadrados por tema y las normas
   destacadas), «¿Quién decidió?» y, al final, enlaces a lo de toda la legislatura. El embudo,
   «La semana en datos» y qué ha pasado con normas anteriores están en «Explorar». Usa lo común de app.js. */

"use strict";

const NUM_DESTACADAS = 3;

// Hasta tres que afectan a mucha gente; si no llegan, se completa con las siguientes por relevancia
// (nunca las de gestión interna ni las autonómicas, que solo valen en su comunidad) y el título lo dice.
function elegirDestacadas(normas) {
  const candidatas = normas.filter((n) => !esAutonomica(n) && n.impacto !== "Técnico").sort(porRelevancia);
  const directas = candidatas.filter((n) => n.impacto === "Directo").slice(0, NUM_DESTACADAS);
  const resto = candidatas.filter((n) => !directas.includes(n)).slice(0, NUM_DESTACADAS - directas.length);
  return {
    destacadas: [...directas, ...resto],
    titulo: directas.length === NUM_DESTACADAS ? "Las que afectan a mucha gente" : "Lo más destacado",
  };
}

// ---------- La semana: titular, cuadrados y normas destacadas ----------

function titularSemana(normas, cuando) {
  const directas = normas.filter((n) => n.impacto === "Directo").length;
  const autonomicas = normas.filter(esAutonomica);
  const deEllas = autonomicas.length ? `, de ellas ${autonomicas.length} solo de una comunidad` : "";
  const muchaGente = autonomicas.length
    ? `De todas, ${directas ? plural(directas, "afecta", "afectan") : "ninguna afecta"} a mucha gente`
    : `${directas ? plural(directas, "afecta", "afectan") : "Ninguna afecta"} a mucha gente`;
  return `${plural(normas.length, "norma", "normas")} ${cuando}${deEllas}. ${muchaGente}`;
}

function pintarSemana() {
  const e = edicionActual();
  const normas = estado.normas;
  const total = e.resumen.total_publicaciones;
  const autonomicas = normas.filter(esAutonomica);
  const estatales = normas.filter((n) => !esAutonomica(n));
  $("titular-semana").textContent = titularSemana(normas, cuandoEdicion());
  $("semana-resumen").textContent = `De ${plural(total, "publicación", "publicaciones")} del BOE.` +
    (normas.length ? " Toca un cuadrado para leer su ficha." : "") + " «A quién afecta» es una estimación.";
  $("mosaico-seccion").hidden = !normas.length;
  $("mosaico-estatal-titulo").hidden = !autonomicas.length || !estatales.length; // sin estatales, un título sin cuadrados
  $("mosaico-autonomico").hidden = !autonomicas.length;
  pintarMosaicoPorTema(estatales, { contenedor: $("mosaico"), leyenda: $("mosaico-leyenda"), nivel: autonomicas.length ? "h3" : "h2" });
  pintarMosaicoPorComunidad(autonomicas, { contenedor: $("mosaico-ccaa"), nivel: "h3" });
}

function urlExplorar(filtro, valor) {
  const url = new URL(urlPagina("datos.html"), location.href);
  if (filtro) url.searchParams.set(filtro, valor);
  url.hash = "normas";
  return `${url.pathname.split("/").pop()}${url.search}${url.hash}`;
}

function pintarDestacadas() {
  const normas = estado.normas;
  const { destacadas, titulo } = elegirDestacadas(normas);
  const directas = normas.filter((n) => n.impacto === "Directo").length;
  $("t-destacadas").textContent = titulo;
  $("t-destacadas").hidden = !destacadas.length;
  $("destacadas").replaceChildren(...(destacadas.length ? destacadas.map((n) => tarjetaNorma(n, { largo: true }))
    : [el("p", { clase: "ayuda", texto: `${mayusculaInicial(cuandoEdicion())} no hay normas que afecten a la ciudadanía o a grupos concretos: todo es gestión interna.` })]));
  $("destacadas-enlaces").replaceChildren(...[
    directas > NUM_DESTACADAS ? el("a", { href: urlExplorar("impacto", "Directo"), texto: `Ver las ${miles(directas)} que afectan a mucha gente →` }) : null,
    normas.length ? el("a", { href: urlExplorar(), texto: normas.length === 1 ? "Ver la norma con filtros →" : `Ver las ${miles(normas.length)} con filtros →` }) : null,
  ].filter(Boolean));
}

// ---------- La legislatura en cifras ----------
// Cuatro cifras de toda la legislatura (indice.cifras_legislatura, sacado de informe.json), cada
// una enlazada a su bloque. Sin datos, quedan los enlaces fijos de index.html.

function tarjetaCifra(href, cifra, texto, enlace) {
  return el("li", {}, el("a", { clase: "tarjeta-cifra", href },
    el("strong", { clase: "cifra-grande", texto: cifra }),
    el("span", { clase: "cifra-texto", texto }),
    el("span", { clase: "cifra-enlace", texto: `${enlace} →` })));
}

function pintarCifrasLegislatura() {
  const C = estado.indice.cifras_legislatura;
  if (!C || !C.leyes) return;
  const L = (estado.indice.legislatura || {}).resumen;
  const tarjetas = [
    tarjetaCifra("legislatura.html#informe", plural(C.leyes, "ley", "leyes"),
      `de las Cortes; del Gobierno, ${plural(C.rdl, "real decreto-ley", "reales decretos-ley")} y ${plural(C.rd, "real decreto", "reales decretos")}.`,
      "Quién decidió"),
  ];
  if (L) {
    const sinVoto = decretosSinVotacion(estado.indice);
    const pendientes = !sinVoto ? "" : sinVoto === 1 ? " De otro aún no hay votación publicada." : ` De otros ${miles(sinVoto)} aún no hay votación publicada.`;
    tarjetas.push(tarjetaCifra("legislatura.html#legislatura", `${miles(L.convalidado)} convalidados`,
      `de los reales decretos-ley votados en el Congreso; ${miles(L.derogado)} derogados.${pendientes}`, "Los decretos-ley"));
  }
  if (C.leyes_presupuestos === 0) {
    tarjetas.push(tarjetaCifra("dinero.html", "Ninguna ley de Presupuestos",
      "en la legislatura: siguieron prorrogados los de 2023.", "El dinero público"));
  } else {
    tarjetas.push(tarjetaCifra("dinero.html", "El dinero", "de dónde sale el dinero público y a dónde va.", "El dinero público"));
  }
  const tc = C.sentencias_tc;
  tarjetas.push(tc.sentencias
    ? tarjetaCifra("tribunales.html", plural(tc.nulidad, "vez", "veces"),
      `declaró el Constitucional la nulidad, total o parcial, de lo juzgado en ${plural(tc.sentencias, "sentencia", "sentencias")} sobre normas.`, "Los tribunales")
    : tarjetaCifra("tribunales.html", "Los tribunales", "qué normas se recurren y qué decidió el Constitucional.", "Los tribunales"));
  $("t-informes").textContent = `La legislatura en cifras, desde el ${fechaMedia(C.desde)}`;
  $("informes-lista").replaceChildren(...tarjetas);
  $("informes-lista").closest("nav").classList.add("informes-cifras");
  $("informes-capas").hidden = false; // «Detalle y fuente» de esas cifras (index.html)
}

// ---------- ¿Quién decidió? ----------
// Cuántas normas de la semana se votaron en el Parlamento y cuántas decidió el Gobierno u otro
// órgano; cada fila enlaza a «Explorar» con ese filtro. Las decisiones de tribunales van aparte,
// con una línea que explica por qué están entre las normas generales (sección I del BOE).

function enlaceDecision(d, texto) {
  return el("a", { href: urlExplorar("decision", d), texto });
}

function textoDecision(d, delGrupo) {
  const forma = delGrupo.length === 1 ? 0 : 1;
  // Real decreto-ley: «pendiente de convalidar» solo si todos siguen en plazo; si no, «sin votación conocida».
  const enPlazo = d === "pendiente" && delGrupo.every((x) => (x.congreso || {}).estado === "pendiente de votación");
  return (enPlazo ? DECISION[d].enPlazo : DECISION[d].corto)[forma];
}

function pintarDecisiones() {
  const normas = estado.normas;
  const filas = estado.indice.decisiones
    .filter((d) => d !== "tribunal")
    .map((d) => ({ d, delGrupo: normas.filter((x) => x.decision === d) }))
    .filter((f) => f.delGrupo.length > 0 || f.d === "votada"); // «0 se votaron» también es una respuesta
  const tribunales = normas.filter((x) => x.decision === "tribunal").length;
  $("decisiones").hidden = !normas.length;
  pintarDecisionesEsencial(normas, filas);
  if (!normas.length) return;
  $("decisiones").replaceChildren(...[
    el("p", { clase: "embudo-etiqueta" }, "De las ", el("strong", { texto: miles(normas.length) }), " normas generales de la semana:"),
    el("ul", { clase: "embudo-leyenda decisiones-lista" }, ...filas.map(({ d, delGrupo }) =>
      el("li", {}, el("strong", { texto: miles(delGrupo.length) }), " ", enlaceDecision(d, textoDecision(d, delGrupo))))),
    tribunales ? el("p", { clase: "decisiones-aparte" },
      el("strong", { texto: miles(tribunales) }), " ",
      enlaceDecision("tribunal", DECISION.tribunal.corto[tribunales === 1 ? 0 : 1]),
      ". No vienen del Gobierno ni del Parlamento: el BOE las publica entre las disposiciones generales porque se refieren a leyes o normas (admitir un recurso contra ellas, anularlas…).") : null,
  ].filter(Boolean));
}

// Lo esencial: una o dos frases con las mismas cifras de la lista (votadas, del Gobierno sin votación y,
// si hay, decretos-ley pendientes), con los textos de DECISION, y «El resto: …» para que las cifras sumen
// el total de la semana. La lista entera va en «Detalle y fuente».
function pintarDecisionesEsencial(normas, filas) {
  if (!normas.length) {
    $("decisiones-esencial").textContent = `${mayusculaInicial(cuandoEdicion())}${cuandoEdicion() === "esta semana" ? " todavía" : ""} no hay normas generales publicadas.`;
    return;
  }
  const fila = (d) => filas.find((f) => f.d === d);
  const frase = (f) => `${miles(f.delGrupo.length)} ${textoDecision(f.d, f.delGrupo)}`;
  const votada = fila("votada"), gobierno = fila("gobierno"), pendiente = fila("pendiente");
  const resto = [
    ["autonomica", "norma autonómica (no recogemos sus votaciones)", "normas autonómicas (no recogemos sus votaciones)"],
    ["tribunal", "decisión de un tribunal", "decisiones de tribunales"],
    ["otra", "de otro tipo", "de otro tipo"],
  ].map(([d, uno, varios]) => [normas.filter((x) => x.decision === d).length, uno, varios])
    .filter(([n]) => n).map(([n, uno, varios]) => plural(n, uno, varios));
  $("decisiones-esencial").textContent =
    `De las ${miles(normas.length)} normas generales de la semana, ${frase(votada)}` +
    (gobierno ? ` y ${frase(gobierno)}.` : ".") +
    (pendiente ? ` Además, ${frase(pendiente)}.` : "") +
    (resto.length ? ` El resto: ${resto.length > 1 ? `${resto.slice(0, -1).join(", ")} y ${resto[resto.length - 1]}` : resto[0]}.` : "");
}

// ---------- Buscador ----------
// Busca palabras del titular en todas las normas de todas las semanas (datos/buscar.json,
// que solo se descarga al empezar a escribir). Sin tildes ni mayúsculas; todas las palabras
// deben aparecer. Los resultados salen de la más reciente a la más antigua.

const MAX_RESULTADOS = 25;
let busquedaDatos = null; // promesa de [{ fila, texto }]

const sinTildes = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

function cargarBusqueda() {
  if (!busquedaDatos) {
    busquedaDatos = cargarIndiceBusqueda()
      .then((filas) => filas.map((fila) => ({ fila, texto: sinTildes(fila[2]) })))
      .catch((error) => { busquedaDatos = null; throw error; });
  }
  return busquedaDatos;
}

function buscarNormas(lista, consulta) {
  const palabras = sinTildes(consulta).split(/\s+/).filter((p) => p.length >= 2);
  if (!palabras.length) return null;
  return lista.filter((x) => palabras.every((p) => x.texto.includes(p))).map((x) => x.fila);
}

// buscar.json no trae ámbito, tipo ni recorrido: la tarjeta sale sin ellos.
function filaResultado([id, fecha, titularNorma, indiceTema, impacto]) {
  return el("li", {}, tarjetaNorma({ id, fecha, impacto, titular: titularNorma, titulo: titularNorma, tema: estado.indice.temas[indiceTema] }));
}

function prepararBuscador() {
  const campo = $("q");
  const panel = $("resultados");
  let turno = 0;
  const buscar = async () => {
    const consulta = campo.value.trim();
    const mio = ++turno;
    if (consulta.length < 2) { panel.hidden = true; return; }
    let lista;
    try {
      lista = await cargarBusqueda();
    } catch (error) {
      console.warn(error);
      panel.hidden = false;
      $("resultados-cuenta").textContent = "No se ha podido cargar el buscador. Inténtalo de nuevo más tarde.";
      $("resultados-lista").replaceChildren();
      return;
    }
    if (mio !== turno) return; // ya se ha escrito otra cosa
    const encontradas = buscarNormas(lista, consulta);
    if (encontradas === null) { panel.hidden = true; return; }
    panel.hidden = false;
    $("resultados-cuenta").textContent = !encontradas.length
      ? "Ninguna norma coincide. Prueba con otra palabra (solo se busca en los titulares)."
      : encontradas.length > MAX_RESULTADOS
        ? `${miles(encontradas.length)} normas coinciden; se muestran las ${MAX_RESULTADOS} más recientes. Añade otra palabra para afinar.`
        : `${plural(encontradas.length, "norma coincide", "normas coinciden")}.`;
    $("resultados-lista").replaceChildren(...encontradas.slice(0, MAX_RESULTADOS).map(filaResultado));
  };
  campo.addEventListener("input", buscar);
  campo.addEventListener("focus", () => { cargarBusqueda().catch(() => {}); }, { once: true });
  campo.addEventListener("keydown", (e) => { if (e.key === "Escape") { campo.value = ""; buscar(); } });
  $("buscador").addEventListener("submit", (e) => e.preventDefault());
}

// El buscador de la portada solo se ve si se llega con ?q= (el del menú, en cualquier página, o el de
// «Explorar»): se rellena el campo y se busca; sin palabras, se deja el cursor en él.
function buscarDesdeUrl() {
  const consulta = new URLSearchParams(location.search).get("q");
  if (consulta === null) return;
  $("buscador").hidden = false;
  $("q").value = consulta;
  if (consulta) $("q").dispatchEvent(new Event("input"));
  else $("q").focus();
}

// ---------- Bienvenida ----------
// Una línea para quien llega por primera vez; al cerrarla no vuelve (preferencia en el navegador).

const CLAVE_BIENVENIDA = "boe-en-llano:bienvenida-cerrada";

function prepararBienvenida() {
  const caja = $("bienvenida");
  let cerrada = false;
  try { cerrada = localStorage.getItem(CLAVE_BIENVENIDA) === "1"; } catch (error) { /* sin almacenamiento: se muestra siempre */ }
  caja.hidden = cerrada;
  $("cerrar-bienvenida").addEventListener("click", () => {
    caja.hidden = true;
    try { localStorage.setItem(CLAVE_BIENVENIDA, "1"); } catch (error) { /* no se pudo recordar */ }
  });
}

window.PAGINA = {
  preparar() { prepararBienvenida(); prepararBuscador(); buscarDesdeUrl(); },
  pintar() {
    pintarSemana();
    pintarDestacadas();
    pintarDecisiones();
    pintarCifrasLegislatura();
  },
};
