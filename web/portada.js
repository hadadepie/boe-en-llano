/* El BOE en llano — portada (index.html): primero la semana (cifra, cuadrados por tema y las normas
   destacadas), «¿Quién decidió?» y, al final, enlaces a lo de toda la legislatura. El embudo,
   «La semana en datos» y qué ha pasado con normas anteriores están en «Explorar». Usa lo común de app.js. */

"use strict";

const NUM_DESTACADAS = 3;

// Hasta tres que afectan a mucha gente; si no llegan, se completa con las siguientes por relevancia
// (nunca las de gestión interna ni las autonómicas, que solo valen en su comunidad) y el título lo dice.
// Precios del tabaco: publicación semanal rutinaria que abría el 36 % de las semanas; no se destaca (sigue en listas y buscador).
function esRutinaTabaco(n) {
  return /Comisionado para el Mercado de Tabacos/i.test(n.titulo || "");
}

function elegirDestacadas(normas) {
  const candidatas = normas.filter((n) => !esAutonomica(n) && !esRutinaTabaco(n) && n.impacto !== "Técnico" && n.impacto !== "Subvención").sort(porRelevancia);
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
    : [el("p", { clase: "ayuda", texto: `${mayusculaInicial(cuandoEdicion())} no hay normas que afecten a la ciudadanía o a grupos concretos: todo es gestión interna o reparto de dinero a entidades concretas.` })]));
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
  // Una sola tarjeta (13/12/2026): leyes y decretos-ley; dinero y tribunales quedan en el menú y en «La legislatura».
  let texto = `de las Cortes; del Gobierno, ${plural(C.rdl, "real decreto-ley", "reales decretos-ley")} y ${plural(C.rd, "real decreto", "reales decretos")}.`;
  if (L) {
    const sinVoto = decretosSinVotacion(estado.indice);
    const pendientes = !sinVoto ? "" : sinVoto === 1 ? " De otro aún no hay votación publicada." : ` De otros ${miles(sinVoto)} aún no hay votación publicada.`;
    texto += ` ${miles(L.convalidado)} convalidados de los reales decretos-ley votados en el Congreso; ${miles(L.derogado)} derogados.${pendientes}`;
  }
  $("t-informes").textContent = `La legislatura en cifras, desde el ${fechaMedia(C.desde)}`;
  $("informes-lista").replaceChildren(tarjetaCifra("legislatura.html#informe", plural(C.leyes, "ley", "leyes"), texto, "La legislatura"));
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
// Busca palabras del titular, el identificador BOE y el número oficial (33/2020) en todas las normas de todas las semanas (datos/buscar.json,
// que solo se descarga al empezar a escribir). Sin tildes ni mayúsculas; todas las palabras
// deben aparecer. Sin equivalencias, los resultados salen de la más reciente a la más antigua; con ellas, primero
// las normas con las palabras escritas, luego las de la expresión del BOE y al final las que solo las contienen
// dentro de otra palabra, cada grupo de la más reciente a la más antigua. Con un año suelto (2026), dentro de cada
// grupo van antes las normas cuyo titular lo lleva: el identificador y el número oficial llevan el de publicación.
// Si la consulta lleva una palabra corriente de EQUIVALENCIAS (equivalencias.js), se busca también cómo lo
// escribe el BOE y el resultado lo dice. Sin equivalencia, la búsqueda es solo la literal.

const MAX_RESULTADOS = 25;
let busquedaDatos = null; // promesa de [{ fila, texto, palabras }]

const PALABRAS_VACIAS = new Set(["a", "al", "de", "del", "el", "en", "la", "las", "los", "para", "por", "un", "una", "y"]);

const sinTildes = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

// « palabra palabra »: solo letras y números, con espacio delante, para comparar desde el inicio de palabra.
const enPalabras = (s) => ` ${sinTildes(s).replace(/[^a-z0-9]+/g, " ").trim()} `;

const ES_ANO = /^(19|20)\d{2}$/;
const SIN_SINGULAR = new Set(["interes", "medicinas"]);

// Singular aproximado, solo para lo que se escribe y para `dice` (no para titulares ni `boe`): «permisos» → «permiso»,
// «alquileres» → «alquiler». Se quedan como están las palabras de hasta tres letras, «interés» (daría «inter») y
// «medicinas» («medicina» es la carrera o la especialidad, no los medicamentos).
function singular(p) {
  return p.length <= 3 || SIN_SINGULAR.has(p) ? p : p.replace(/([lnrj]|[ai]d)es$/, "$1").replace(/([aeot])s$/, "$1");
}

const raices = (s) => ` ${enPalabras(s).trim().split(" ").map(singular).join(" ")} `;

function filaBuscable(fila) {
  const texto = `${fila[2]} ${fila[0]} ${fila[5] || ""}`;
  return { fila, texto: sinTildes(texto), palabras: enPalabras(texto), titular: sinTildes(fila[2]) };
}

function cargarBusqueda() {
  if (!busquedaDatos) {
    busquedaDatos = cargarIndiceBusqueda()
      .then((filas) => filas.map(filaBuscable))
      .catch((error) => { busquedaDatos = null; throw error; });
  }
  return busquedaDatos;
}

// Equivalencias que tocan a la consulta: [{ cubre: palabras de la consulta que sustituye, boe: [{ expresion, clave }] }].
function equivalenciasDe(consulta) {
  const utiles = enPalabras(consulta).trim().split(" ").filter((p) => p && !PALABRAS_VACIAS.has(p));
  const seguidas = ` ${utiles.map(singular).join(" ")} `; // el singular solo sirve para reconocer la equivalencia
  const tocan = EQUIVALENCIAS.flatMap(({ dice, boe }) => dice.map(raices).filter((d) => seguidas.includes(d)).map((d) => ({ d, boe })));
  return {
    utiles,
    // Si coinciden «subida sueldo» y «sueldo», vale solo la frase larga.
    aplicables: tocan.filter(({ d }) => !tocan.some((otra) => otra.d !== d && otra.d.includes(d)))
      .map(({ d, boe }) => ({ cubre: d.trim().split(" "), boe: boe.map((expresion) => ({ expresion, clave: enPalabras(expresion).trimEnd() })) })),
  };
}

// { filas, equivalencias, porAno } o null si no hay nada que buscar. Con equivalencias, singular y plural dan lo mismo y
// van primero las normas que llevan las palabras escritas, luego las que llevan la expresión del BOE y al final las
// que solo las contienen dentro de otra palabra («paro» en «amparo»). `equivalencias`: las que han traído alguna norma.
function buscarNormas(lista, consulta) {
  const palabras = sinTildes(consulta).split(/\s+/).filter((p) => p.length >= 2);
  if (!palabras.length) return null;
  const { utiles, aplicables } = equivalenciasDe(consulta);
  const anos = palabras.filter((p) => ES_ANO.test(p));
  // El año cuenta como número suelto del titular, no como parte de «2951/2025».
  const sueltos = anos.map((a) => new RegExp(`(^|[^0-9/])${a}($|[^0-9/])`));
  // Dentro de cada grupo (orden estable), primero las que llevan los años en el titular y `puedeSubir`.
  // `porAno`: si las hay, ya no salen solo por fecha.
  const resultado = (grupos, equivalencias, puedeSubir = () => true) => {
    let porAno = false;
    const filas = grupos.flatMap((grupo) => {
      const conAno = new Set(sueltos.length ? grupo.filter((x) => puedeSubir(x) && sueltos.every((a) => a.test(x.titular))) : []);
      porAno = porAno || conAno.size > 0;
      return [...conAno, ...grupo.filter((x) => !conAno.has(x))];
    }).map((x) => x.fila);
    return { filas, equivalencias, porAno };
  };
  // Las palabras de la equivalencia se buscan en singular; las demás, tal como se escriben y, además,
  // en singular solo como palabra entera («tres» no puede quedarse en «tr»).
  const propias = new Set(aplicables.flatMap((e) => e.cubre));
  const contiene = (x, p) => {
    if (!aplicables.length) return x.texto.includes(p);
    const s = singular(p);
    return propias.has(s) ? x.texto.includes(s) : x.texto.includes(p) || x.palabras.includes(` ${s} `);
  };
  const literales = lista.filter((x) => palabras.every((p) => contiene(x, p)));
  if (!aplicables.length) return resultado([literales], []);

  const lleva = (x, p) => {
    const s = singular(p);
    return propias.has(s) ? x.palabras.includes(` ${s}`) : x.palabras.includes(` ${p}`) || x.palabras.includes(` ${s} `);
  };
  const enteras = literales.filter((x) => utiles.every((p) => lleva(x, p)));
  const yaEstan = new Set(enteras);
  const usadas = new Set();
  const equivalentes = lista.filter((x) => {
    if (yaEstan.has(x)) return false;
    const halladas = aplicables.map((e) => ({ cubre: e.cubre, boe: e.boe.filter((b) => x.palabras.includes(b.clave)) })).filter((e) => e.boe.length);
    const cubiertas = new Set(halladas.flatMap((e) => e.cubre));
    if (!halladas.length || !utiles.every((p) => cubiertas.has(singular(p)) || lleva(x, p))) return false;
    halladas.forEach((e) => e.boe.forEach((b) => usadas.add(b.expresion)));
    return true;
  });
  if (!equivalentes.length) return resultado([literales], [], (x) => yaEstan.has(x)); // nada que añadir: por fecha
  equivalentes.forEach((x) => yaEstan.add(x));
  const dentro = literales.filter((x) => !yaEstan.has(x));
  return resultado([enteras, equivalentes, dentro], [...usadas]);
}

function textoCuenta(total, equivalencias, porAno) {
  const cuantas = equivalencias.length || porAno ? MAX_RESULTADOS : `las ${MAX_RESULTADOS} más recientes`;
  const cuenta = total > MAX_RESULTADOS
    ? `${miles(total)} normas coinciden; se muestran ${cuantas}. Añade otra palabra para afinar.`
    : `${plural(total, "norma coincide", "normas coinciden")}.`;
  return cuenta + (equivalencias.length ? ` También se ha buscado: ${equivalencias.join(", ")}.` : "");
}

// buscar.json no trae ámbito, tipo ni recorrido: la tarjeta sale sin ellos.
function filaResultado([id, fecha, titularNorma, indiceTema, impacto]) {
  return el("li", {}, tarjetaNorma({ id, fecha, impacto, titular: titularNorma, titulo: titularNorma, tema: estado.indice.temas[indiceTema] }));
}

function prepararBuscador() {
  const campo = $("q");
  const panel = $("resultados");
  const cuenta = $("resultados-cuenta");
  let turno = 0;
  const ocultar = () => { panel.hidden = true; cuenta.replaceChildren(); };
  // El recuento es la región que se anuncia (aria-live), y un lector no anuncia lo que ya está escrito cuando
  // aparece: si la sección estaba oculta, se muestra vacía y el texto llega un instante después.
  const anunciar = (mio, ...contenido) => {
    if (!panel.hidden) { cuenta.replaceChildren(...contenido); return; }
    panel.hidden = false;
    setTimeout(() => { if (mio === turno) cuenta.replaceChildren(...contenido); }, 100);
  };
  const buscar = async () => {
    const consulta = campo.value.trim();
    const mio = ++turno;
    if (consulta.length < 2) { ocultar(); return; }
    let lista;
    try {
      lista = await cargarBusqueda();
    } catch (error) {
      console.warn(error);
      if (mio !== turno) return;
      anunciar(mio, "No se ha podido cargar el buscador. Inténtalo de nuevo más tarde.");
      $("resultados-lista").replaceChildren();
      return;
    }
    if (mio !== turno) return; // ya se ha escrito otra cosa
    const resultado = buscarNormas(lista, consulta);
    if (resultado === null) { ocultar(); return; }
    const { filas: encontradas, equivalencias, porAno } = resultado;
    if (!encontradas.length) {
      anunciar(mio,
        "No hay ninguna norma con eso entre las publicadas aquí. Ojo: la web solo recoge las normas generales " +
        "(sección I del BOE) desde el 17/08/2023, así que no encontrarla no significa que no exista ni que sea falsa. " +
        "Puedes comprobarla en el buscador oficial: ",
        el("a", { href: "https://www.boe.es/buscar/", target: "_blank", rel: "noopener" }, "boe.es"), ".");
    } else anunciar(mio, textoCuenta(encontradas.length, equivalencias, porAno));
    $("resultados-lista").replaceChildren(...encontradas.slice(0, MAX_RESULTADOS).map(filaResultado));
  };
  campo.addEventListener("input", buscar);
  campo.addEventListener("focus", () => { cargarBusqueda().catch(() => {}); }, { once: true });
  campo.addEventListener("keydown", (e) => { if (e.key === "Escape") { campo.value = ""; buscar(); } });
  $("buscador").addEventListener("submit", (e) => e.preventDefault());
}

// El buscador de la portada está siempre a la vista. Si se llega con ?q= (el del menú, en cualquier
// página, o el de «Explorar»): se rellena el campo y se busca; sin palabras, se deja el cursor en él.
function buscarDesdeUrl() {
  const consulta = new URLSearchParams(location.search).get("q");
  if (consulta === null) return;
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
