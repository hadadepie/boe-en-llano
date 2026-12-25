/* El BOE en llano — código común a la portada (index.html) y a la página de
   datos (datos.html).
   Carga los datos por partes (generados por `python -m boe.exportar`):
   - datos/indice.json al empezar (ediciones, recuentos, legislatura),
   - datos/semanas/<semana>.json para la edición que se ve,
   - datos/normas/<id>.json solo al abrir una ficha (preámbulo completo y el
     antes y el después).
   Cada página define window.PAGINA = { pintar() } y este archivo hace el resto:
   cabecera, cambio de edición y la ficha en cuatro preguntas. Una página con
   PAGINA.sinEdicion (la legislatura) solo carga el índice y se pinta.
   Todo texto que viene de los datos se inserta con textContent (nunca innerHTML). */

"use strict";

const estado = {
  indice: null,
  edicion: null,     // id de la semana elegida, p. ej. "2026-S47"
  normas: [],        // normas de la edición elegida
  leyendaDV: null,   // leyenda de «De un vistazo» (datos/etiquetas.json); null/{} si no carga
};
const cache = { semanas: {}, detalles: {}, dias: {}, busqueda: null, leyendaDV: null };
const $ = (id) => document.getElementById(id);

// Nombres que se muestran para el impacto (en los datos: Directo / Colectivos / Técnico / Subvención).
const IMPACTO = {
  Directo: { nombre: "Afecta a mucha gente", explicacion: "Cambia algo para mucha gente", ejemplo: "p. ej., salario mínimo, impuestos, precios regulados" },
  Colectivos: { nombre: "Afecta a ciertos grupos", explicacion: "Un sector, una profesión o un colectivo", ejemplo: "p. ej., pesca, profesorado, funcionarios" },
  Técnico: { nombre: "Gestión interna", explicacion: "Trámites y organización de la Administración", ejemplo: "p. ej., correcciones" },
  Subvención: { nombre: "Reparte dinero a una entidad", explicacion: "Concesión directa de dinero público a una entidad concreta", ejemplo: "p. ej., subvenciones por real decreto" },
};
const nombreImpacto = (i) => (IMPACTO[i] ? IMPACTO[i].nombre : i);

// ¿Quién decidió? En los datos: norma.decision (se calcula en boe.exportar.decision_de).
// «corto» [singular, plural] va tras una cifra («3 se votaron…»); «nombre» en filtros y fichas.
const DECISION = {
  votada: { nombre: "Se votó en el Congreso o las Cortes", corto: ["se votó en el Congreso o las Cortes", "se votaron en el Congreso o las Cortes"] },
  pendiente: { nombre: "Real decreto-ley: votación pendiente o sin datos", corto: ["es un real decreto-ley sin votación conocida todavía", "son reales decretos-ley sin votación conocida todavía"],
    // Si todos siguen dentro del plazo (congreso.estado «pendiente de votación», boe.congreso):
    enPlazo: ["es un real decreto-ley del Gobierno pendiente de convalidar en el Congreso (tiene 30 días hábiles)", "son reales decretos-ley del Gobierno pendientes de convalidar en el Congreso (tiene 30 días hábiles)"] },
  gobierno: { nombre: "Gobierno o Administración, sin votación", corto: ["la aprobó el Gobierno o la Administración, sin votación, como permite la ley", "las aprobó el Gobierno o la Administración, sin votación, como permite la ley"] },
  autonomica: { nombre: "Norma autonómica (votaciones no recogidas)", corto: ["es una norma autonómica (no recogemos sus votaciones)", "son normas autonómicas (no recogemos sus votaciones)"] },
  tribunal: { nombre: "Decisión de un tribunal", corto: ["es una decisión de un tribunal", "son decisiones de un tribunal"] },
  otra: { nombre: "Otro tipo (acuerdos internacionales, correcciones…)", corto: ["es de otro tipo (acuerdo internacional, corrección…)", "son de otro tipo (acuerdos internacionales, correcciones…)"] },
};
const nombreDecision = (d) => (DECISION[d] ? DECISION[d].nombre : d);
const NOTA_SE_VOTO = "«¿Se votó?» dice si la norma pasó por una votación de las Cortes, no si es válida: un real decreto, una orden o una resolución valen sin votarse, porque la ley permite al Gobierno y a los ministerios aprobarlos. Solo las leyes y la convalidación de los reales decretos-ley se votan.";

// ---------- Glosario ----------
// Definiciones breves y neutrales de los términos que aparecen en las fichas.
const GLOSARIO = {
  "ley": ["Ley", "Norma aprobada por un parlamento: las Cortes Generales (Congreso y Senado) o el parlamento de una comunidad autónoma. Solo una ley puede regular ciertas materias, como los impuestos o los derechos de las personas."],
  "ley orgánica": ["Ley orgánica", "Ley sobre materias que la Constitución reserva a este tipo (derechos fundamentales, Estatutos de Autonomía, régimen electoral…). Necesita mayoría absoluta del Congreso en una votación final sobre el conjunto."],
  "real decreto-ley": ["Real decreto-ley", "Norma con fuerza de ley que aprueba el Gobierno, sin pasar antes por las Cortes, en casos de «extraordinaria y urgente necesidad» (artículo 86 de la Constitución). Se aplica desde que se publica, pero el Congreso tiene 30 días hábiles para convalidarlo o derogarlo."],
  "decreto-ley autonómico": ["Decreto-ley autonómico", "Norma con rango de ley que aprueba el Gobierno de una comunidad autónoma en casos de urgencia extraordinaria, según su Estatuto. Su parlamento tiene que decidir en 30 días (un mes en Extremadura) si la convalida o la deroga."],
  "real decreto": ["Real decreto", "Norma que aprueba el Gobierno (el Consejo de Ministros) para desarrollar o aplicar las leyes. Está por debajo de la ley y no puede contradecirla."],
  "orden": ["Orden ministerial", "Norma que dicta un ministerio sobre asuntos de su competencia. Está por debajo de los reales decretos."],
  "resolución": ["Resolución", "Decisión de un órgano público sobre un asunto concreto: fijar un precio regulado, convocar ayudas, publicar un acuerdo del Congreso…"],
  "corrección de errores": ["Corrección de errores", "Publicación que corrige erratas o errores materiales de una norma ya publicada. No cambia su contenido de fondo."],
  "acuerdo internacional": ["Acuerdo internacional", "Pacto entre España y otros Estados u organizaciones internacionales. Se publica en el BOE para que forme parte del ordenamiento español."],
  "convalidar": ["Convalidar", "El Congreso vota a favor de que un real decreto-ley siga en vigor. Gana la convalidación si hay más votos a favor que en contra."],
  "derogar": ["Derogar (un real decreto-ley)", "El Congreso vota en contra de mantenerlo: deja de aplicarse desde ese momento, aunque lo que se hizo mientras estuvo en vigor sigue siendo válido."],
  "tramitar como proyecto de ley": ["Tramitar como proyecto de ley", "Tras convalidar un real decreto-ley, el Congreso puede decidir tramitarlo como una ley: los grupos pueden presentar enmiendas y el texto puede cambiar antes de aprobarse definitivamente."],
  "diputación permanente": ["Diputación Permanente", "Órgano reducido del Congreso (unos 60 diputados, en proporción a los grupos) que actúa cuando las Cortes están disueltas o fuera de los periodos de sesiones. Entre otras cosas, convalida o deroga reales decretos-ley."],
  "votación por llamamiento": ["Votación pública por llamamiento", "Votación en la que se nombra a cada diputado y responde de viva voz «sí», «no» o «abstención», en lugar de usar el sistema electrónico."],
  "voto telemático": ["Voto telemático", "Voto a distancia que la Mesa del Congreso autoriza en casos tasados (por ejemplo, embarazo, maternidad o paternidad, o enfermedad grave). Cuenta como voto emitido."],
  "entrada en vigor": ["Entrada en vigor", "Momento a partir del cual una norma se aplica. Puede ser el día siguiente a su publicación, una fecha concreta o distinta para cada parte de la norma."],
  "preámbulo": ["Preámbulo o exposición de motivos", "Texto con el que empieza una norma, donde quien la aprueba explica por qué y para qué. Ayuda a interpretarla, pero no contiene obligaciones."],
  "legislación consolidada": ["Legislación consolidada", "Versión actualizada de una norma que elabora el BOE incorporando todos los cambios posteriores, con su historial de versiones."],
  "caducar": ["Caducar (un proyecto de ley)", "Cuando se disuelven las Cortes, por ejemplo al convocarse elecciones, las iniciativas que no han terminado su tramitación decaen: si se quieren aprobar, tienen que empezar de nuevo en la siguiente legislatura. Si venía de un real decreto-ley ya convalidado, este sigue en vigor tal como lo aprobó el Gobierno."],
  "competencia": ["Competencia", "Qué materias puede regular cada administración. La Constitución (artículos 148 y 149) y los Estatutos de Autonomía las reparten entre el Estado y las comunidades autónomas; en muchas materias el Estado fija las bases y las comunidades las desarrollan y gestionan. Si no se ponen de acuerdo, decide el Tribunal Constitucional."],
  "competencia legislativa plena": ["Competencia legislativa plena", "Cuando el Pleno del Congreso delega en una comisión la aprobación de una ley ordinaria. La comisión la vota en lugar del Pleno; no puede hacerse con leyes orgánicas, de Presupuestos, reformas de la Constitución ni tratados internacionales (artículo 75 de la Constitución)."],
  "veto del Senado": ["Veto del Senado", "Rechazo de una ley entera por el Senado, por mayoría absoluta, en los dos meses que tiene para estudiarla (artículo 90 de la Constitución). No la tumba: el Congreso puede levantar el veto y mantener su texto, por mayoría absoluta enseguida o por mayoría simple pasados dos meses."],
  "enmiendas del Senado": ["Enmiendas del Senado", "Cambios que el Senado aprueba a una ley que le llega del Congreso. Vuelven al Congreso, que vota si las acepta o las rechaza, una a una o en bloque: la última palabra la tiene el Congreso."],
  "plazo de enmiendas": ["Plazo de enmiendas", "Tiempo en que los grupos parlamentarios pueden proponer cambios a un proyecto de ley. Lo fija la Mesa del Congreso, que puede ampliarlo semana a semana; el Reglamento no pone un límite al número de ampliaciones."],
  "prórroga presupuestaria": ["Prórroga de los Presupuestos", "Si la ley de Presupuestos Generales del Estado de un año no se aprueba antes de que empiece, se siguen aplicando automáticamente los del año anterior hasta que se aprueben los nuevos (artículo 134.4 de la Constitución)."],
  "crédito extraordinario": ["Crédito extraordinario", "Permiso para gastar dinero público en algo que el presupuesto no prevé y no puede esperar al año siguiente. Lo aprueba una ley o un real decreto-ley, que dice también de dónde sale el dinero."],
  "suplemento de crédito": ["Suplemento de crédito", "Aumento del dinero que el presupuesto ya preveía para un gasto, cuando no basta. Como el crédito extraordinario, lo aprueba una ley o un real decreto-ley."],
  "recurso de inconstitucionalidad": ["Recurso de inconstitucionalidad", "Petición al Tribunal Constitucional para que anule una ley (o un real decreto-ley) por ser contraria a la Constitución. Pueden presentarlo el presidente del Gobierno, el Defensor del Pueblo, 50 diputados, 50 senadores y los gobiernos y parlamentos autonómicos, en los tres meses siguientes a su publicación."],
  "cuestión de inconstitucionalidad": ["Cuestión de inconstitucionalidad", "Consulta que un juez o tribunal hace al Tribunal Constitucional cuando duda de que una ley que tiene que aplicar en un caso sea constitucional."],
  "conflicto entre órganos constitucionales": ["Conflicto entre órganos constitucionales", "Disputa ante el Tribunal Constitucional entre el Gobierno, el Congreso, el Senado o el Consejo General del Poder Judicial cuando uno cree que otro ha invadido sus atribuciones o no ha cumplido las suyas."],
  "grupo mixto": ["Grupo Mixto", "Grupo parlamentario que reúne a diputados de partidos que no tienen grupo propio. Sus miembros suelen votar de forma distinta entre sí."],
  "tribunal constitucional": ["Tribunal Constitucional", "Decide si una ley respeta la Constitución, resuelve los conflictos de competencia entre el Estado y las comunidades y ampara los derechos fundamentales cuando una persona recurre (artículo 161 de la Constitución). Lo forman 12 magistrados nombrados por el Rey: cuatro a propuesta del Congreso y cuatro del Senado (ambos por 3/5), dos del Gobierno y dos del Consejo General del Poder Judicial. Mandato de 9 años, con renovación por tercios cada tres (artículo 159).", "https://www.tribunalconstitucional.es/"],
  "consejo general del poder judicial": ["Consejo General del Poder Judicial", "Órgano de gobierno de los jueces: nombramientos, ascensos y sanciones (artículo 122 de la Constitución). No dicta sentencias. Lo forman el presidente y 20 vocales: 12 jueces y magistrados, y 8 juristas elegidos por el Congreso y el Senado (4 cada uno, por 3/5). Mandato de 5 años.", "https://www.poderjudicial.es/cgpj/"],
  "tribunal supremo": ["Tribunal Supremo", "Órgano judicial superior en todos los órdenes, salvo en materia de garantías constitucionales, que corresponde al Tribunal Constitucional (artículo 123.1 de la Constitución). Su presidente preside también el Consejo General del Poder Judicial.", "https://www.poderjudicial.es/cgpj/es/Poder-Judicial/Tribunal-Supremo"],
  "tribunal de cuentas": ["Tribunal de Cuentas", "Controla las cuentas y la gestión económica del Estado y del sector público, y depende directamente de las Cortes Generales (artículo 136 de la Constitución). Tiene 12 consejeros: seis elegidos por el Congreso y seis por el Senado, cada uno por 3/5, para 9 años.", "https://www.tcu.es/"],
  "defensor del pueblo": ["Defensor del Pueblo", "Alto comisionado de las Cortes Generales para defender los derechos del título I de la Constitución y supervisar la actividad de la Administración (artículo 54). Lo elige el Congreso por 3/5 y lo ratifica el Senado por 3/5; si no se alcanza, basta el 3/5 del Congreso y la mayoría absoluta del Senado. Mandato de 5 años. Puede presentar recurso de inconstitucionalidad.", "https://www.defensordelpueblo.es/"],
  "fiscal general del estado": ["Fiscal General del Estado", "Jefe del Ministerio Fiscal, que defiende la legalidad y el interés público ante los tribunales (artículo 124 de la Constitución). Lo nombra el Rey a propuesta del Gobierno, oído el Consejo General del Poder Judicial.", "https://www.fiscal.es/"],
};
const TIPO_A_TERMINO = {
  "Ley": "ley", "Ley Orgánica": "ley orgánica", "Real Decreto-ley": "real decreto-ley", "Decreto-ley": "decreto-ley autonómico",
  "Real Decreto": "real decreto", "Orden": "orden", "Resolución": "resolución",
  "Corrección (errores o erratas)": "corrección de errores", "Acuerdo Internacional": "acuerdo internacional",
};
let contadorTerminos = 0;

// Tercer elemento opcional de una entrada: web oficial del órgano. Solo se pinta si es https y de DOMINIOS_GLOSARIO.
// El href se pone aquí (no con el()), para que esos dominios no valgan para enlaces hechos con datos de normas.
function enlaceOficial(def) {
  if (!def[2] || !enlaceGlosarioSeguro(def[2])) return null;
  const a = el("a", { target: "_blank", rel: "noopener noreferrer", "aria-label": `Web oficial: ${def[0]} (se abre en otra pestaña)`, texto: "Web oficial ↗" });
  a.setAttribute("href", def[2]);
  return el("p", { clase: "web-oficial" }, a);
}

function termino(texto, clave) {
  // Texto con un botón ⓘ que abre la definición (popover nativo; accesible con teclado).
  const def = GLOSARIO[clave];
  if (!def) return el("span", { texto });
  const id = `def-${++contadorTerminos}`;
  const boton = el("button", { type: "button", clase: "boton-termino", popovertarget: id, "aria-label": `Qué significa «${def[0]}»`, texto: "ⓘ" });
  const caja = el("div", { id, popover: "auto", clase: "definicion", role: "note" },
    el("strong", { texto: def[0] }), el("p", { texto: def[1] }), enlaceOficial(def));
  return el("span", { clase: "termino" }, texto, texto ? " " : "", boton, caja);
}

// ---------- Utilidades ----------

// Webs a las que puede llevar un enlace construido con datos de normas (además de las páginas de la propia web).
const DOMINIOS_FUENTE = ["www.boe.es", "boe.es", "www.congreso.es", "congreso.es", "www.senado.es", "senado.es"];

// Webs oficiales a las que puede llevar un enlace del glosario (texto fijo del código, no datos): las anteriores y las de los órganos.
const DOMINIOS_GLOSARIO = [...DOMINIOS_FUENTE,
  "www.tribunalconstitucional.es", "www.poderjudicial.es", "www.tcu.es", "www.defensordelpueblo.es", "www.fiscal.es"];

function enlaceGlosarioSeguro(valor) {
  try {
    const url = new URL(valor);
    return url.protocol === "https:" && DOMINIOS_GLOSARIO.includes(url.hostname);
  } catch {
    return false;
  }
}

/* Un enlace hecho con datos solo puede ir a esta web o, por https, a una fuente oficial: así un dato
   alterado no puede meter un `javascript:` ni mandar a otra web. Si no cumple, el enlace queda sin href. */
function enlaceSeguro(valor) {
  try {
    const url = new URL(valor, location.href);
    if (url.origin === location.origin) return true;
    return url.protocol === "https:" && DOMINIOS_FUENTE.includes(url.hostname);
  } catch {
    return false;
  }
}

function el(etiqueta, props = {}, ...hijos) {
  const nodo = document.createElement(etiqueta);
  for (const [clave, valor] of Object.entries(props)) {
    if (clave === "texto") nodo.textContent = valor;
    else if (clave === "clase") nodo.className = valor;
    else if (clave.startsWith("on")) nodo.addEventListener(clave.slice(2), valor);
    else if (clave === "href" && !enlaceSeguro(valor)) console.warn("Enlace descartado:", valor);
    else nodo.setAttribute(clave, valor);
  }
  for (const hijo of hijos) if (hijo != null) nodo.append(hijo);
  return nodo;
}

const miles = (n) => n.toLocaleString("es-ES", { useGrouping: "always" });

// Gráficos con el mismo formato que el texto: «1.071» y «2,5», no «1,071» y «2.5» (Chart.js usa «en-US» por
// defecto). Los ejes y etiquetas que ya tienen su propio formato (porcentajes, millones) lo conservan.
if (window.Chart) {
  Chart.defaults.locale = "es-ES";
  Chart.defaults.scales.linear.ticks.callback = (valor) => (typeof valor === "number" ? miles(valor) : valor);
  Chart.defaults.plugins.tooltip.callbacks.label = (c) => {
    const p = c.parsed;
    const valor = typeof p === "number" ? p : (c.chart.options.indexAxis === "y" ? p.x : p.y);
    const texto = typeof valor === "number" ? miles(valor) : c.formattedValue;
    return c.dataset.label ? `${c.dataset.label}: ${texto}` : texto;
  };
}

// Decretos-ley sin votación publicada: los que constan sin ella en los datos del Congreso más los publicados
// después de la última consulta (p. ej., cuando congreso.es no responde). Así las cifras de cada tarjeta suman el total.
function decretosSinVotacion(indice) {
  const r = ((indice || {}).legislatura || {}).resumen || {};
  const total = ((indice || {}).cifras_legislatura || {}).rdl || 0;
  const conocidos = (r.convalidado || 0) + (r.derogado || 0);
  return Math.max(r["sin votación publicada"] || 0, total - conocidos);
}

function aFecha(iso) {
  const [a, m, d] = iso.split("-").map(Number);
  return new Date(a, m - 1, d);
}
const fechaCorta = (iso) => aFecha(iso).toLocaleDateString("es-ES", { day: "numeric", month: "short" });
const diaSemana = (iso) => aFecha(iso).toLocaleDateString("es-ES", { weekday: "long", day: "numeric" });
const fechaLarga = (iso) => aFecha(iso).toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
const fechaMedia = (iso) => aFecha(iso).toLocaleDateString("es-ES", { day: "numeric", month: "long", year: "numeric" });

// Fecha de la última actualización de los datos: al pie («Actualizado el…») y, si la página lo pide, arriba.
function pintarActualizado() {
  const generado = new Date(estado.indice.generado);
  $("generado").textContent = `Actualizado el ${generado.toLocaleString("es-ES", { dateStyle: "long", timeStyle: "short" })}.`;
  const arriba = $("datos-al");
  if (arriba) arriba.textContent = `Datos actualizados el ${generado.toLocaleDateString("es-ES", { dateStyle: "long" })}`;
}

/* Fecha de la norma (la de su aprobación o firma), leída de su título oficial. Solo si el título empieza
   por su propio rango («Real Decreto 5/2026, de 3 de marzo, …», «Resolución de 3 de marzo de 2026, de …»):
   en una corrección de errores o un recurso, la fecha del título es la de otra norma. Sin año en la fecha,
   se toma el del número («5/2026»). Devuelve el texto («3 de marzo de 2026») o null. */
const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
function fechaDeLaNorma(titulo, rango) {
  if (!titulo || !rango || !titulo.startsWith(rango)) return null;
  const resto = titulo.slice(rango.length);
  const m = resto.match(/^(?: ([^,]*?))?,? de (\d{1,2}) de ([a-z]+)(?: de (\d{4}))?,/);
  if (!m || !MESES.includes(m[3])) return null;
  const anio = m[4] || ((m[1] || "").match(/\/(\d{4})$/) || [])[1];
  return anio ? `${Number(m[2])} de ${m[3]} de ${anio}` : null;
}

// «del 1 al 5 de diciembre», «del 30 de noviembre al 5 de diciembre» o «el 5 de diciembre»; con el año si
// no es el de la edición más reciente o si la semana va de un año a otro.
function fechasDeLaSemana({ desde, hasta }) {
  const conAnio = desde.slice(0, 4) !== hasta.slice(0, 4) || hasta.slice(0, 4) !== estado.indice.ediciones[0].hasta.slice(0, 4);
  const dia = (iso) => Number(iso.slice(8));
  const mes = (iso) => ` de ${MESES[Number(iso.slice(5, 7)) - 1]}`;
  const anio = (iso) => (conAnio ? ` de ${iso.slice(0, 4)}` : "");
  const fin = `${dia(hasta)}${mes(hasta)}${anio(hasta)}`;
  if (desde === hasta) return `el ${fin}`;
  const inicio = desde.slice(0, 7) === hasta.slice(0, 7) ? dia(desde)
    : `${dia(desde)}${mes(desde)}${desde.slice(0, 4) !== hasta.slice(0, 4) ? anio(desde) : ""}`;
  return `del ${inicio} al ${fin}`;
}

// «esta semana» solo si la edición vista es la más reciente; si no, sus fechas.
const cuandoEdicion = () => {
  const e = edicionActual();
  return e.id === estado.indice.ediciones[0].id ? "esta semana" : fechasDeLaSemana(e);
};

function variable(nombre) {
  return getComputedStyle(document.documentElement).getPropertyValue(nombre).trim();
}

// Titular largo (ficha): el título simplificado completo. Corto (portada y listas):
// el mismo recortado por reglas en boe.exportar, que puede acabar en «…».
const titularLargo = (n) => (n.ficha && n.ficha.titulo_llano) || n.titulo;
const titular = (n) => n.titular || titularLargo(n);
const porRelevancia = (a, b) => b.relevancia - a.relevancia || b.fecha.localeCompare(a.fecha) || a.id.localeCompare(b.id);
const plural = (k, uno, varios) => `${miles(k)} ${k === 1 ? uno : varios}`;

// Frases copiadas del texto oficial (boe.extractos): sin la numeración «1. » o «a) » del principio.
const sinNumeracion = (t) => (t || "").replace(/^(?:\d+\.|[a-z]\))\s+/, "");
const textosOficiales = (n) => n.textos_oficiales || {};

function primeraFrase(texto, max = 230) {
  const t = (texto || "").replace(/\s+/g, " ").trim();
  const fin = t.search(/\.\s/);
  const frase = fin > 40 ? t.slice(0, fin + 1) : t;
  return frase.length > max ? `${frase.slice(0, max).replace(/\s\S*$/, "")}…` : frase;
}

// ---------- Carga de datos ----------

async function cargarJson(ruta) {
  const respuesta = await fetch(`datos/${ruta}`, { cache: "no-cache" });
  if (!respuesta.ok) throw new Error(`${ruta}: ${respuesta.status}`);
  return respuesta.json();
}

// Edición que se ve por defecto: la más reciente, salvo que sea una semana en curso con pocos
// días (p. ej. un lunes con 1–2 normas): entonces la última semana completa, y la en curso
// queda a un clic.
const DIAS_MINIMOS_EDICION = 3;

const diasConDatos = (e) => e.dias_con_datos || 0;

function edicionPorDefecto() {
  const [ultima, anterior] = estado.indice.ediciones;
  return ultima.en_curso && anterior && diasConDatos(ultima) < DIAS_MINIMOS_EDICION ? anterior : ultima;
}

const edicionPorId = (id) => estado.indice.ediciones.find((e) => e.id === id);
const edicionActual = () => edicionPorId(estado.edicion);
// Recuentos por día de la edición elegida (llegan con su archivo de semana).
const diasEdicion = () => cache.dias[estado.edicion] || [];

function cargarSemana(id) {
  // El índice solo trae la lista de ediciones; el archivo de la semana añade a su edición
  // el resumen, «La semana en datos», votaciones y seguimiento, y sus recuentos por día.
  if (!cache.semanas[id]) {
    cache.semanas[id] = cargarJson(edicionPorId(id).archivo).then((d) => {
      Object.assign(edicionPorId(id), d.edicion || {});
      cache.dias[id] = d.dias || [];
      return d.normas;
    }).catch((error) => { delete cache.semanas[id]; throw error; });
  }
  return cache.semanas[id];
}

// Filas de buscar.json: [id, fecha, titular, tema, impacto, número oficial]. Se descarga una sola vez y solo
// cuando hace falta (buscador, o abrir una ficha de otra semana).
function cargarIndiceBusqueda() {
  if (!cache.busqueda) {
    cache.busqueda = cargarJson("buscar.json").then((d) => d.normas)
      .catch((error) => { cache.busqueda = null; throw error; });
  }
  return cache.busqueda;
}

// Semana de una norma: la que se está viendo si está en ella; si no, la edición cuyas fechas
// contienen su fecha de publicación (sacada de buscar.json). null si no se encuentra.
async function semanaDeNorma(id) {
  if (!/^BOE-[A-Z]-\d{4}-\d+$/.test(id || "")) return null;
  if (estado.normas && estado.normas.some((n) => n.id === id)) return estado.edicion;
  try {
    const fila = (await cargarIndiceBusqueda()).find((f) => f[0] === id);
    const e = fila && estado.indice.ediciones.find((x) => x.desde <= fila[1] && fila[1] <= x.hasta);
    return e ? e.id : null;
  } catch (error) {
    console.warn(error);
    return null;
  }
}

function cargarDetalle(id) {
  if (!cache.detalles[id]) {
    cache.detalles[id] = cargarJson(`normas/${id}.json`).catch((error) => { delete cache.detalles[id]; throw error; });
  }
  return cache.detalles[id];
}

// ---------- Enlaces entre páginas ----------

function urlPagina(pagina, extra = "") {
  // La edición viaja en ?e= (salvo la más reciente, para que la URL quede limpia).
  const e = estado.edicion && estado.edicion !== edicionPorDefecto().id ? `?e=${estado.edicion}` : "";
  return `${pagina}${e}${extra}`;
}

function actualizarEnlaces() {
  for (const a of document.querySelectorAll("[data-pagina]")) {
    a.href = urlPagina(a.dataset.pagina, a.dataset.ancla ? `#${a.dataset.ancla}` : "");
  }
}

function enlaceNorma(n, clase, contenido) {
  return el("a", {
    clase, href: `#${n.id}`,
    ...(titular(n) !== titularLargo(n) ? { title: titularLargo(n) } : {}),
    onclick: (e) => { e.preventDefault(); abrirArticulo(n.id); },
  }, ...contenido);
}

// Iconos de los temas: Lucide (https://lucide.dev, licencia ISC), trazos de 24×24.
const ICONOS_TEMA = {
  "Trabajo y empleo": '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>',
  "Impuestos y dinero": '<path d="M4 10h12"/><path d="M4 14h9"/><path d="M19 6a7.7 7.7 0 0 0-5.2-2A7.9 7.9 0 0 0 6 12c0 4.4 3.5 8 7.8 8 2 0 3.8-.8 5.2-2"/>',
  "Vivienda y urbanismo": '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  "Salud, consumo y animales": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/>',
  "Movilidad, energía y medio ambiente": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
  "Derechos e igualdad": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
  "Educación, cultura y ciencia": '<path d="M21.42 10.922a1 1 0 0 0-.019-1.838L12.83 5.18a2 2 0 0 0-1.66 0L2.6 9.08a1 1 0 0 0 0 1.832l8.57 3.908a2 2 0 0 0 1.66 0z"/><path d="M22 10v6"/><path d="M6 12.5V16a6 3 0 0 0 12 0v-3.5"/>',
  "Instituciones, ayudas e internacional": '<path d="M10 18v-7"/><path d="M11.12 2.198a2 2 0 0 1 1.76.006l7.866 3.847c.476.233.31.949-.22.949H3.474c-.53 0-.695-.716-.22-.949z"/><path d="M14 18v-7"/><path d="M18 18v-7"/><path d="M3 22h18"/><path d="M6 18v-7"/>',
};

function iconoTema(tema) {
  // Icono decorativo (el nombre del tema siempre va escrito al lado). null si el tema no tiene.
  const trazos = ICONOS_TEMA[tema];
  if (!trazos) return null;
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "icono-tema");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  svg.innerHTML = trazos; // constante del código, no viene de los datos
  return svg;
}

function etiquetas(n) {
  // Antetítulo de texto: a quién afecta, tema (con su icono) y, si no es estatal, el ámbito.
  const partes = [n.ambito && n.ambito !== "Estatal" ? n.ambito : null].filter(Boolean);
  return el("p", { clase: "antetitulo" },
    enlaceImpacto(n.impacto),
    " · ", iconoTema(n.tema), n.tema, partes.length ? ` · ${partes.join(" · ")}` : "");
}

// «A quién afecta» lo decide una regla automática: la etiqueta lo dice y enlaza a su método.
const EXPLICA_IMPACTO = "Estimación automática con reglas sobre el tipo de norma y su asunto, no una valoración. Cómo se calcula.";
function enlaceImpacto(impacto) {
  // El cuadradito repite el color del mosaico para ese nivel; es adorno (el texto ya lo dice), así que no se lee.
  const cuadrito = ["Directo", "Colectivos", "Técnico", "Subvención"].includes(impacto)
    ? el("span", { clase: `cuadrito cuadrito-${impacto}`, "aria-hidden": "true" }) : null;
  return el("a", { clase: `antetitulo-impacto impacto-${impacto}`, href: "como.html#clasificacion", title: EXPLICA_IMPACTO },
    cuadrito, nombreImpacto(impacto), el("span", { clase: "estimacion", texto: " (estimación)" }));
}

// Bajo cada titular, quién la decidió: lo que distingue esta web de un resumen del BOE. Si la norma
// tiene recorrido (tiraEnLinea), va en una línea; esta frase queda para tribunales y otros tipos.
const QUIEN_DECIDIO = {
  votada: "votada en las Cortes",
  gobierno: "del Gobierno o la Administración, sin votación en las Cortes",
  autonomica: "norma autonómica",
  tribunal: "decisión de un tribunal",
};
function lineaDecision(n) {
  let texto = QUIEN_DECIDIO[n.decision];
  if (n.decision === "pendiente") {
    texto = (n.congreso || {}).estado === "pendiente de votación"
      ? "del Gobierno, pendiente de convalidar en el Congreso" : "sin votación conocida todavía";
  }
  if (!texto) return null;
  return el("p", { clase: "titular-decision", texto: texto.charAt(0).toUpperCase() + texto.slice(1) }); // el tipo ya va en el antetítulo
}

// La tarjeta de norma de todas las listas (portada, buscador y «Explorar»). Solo el titular es enlace a la ficha
// (su zona de toque cubre la tarjeta, estilos.css); «(estimación)» sigue enlazando a cómo se calcula.
// Los campos que falten no se pintan.
function esAutonomica(n) {
  return Boolean(n.ambito) && n.ambito !== "Estatal";
}

// Cuántos caracteres cabe leer en el titular de una tarjeta destacada (el titular corto de las listas se corta en 120).
const MAX_TITULAR_DESTACADA = 220;
function cortarEnPalabra(texto, max) {
  const t = (texto || "").trim();
  if (t.length <= max) return t;
  const trozo = t.slice(0, max + 1); // si el carácter siguiente es un espacio, la última palabra cabe entera
  return `${(/\s$/.test(trozo) ? trozo : trozo.replace(/\S*$/, "")).replace(/[\s,;:]+$/, "")}…`;
}

// `largo`: titular completo (hasta MAX_TITULAR_DESTACADA) en vez del corto; para las destacadas de la portada.
// `unVistazo`: añade las pastillas de «De un vistazo» (máx. 3; solo «Explorar», la portada no las lleva).
function tarjetaNorma(n, { largo = false, unVistazo = false } = {}) {
  const datos = [n.rango, fechaCorta(n.fecha)].filter(Boolean).join(" · ");
  // En las listas, una sola pastilla; la ficha las tiene todas.
  const pastillas = unVistazo ? pastillasUnVistazo(n.etiquetas, { max: MAX_PASTILLAS_TARJETA, tema: n.tema }) : null;
  return el("article", { clase: `tarjeta-norma ${claseTema(n)}` }, ...[
    el("p", { clase: "antetitulo" }, ...[
      esAutonomica(n) ? el("span", { clase: "pastilla-ambito", texto: `Solo ${n.ambito}` }) : null,
      esAutonomica(n) ? " " : null,
      enlaceImpacto(n.impacto), " · ",
      n.tema ? iconoTema(n.tema) : null, n.tema ? `${n.tema} · ` : null, datos,
      n.ficha && n.ficha.estado === "ok" ? " · resumen automático" : null,
    ].filter(Boolean)),
    el("h3", { clase: "titular-tarjeta" }, enlaceNorma(n, "", [largo ? cortarEnPalabra(titularLargo(n), MAX_TITULAR_DESTACADA) : titular(n)])),
    (esRutinaria(n) ? null : tiraEnLinea(n)) || lineaDecision(n),
    pastillas,
    pastillas && pastillas.querySelector(".dv-s") ? ayudaSocial(n.etiquetas, estado.leyendaDV, "details") : null,
  ].filter(Boolean));
}

// ---------- «De un vistazo»: etiquetas por reglas (boe.etiquetas) ----------
// Cada norma lleva `etiquetas` = {a: acciones, d: dinero, c: colectivos, e: efecto, u: duración, s: 1 si es «social»} en
// códigos; la leyenda código → texto está en datos/etiquetas.json. Es una clasificación por reglas sobre el título y
// otros campos, no por IA: la ficha lo dice y enseña el motivo de cada etiqueta. Sin leyenda o sin etiquetas, no se pinta nada.
const MAX_PASTILLAS_TARJETA = 1;
// Colectivo de «A quién llega» que ya dice lo mismo que el tema de la tarjeta: en la lista no se repite.
const TEMA_DEL_COLECTIVO = { empleo: "Trabajo y empleo", vivienda: "Vivienda y urbanismo", salud: "Salud, consumo y animales",
  educacion: "Educación, cultura y ciencia", mujeres: "Derechos e igualdad" };
const EJES_DV = { a: "Qué hace", d: "Dinero", c: "A quién llega", e: "Efecto", u: "Duración", s: "Social" };
const DEFINICION_SOCIAL = "Social: la norma nombra un colectivo en su título (mayores, familias, vivienda…) y su efecto es «Da ayuda o derechos». Lo deciden reglas, no una valoración.";

function cargarLeyendaUnVistazo() {
  if (!cache.leyendaDV) cache.leyendaDV = cargarJson("etiquetas.json").catch((error) => {
    console.warn(error);
    cache.leyendaDV = null;   // no guardar el fallo: la siguiente llamada reintenta
    return {};
  });
  return cache.leyendaDV;
}

// Las pastillas de una norma, en orden de utilidad: [{eje, texto}]. No salen «No mueve dinero», «Sin dato» ni
// «Sin plazo conocido» (no dicen nada), y la duración solo si es temporal o de emergencia. Códigos que la leyenda no
// conoce, se saltan. Función pura: `leyenda` se pasa para poder probarla.
function listaUnVistazo(e, leyenda) {
  if (!e || !leyenda) return [];
  const texto = (eje, codigo) => (leyenda[eje] || {})[codigo];
  const hay = [];
  const poner = (eje, codigo) => { const t = texto(eje, codigo); if (t) hay.push({ eje, texto: t }); };
  if (e.s) hay.push({ eje: "s", texto: "Social", ayuda: DEFINICION_SOCIAL });
  if (e.d && e.d !== "nada") poner("d", e.d);
  if (e.u === "temporal" || e.u === "emergencia") poner("u", e.u);
  for (const c of e.c || []) poner("c", c);
  for (const a of e.a || []) poner("a", a);
  if (e.e && e.e !== "sin_dato") poner("e", e.e);
  return hay;
}

// Definición de «Social» a la vista (el atributo title no llega por teclado ni en móvil): `forma` "details" = desplegable
// «¿qué es «Social»?» (tarjeta de Explorar); "p" = texto visible (ficha). null si la norma no lleva la pastilla «Social».
function ayudaSocial(e, leyenda, forma) {
  if (!listaUnVistazo(e, leyenda).some((p) => p.eje === "s")) return null;
  if (forma === "p") return el("p", { clase: "dv-ayuda nota", texto: DEFINICION_SOCIAL });
  return el("details", { clase: "dv-ayuda" }, el("summary", { texto: "¿Qué es «Social»?" }), el("p", { texto: DEFINICION_SOCIAL }));
}

// Orden de la ficha (todo lo que hay): qué hace, dinero, a quién llega, efecto, duración y «Social».
const ORDEN_FICHA_DV = ["a", "d", "c", "e", "u", "s"];

function pastillasUnVistazo(e, { max = Infinity, leyenda = estado.leyendaDV, tema = "" } = {}) {
  let hay = listaUnVistazo(e, leyenda);
  if (tema) { // `c` guarda el texto de la leyenda; se descartan los colectivos cuyo tema ya está en la tarjeta
    const repetidos = new Set(Object.entries(TEMA_DEL_COLECTIVO).filter(([, t]) => t === tema).map(([c]) => (leyenda.c || {})[c]));
    hay = hay.filter((p) => !(p.eje === "c" && repetidos.has(p.texto)));
  }
  if (max !== Infinity) hay = hay.slice(0, max);
  else hay.sort((x, y) => ORDEN_FICHA_DV.indexOf(x.eje) - ORDEN_FICHA_DV.indexOf(y.eje));
  if (!hay.length) return null;
  return el("ul", { clase: "dv-pastillas", "aria-label": "De un vistazo (clasificado por reglas)" },
    ...hay.map((p) => el("li", {}, el("span", p.ayuda ? { clase: `dv-pastilla dv-${p.eje}`, title: p.ayuda } : { clase: `dv-pastilla dv-${p.eje}` },
      p.eje === "s" ? null : el("span", { clase: "solo-lectores", texto: `${EJES_DV[p.eje]}: ` }), p.texto))));
}

// Por qué cada etiqueta: `motivos` viene del detalle de la norma (`etiquetas_motivos`); acciones y colectivos, {código: motivo}.
function lineasMotivosUnVistazo(e, motivos, leyenda) {
  if (!e || !leyenda || !motivos) return [];
  const lineas = [];
  const dePorCodigo = (eje) => Object.entries(motivos[eje === "a" ? "acciones" : "colectivos"] || {})
    .filter(([codigo]) => (leyenda[eje] || {})[codigo]).map(([codigo, m]) => [EJES_DV[eje], `${leyenda[eje][codigo]} (${m})`]);
  lineas.push(...dePorCodigo("a"));
  if (motivos.dinero && (leyenda.d || {})[e.d]) lineas.push([EJES_DV.d, `${leyenda.d[e.d]} (${motivos.dinero})`]);
  lineas.push(...dePorCodigo("c"));
  if (motivos.efecto && (leyenda.e || {})[e.e]) lineas.push([EJES_DV.e, `${leyenda.e[e.e]} (${motivos.efecto})`]);
  if (motivos.duracion && (leyenda.u || {})[e.u]) lineas.push([EJES_DV.u, `${leyenda.u[e.u]} (${motivos.duracion})`]);
  if (e.s) lineas.push([EJES_DV.s, "nombra un colectivo en el título y su efecto es «Da ayuda o derechos»"]);
  return lineas;
}

// En la ficha: las pastillas y, debajo, «Clasificado por reglas, no por IA; ver motivos» que despliega el porqué.
function bloqueUnVistazo(n, leyenda = estado.leyendaDV) {
  const pastillas = pastillasUnVistazo(n.etiquetas, { leyenda });
  if (!pastillas) return null;
  const lineas = lineasMotivosUnVistazo(n.etiquetas, n.etiquetas_motivos, leyenda);
  const aviso = lineas.length
    ? el("details", { clase: "dv-motivos" }, el("summary", { texto: "Clasificado por reglas, no por IA; ver motivos" }),
      el("ul", {}, ...lineas.map(([eje, motivo]) => el("li", {}, el("strong", { texto: `${eje}: ` }), motivo))),
      el("p", { clase: "nota", texto: "Las reglas leen el título y otros datos de la norma; pueden equivocarse. Lo que dice la norma es el texto oficial." }))
    : el("p", { clase: "dv-motivos nota", texto: "Clasificado por reglas, no por IA." });
  return el("div", { clase: "dv-bloque" }, pastillas, ayudaSocial(n.etiquetas, leyenda, "p"), aviso);
}

// Filtros de «Explorar»: f = {dinero, accion, colectivo, social}, cada uno "" si no se usa (social: "1").
function cumpleUnVistazo(e, f) {
  if (!f.dinero && !f.accion && !f.colectivo && !f.social) return true;
  if (!e) return false;
  return (!f.dinero || e.d === f.dinero) && (!f.accion || (e.a || []).includes(f.accion)) &&
    (!f.colectivo || (e.c || []).includes(f.colectivo)) && (!f.social || Boolean(e.s));
}

// ---------- Mosaico: un cuadrado por norma, agrupadas por tema (portada y «Explorar») ----------

const ORDEN_IMPACTO = { Directo: 0, Colectivos: 1, Técnico: 2, Subvención: 3 };

// El cuadrado de una norma: color por impacto, enlace a la ficha y descripción accesible (con el ámbito si no es estatal).
function teselaNorma(n, pista) {
  const a = enlaceNorma(n, `tesela tesela-${n.impacto}`, []);
  const descripcion = `${nombreImpacto(n.impacto)}${esAutonomica(n) ? ` ·${n.ambito}` : ""}: ${titular(n)}`;
  a.setAttribute("aria-label", descripcion);
  a.setAttribute("title", titular(n));
  if (pista) {
    const mostrar = () => { pista.textContent = descripcion; };
    a.addEventListener("mouseenter", mostrar);
    a.addEventListener("focus", mostrar);
  }
  return a;
}

function teselasOrdenadas(normas, pista) {
  return [...normas]
    .sort((a, b) => ORDEN_IMPACTO[a.impacto] - ORDEN_IMPACTO[b.impacto] || porRelevancia(a, b))
    .map((n) => teselaNorma(n, pista));
}

function pintarLeyendaMosaico(leyenda) {
  leyenda.replaceChildren(...estado.indice.impactos.map((i) =>
    el("li", {}, el("span", { clase: `muestra tesela-${i}` }), nombreImpacto(i))));
}

// Pinta en los nodos que le pasa cada página: la leyenda de alcance, un bloque por tema (de más a menos
// normas) y, si hay «pista», la descripción del cuadrado con el ratón o el foco encima. `normas` puede ser
// un conjunto ya filtrado; con `leyenda: null` no se toca la leyenda.
function pintarMosaicoPorTema(normas, { contenedor, leyenda = null, pista = null, nivel = "h3" }) {
  if (leyenda) pintarLeyendaMosaico(leyenda);
  const temas = estado.indice.temas
    .map((tema) => ({ tema, normas: normas.filter((n) => n.tema === tema) }))
    .filter((t) => t.normas.length)
    .sort((a, b) => b.normas.length - a.normas.length);
  contenedor.replaceChildren(...temas.map(({ tema, normas: delTema }) =>
    el("section", { clase: `mosaico-tema ${claseTema({ tema })}`.trim() },
      el(nivel, { clase: "mosaico-titulo" }, iconoTema(tema), tema, el("span", { clase: "mosaico-cuenta", texto: ` ${delTema.length}` })),
      el("div", { clase: "mosaico-teselas" }, ...teselasOrdenadas(delTema, pista)))));
}

// Lo mismo, agrupado por comunidad (más normas primero, luego alfabético), para las normas autonómicas.
function pintarMosaicoPorComunidad(normas, { contenedor, pista = null, nivel = "h3" }) {
  const grupos = new Map();
  for (const n of normas) grupos.set(n.ambito, [...(grupos.get(n.ambito) || []), n]);
  const comunidades = [...grupos].sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0], "es"));
  contenedor.replaceChildren(...comunidades.map(([comunidad, lista]) =>
    el("section", { clase: "mosaico-tema" },
      el(nivel, { clase: "mosaico-titulo" }, comunidad, el("span", { clase: "mosaico-cuenta", texto: ` ${lista.length}` })),
      el("div", { clase: "mosaico-teselas" }, ...teselasOrdenadas(lista, pista)))));
}

// ---------- Cabecera ----------

function claseTema(n) {
  // «tema-1»…«tema-8»: color del tema (variables --tema-N en estilos.css); vacío si el tema no está en el índice.
  const i = estado.indice.temas.indexOf(n.tema);
  return i >= 0 ? `tema-${i + 1}` : "";
}

function etiquetaCorta(e) {
  // "28 sep – 3 oct 2026" (o "23 nov 2026" si la edición es de un solo día).
  const dia = (iso) => aFecha(iso).toLocaleDateString("es-ES", { day: "numeric", month: "short" }).replace(".", "");
  const anio = e.hasta.slice(0, 4);
  return e.desde === e.hasta ? `${dia(e.desde)} ${anio}` : `${dia(e.desde)} – ${dia(e.hasta)} ${anio}`;
}

// Lo que dice la pastilla de la cabecera: «1–5 dic» o «30 nov–5 dic», con el año si no es el de la
// edición más reciente.
function semanaCorta(e) {
  const mes = (iso) => aFecha(iso).toLocaleDateString("es-ES", { month: "short" }).replace(".", "");
  const dia = (iso) => Number(iso.slice(8));
  const anio = e.hasta.slice(0, 4) === estado.indice.ediciones[0].hasta.slice(0, 4) ? "" : ` ${e.hasta.slice(0, 4)}`;
  const fin = `${dia(e.hasta)} ${mes(e.hasta)}${anio}`;
  if (e.desde === e.hasta) return fin;
  const inicio = e.desde.slice(0, 7) === e.hasta.slice(0, 7) ? dia(e.desde) : `${dia(e.desde)} ${mes(e.desde)}`;
  return `${inicio}–${fin}`;
}

function pintarMancheta() {
  const e = edicionActual();
  const ediciones = estado.indice.ediciones; // de la más reciente a la más antigua
  const varias = ediciones.length > 1;
  // Con varias ediciones, el propio selector hace de título; si no, se muestra el texto.
  // En curso se dice en la pastilla cerrada; el espacio de «en curso» es de no separación para que no se parta.
  $("semana-corta").replaceChildren(el("span", { clase: "solo-lectores", texto: "Semana: " }), `${semanaCorta(e)}${e.en_curso ? " · en curso" : ""}`);
  $("edicion-etiqueta").textContent = e.etiqueta;
  $("edicion-etiqueta").hidden = varias;
  $("navegador-semanas").hidden = !varias;
  const aviso = $("edicion-estado");
  const nueva = ediciones[0];
  if (e.en_curso) {
    aviso.hidden = false;
    aviso.textContent = "Edición en curso: se completa cada semana";
  } else if (e.id === edicionPorDefecto().id && nueva.id !== e.id && nueva.en_curso) {
    // Se muestra la última semana completa porque la en curso acaba de empezar.
    aviso.hidden = false;
    aviso.replaceChildren("Última semana completa. ",
      el("button", { type: "button", clase: "enlace-boton", onclick: () => cambiarEdicion(nueva.id).catch(console.warn),
        texto: `Ver la edición en curso (${plural(diasConDatos(nueva), "día", "días")}) →` }));
  } else {
    aviso.hidden = true;
    aviso.textContent = "";
  }
  const sel = $("f-edicion");
  // En pantallas estrechas, formato corto para que el nombre de la semana quepa entero.
  const corto = window.matchMedia("(max-width: 560px)").matches;
  // Agrupadas por mes (el de su último día), del más reciente al más antiguo: «Diciembre 2026».
  const porMes = new Map();
  for (const x of ediciones) {
    const mes = x.hasta.slice(0, 7);
    if (!porMes.has(mes)) porMes.set(mes, []);
    porMes.get(mes).push(el("option", { value: x.id, texto: corto ? etiquetaCorta(x) : x.etiqueta }));
  }
  const grupos = [...porMes].map(([mes, opciones]) => {
    const g = document.createElement("optgroup");
    const nombre = new Date(`${mes}-15T12:00:00`).toLocaleDateString("es-ES", { month: "long" });
    g.label = `${mayusculaInicial(nombre)} ${mes.slice(0, 4)}`;
    g.append(...opciones);
    return g;
  });
  sel.replaceChildren(...(grupos.length > 1 ? grupos : grupos.flatMap((g) => [...g.children])));
  sel.value = e.id;
  const k = ediciones.findIndex((x) => x.id === e.id);
  $("semana-anterior").disabled = k >= ediciones.length - 1;
  $("semana-siguiente").disabled = k <= 0;
  pintarActualizado();
  actualizarEnlaces();
}

async function cambiarEdicion(id, { historial = true } = {}) {
  if (!edicionPorId(id)) id = edicionPorDefecto().id;
  const [normas, leyenda] = await Promise.all([cargarSemana(id), cargarLeyendaUnVistazo()]);
  estado.leyendaDV = leyenda;
  estado.edicion = id;
  estado.normas = normas;
  pintarMancheta();
  window.PAGINA.pintar();
  if (historial) {
    const url = new URL(location.href);
    if (id === edicionPorDefecto().id) url.searchParams.delete("e"); else url.searchParams.set("e", id);
    if (url.href !== location.href) history.replaceState(null, "", url);
  }
}

// ---------- Votaciones del Congreso ----------
// Colores: polaridad sí/no (azul/rojo) con neutros para abstención y no vota.
const OPCIONES_VOTO = [
  ["Sí", "--voto-si"], ["No", "--voto-no"], ["Abstención", "--voto-abst"], ["No vota", "--voto-nv"],
];

function barraVotos(votos, { etiqueta = "" } = {}) {
  const total = OPCIONES_VOTO.reduce((a, [k]) => a + (votos[k] || 0), 0) || 1;
  const texto = OPCIONES_VOTO.filter(([k]) => votos[k]).map(([k]) => `${k}: ${votos[k]}`).join(", ");
  const barra = el("div", { clase: "barra-votos", role: "img", "aria-label": `${etiqueta} ${texto}`.trim(), title: texto });
  for (const [k, color] of OPCIONES_VOTO) {
    if (!votos[k]) continue;
    const seg = el("span", { clase: "segmento" });
    seg.style.width = `${(100 * votos[k]) / total}%`;
    seg.style.background = `var(${color})`;
    barra.append(seg);
  }
  return barra;
}

const votosTotales = (t) => ({ "Sí": t.afavor, "No": t.enContra, "Abstención": t.abstenciones, "No vota": t.noVotan });

function leyendaVotos() {
  return el("p", { clase: "leyenda-votos" }, ...OPCIONES_VOTO.map(([k, color]) => {
    const muestra = el("span", { clase: "muestra" });
    muestra.style.background = `var(${color})`;
    return el("span", {}, muestra, k);
  }));
}

function resumenVotacion(c) {
  const t = c.totales;
  return `${c.resultado === "convalidado" ? "Convalidado" : "Derogado (rechazado)"} por el Pleno el ${fechaMedia(c.fecha)}: ` +
    `${t.afavor} sí, ${t.enContra} no` + (t.noVotan == null ? ` y ${t.abstenciones} abstenciones` : `, ${t.abstenciones} abstenciones y ${t.noVotan} no votan`) +
    (c.telematicos ? ` (${c.telematicos} votos telemáticos).` : ".");
}

const PLURAL_VOTO = { "Sí": "sí", "No": "no", "Abstención": "abstenciones", "No vota": "no votan" };
const cifrasVotos = (votos) => OPCIONES_VOTO.filter(([k]) => votos[k])
  .map(([k]) => `${votos[k]} ${votos[k] === 1 ? k.toLowerCase() : PLURAL_VOTO[k]}`);

function bloqueGrupos(c) {
  const filas = c.grupos.map((g) => {
    const fila = el("div", { clase: "fila-grupo" },
      el("span", { clase: "nombre-grupo", title: g.nombre_completo, texto: g.nombre }),
      barraVotos(g.votos, { etiqueta: g.nombre }),
      el("span", { clase: "cifras-grupo", texto: cifrasVotos(g.votos).join(" · ") }));
    if (!g.por_lista) return fila;
    const listas = Object.entries(g.por_lista).map(([lista, votos]) => `${lista}: ${cifrasVotos(votos).join(", ")}`);
    return el("div", {}, fila, el("p", { clase: "detalle-listas", texto: `Por lista electoral: ${listas.join(" · ")}` }));
  });
  return el("div", { clase: "grupos-votacion" }, ...filas);
}

function margen(c) {
  const d = c.totales.afavor - c.totales.enContra;
  const votos = (k) => `${k} ${k === 1 ? "voto" : "votos"}`;
  return d > 0 ? `Salió adelante por ${votos(d)} de diferencia.` : d < 0 ? `Fue rechazado por ${votos(-d)} de diferencia.` : "Empate.";
}

function gruposPorVoto(c) {
  // Qué grupos votaron mayoritariamente sí y cuáles no (dato agregado, sin nombres de personas).
  const r = { "Sí": [], "No": [], "Abstención": [] };
  for (const g of c.grupos || []) {
    const emitidos = Object.entries(g.votos).filter(([k]) => k !== "No vota");
    if (!emitidos.length) continue;
    const [voto] = emitidos.sort((a, b) => b[1] - a[1])[0];
    if (r[voto]) r[voto].push(g.nombre);
  }
  return r;
}

function ordinal(n, femenino = false) { return `${n}.${femenino ? "ª" : "º"}`; }

function contextoLegislatura(rdl) {
  // "En la XV legislatura se convalidaron 49 reales decretos-ley y se derogaron 14. Fue la 12.ª derogación."
  const L = estado.indice.legislatura;
  if (!L) return null;
  const r = L.resumen;
  let texto = `En la ${L.legislatura} legislatura se convalidaron ${r.convalidado} reales decretos-ley y se derogaron ${r.derogado}.`;
  // Orden por fecha de la votación del Pleno o, si lo acordó la Diputación Permanente, de su publicación en el BOE.
  const cuando = (x) => x.fecha || x.publicado_boe || "";
  const derogados = L.decretos_ley.filter((x) => x.resultado === "derogado").sort((a, b) => cuando(a).localeCompare(cuando(b)));
  const k = derogados.findIndex((x) => x.rdl === rdl);
  if (k >= 0) texto += ` Fue la ${ordinal(k + 1, true)} derogación de la legislatura.`;
  return el("p", { clase: "nota" }, texto, " ", el("a", { href: "legislatura.html", texto: "Ver todos" }));
}

// ---------- Vida de la norma, tramitación y antes y después ----------

const URL_DOC = (id) => `https://www.boe.es/buscar/doc.php?id=${id}`;

function enlaceBoe(id, texto) {
  return id ? el("a", { href: URL_DOC(id), target: "_blank", rel: "noopener", texto }) : el("span", { texto });
}

function leyendaCambios() {
  return el("p", { clase: "leyenda-cambios" },
    el("del", { texto: "Tachado" }), ": texto que desaparece · ", el("ins", { texto: "Subrayado" }), ": texto nuevo");
}

function vistaBloque(b) {
  const filas = b.comparacion.map((x) => {
    if ("iguales" in x) {
      return el("p", { clase: "cambio-iguales", texto: `… ${x.iguales} ${x.iguales === 1 ? "párrafo sin cambios" : "párrafos sin cambios"} …` });
    }
    if ("añadido" in x) return el("p", { clase: "cambio-parrafo" }, el("ins", { texto: x["añadido"] }));
    if ("eliminado" in x) return el("p", { clase: "cambio-parrafo" }, el("del", { texto: x.eliminado }));
    const p = el("p", { clase: "cambio-parrafo" });
    x.cambiado.forEach(([op, t], i) => {
      if (i) p.append(" ");
      p.append(op === "=" ? t : el(op === "+" ? "ins" : "del", { texto: t }));
    });
    return p;
  });
  const cabecera = [el("strong", { texto: b.titulo }), b.nuevo ? " (nuevo)" : ""];
  if (b.en_vigor_desde) cabecera.push(` · en vigor desde el ${fechaMedia(b.en_vigor_desde)}`);
  const bloque = el("div", { clase: "cambio-bloque" }, el("p", { clase: "cambio-titulo" }, ...cabecera), ...filas);
  if (b.hasta) {
    bloque.append(el("p", { clase: "nota" }, `Esta redacción estuvo en vigor hasta el ${fechaMedia(b.hasta)}: después la cambió `,
      enlaceBoe(b.cambiado_despues_por, "otra norma"), "."));
  }
  return bloque;
}

function seccionCambios(n) {
  // Lo que esta norma cambia en otras: antes y después de cada artículo, y la lista del resto.
  const cambios = (n.cambios || []).filter((c) => c.bloques && c.bloques.length);
  const conComparacion = new Set(cambios.map((c) => c.norma));
  const resto = ((n.vida || {}).modifica || []).filter((m) => !conComparacion.has(m.id));
  if (!cambios.length && !resto.length) return null;
  const sec = el("section", { clase: "cambios" }, el("h4", {}, "Qué cambia en otras normas ", termino("", "legislación consolidada")));
  if (cambios.length) {
    sec.append(el("p", { clase: "nota", texto: "El texto de los artículos que cambia, antes y después, según las versiones de la legislación consolidada del BOE." }),
      leyendaCambios());
    for (const c of cambios) {
      sec.append(el("details", { clase: "cambio-norma" },
        el("summary", { texto: `${c.relacion} ${c.referencia} (${plural(c.bloques.length, "artículo", "artículos")})` }),
        ...c.bloques.map(vistaBloque),
        c.recortado ? el("p", { clase: "nota", texto: "Hay más cambios: consulta el texto consolidado completo en el BOE." }) : null));
    }
  }
  if (resto.length) {
    sec.append(el("details", { clase: "modifica" },
      el("summary", { texto: cambios.length ? `Otros cambios (${resto.length})` : `Ver la lista (${resto.length})` }),
      el("ul", {}, ...resto.map((m) => el("li", {}, el("strong", { texto: `${m.relacion} ` }), enlaceBoe(m.id, m.texto))))));
  }
  return sec;
}

function lineaTiempoVida(n) {
  const v = n.vida;
  const hitos = [el("li", { clase: "hito hito-inicio" },
    el("span", { clase: "hito-fecha", texto: fechaMedia(n.fecha) }),
    el("span", { clase: "hito-texto", texto: "Se publica en el BOE." }))];
  const recibidos = Object.fromEntries((n.cambios_recibidos || []).map((c) => [c.por, c.bloques]));
  for (const h of v.despues || []) {
    const hito = el("li", { clase: "hito" },
      el("span", { clase: "hito-fecha", texto: h.fecha ? fechaMedia(h.fecha) : "Después" }),
      el("span", { clase: "hito-texto" }, el("strong", { texto: `${h.relacion} ` }), enlaceBoe(h.id, h.texto)));
    if (recibidos[h.id]) {
      hito.append(el("details", { clase: "cambio-norma" }, el("summary", { texto: "Ver el antes y el después" }),
        leyendaCambios(), ...recibidos[h.id].map(vistaBloque)));
    }
    hitos.push(hito);
  }
  const bloque = el("div", { clase: "vida" }, el("ol", { clase: "linea-tiempo" }, ...hitos));
  if (!(v.despues || []).length && !notasSinVigencia(v).length) {
    bloque.append(el("p", { clase: "nota", texto: "Por ahora, el BOE no registra cambios posteriores en esta norma." }));
  }
  const otrasNotas = (v.notas || []).filter((t) => t !== v.entrada_en_vigor || esNotaSinVigencia(t));
  if (otrasNotas.length) {
    bloque.append(el("ul", { clase: "notas-boe" }, ...otrasNotas.map((t) => el("li", { texto: `Nota del BOE: ${t}` }))));
  }
  bloque.append(el("p", { clase: "nota" }, "Según el análisis de la legislación consolidada del BOE (solo relaciones expresas), consultado el ",
    fechaMedia(v.consultado), ". ", el("a", { href: v.enlace, target: "_blank", rel: "noopener", texto: "Texto consolidado" }), " ", termino("", "legislación consolidada")));
  return bloque;
}

function tramitacionVista(t) {
  // Pasos de un real decreto-ley tramitado como proyecto de ley (datos de iniciativas del Congreso).
  const hitos = [el("li", { clase: "hito hito-inicio" },
    el("span", { clase: "hito-fecha", texto: t.presentado ? fechaMedia(t.presentado) : "" }),
    el("span", { clase: "hito-texto" }, `El Congreso acuerda tramitarlo como proyecto de ley (expediente ${t.expediente}). `,
      termino("", "tramitar como proyecto de ley")))];
  for (const p of t.pasos || []) {
    const caducado = /caducad/i.test(p.fase);
    const periodo = p.hasta && p.hasta !== p.desde ? `del ${fechaMedia(p.desde)} al ${fechaMedia(p.hasta)}` : fechaMedia(p.desde);
    const texto = caducado
      ? el("span", { clase: "hito-texto" }, el("strong", { texto: "La tramitación termina sin aprobarse: caduca. " }), termino("", "caducar"))
      : el("span", { clase: "hito-texto", texto: `${p.fase}${p.organo ? ` (${p.organo})` : ""}` });
    hitos.push(el("li", { clase: "hito" }, el("span", { clase: "hito-fecha", texto: caducado ? `Desde el ${fechaMedia(p.desde)}` : periodo }), texto));
  }
  const caja = el("div", { clase: "tramitacion" },
    el("h4", { texto: "Su tramitación como proyecto de ley" }),
    el("ol", { clase: "linea-tiempo" }, ...hitos));
  if (t.resultado) caja.append(el("p", { clase: "nota", texto: `Resultado oficial: ${t.resultado}.` }));
  if ((t.enlaces_bocg || []).length) {
    caja.append(el("p", { clase: "nota" }, "Boletín Oficial de las Cortes: ",
      ...t.enlaces_bocg.flatMap((u, i) => [i ? " · " : "", el("a", { href: u, target: "_blank", rel: "noopener", texto: `documento ${i + 1}` })])));
  }
  return caja;
}

// ---------- Ficha en cuatro preguntas ----------
// Cada pregunta tiene una línea de respuesta y, al desplegarla, el detalle.

function pregunta(texto, respuesta, detalle, extra = null) {
  const cabeza = [el("span", { clase: "pregunta-q", texto }), el("span", { clase: "pregunta-r" }, ...[].concat(respuesta)), extra];
  const hijos = (detalle || []).filter(Boolean);
  if (!hijos.length) return el("div", { clase: "pregunta sin-detalle" }, el("div", { clase: "pregunta-cabeza" }, ...cabeza));
  return el("details", { clase: "pregunta" }, el("summary", { clase: "pregunta-cabeza" }, ...cabeza),
    el("div", { clase: "pregunta-detalle" }, ...hijos));
}

// Pregunta cuya respuesta solo diría que falta el dato, sin nada que desplegar: no hace fila propia, se nombra
// en una línea al final de la lista.
const sinDato = (nombre) => ({ falta: nombre });

function listaPreguntas(...preguntas) {
  const faltan = preguntas.filter((p) => p && p.falta).map((p) => p.falta);
  return el("div", { clase: "preguntas" }, ...preguntas.filter((p) => p && !p.falta),
    faltan.length ? el("p", { clase: "preguntas-sin-datos", texto: `Sin datos: ${faltan.join(", ")}` }) : null);
}

function lineaTipo(n) {
  // "Real decreto-ley ⓘ · Jefatura del Estado · Es el 22.º real decreto-ley de 2026"
  const partes = [];
  const clave = TIPO_A_TERMINO[n.rango];
  if (n.rango) partes.push(clave ? termino(n.rango, clave) : el("span", { texto: n.rango }));
  if (n.organo) partes.push(el("span", { texto: n.organo }));
  const m = (n.numero_oficial || "").match(/^(\d+)\/(\d{4})$/);
  if (m && ["Real Decreto-ley", "Ley", "Ley Orgánica"].includes(n.rango) && n.ambito === "Estatal") {
    const tipo = n.rango === "Real Decreto-ley" ? "real decreto-ley" : n.rango === "Ley" ? "ley estatal" : "ley orgánica";
    partes.push(el("span", { texto: `Es ${n.rango === "Real Decreto-ley" ? "el" : "la"} ${ordinal(Number(m[1]))} ${tipo} de ${m[2]}` }));
  }
  const linea = el("p", { clase: "linea-tipo" });
  partes.forEach((p, i) => { if (i) linea.append(" · "); linea.append(p); });
  return linea;
}

function bloqueCreditos(n) {
  // Gasto aprobado fuera del presupuesto: párrafos literales de la parte dispositiva (boe/presupuestos.py).
  const creditos = n.creditos || [];
  return ["Crédito extraordinario", "Suplemento de crédito"].flatMap((tipo) => {
    const parrafos = creditos.filter((c) => c.tipo === tipo);
    if (!parrafos.length) return [];
    const conCifra = parrafos.some((c) => c.importe != null);
    const estatal = n.ambito === "Estatal";
    const cabecera = el("p", { clase: "dato-clave" },
      el("strong", {}, termino(`Concede ${tipo.toLowerCase()}`, tipo.toLowerCase())),
      parrafos.length === 1 ? ` (copiado de la norma, párrafo ${parrafos[0].parrafo}).` : ` (${parrafos.length} párrafos copiados de la norma).`,
      // Lo común se dice una vez aquí, no en cada crédito.
      conCifra ? " El importe y a dónde va se leen del texto y de su partida presupuestaria: es lo que se autoriza a gastar, no lo gastado." : "");
    if (parrafos.length >= 3) {
      // Muchos créditos: primero las cifras, en una lista; el texto oficial, plegado en cada una.
      return [cabecera, el("ul", { clase: "creditos-lista" }, ...parrafos.map((c) => el("li", {},
        el("span", {}, ...resumenCredito(c, estatal)),
        el("details", { clase: "cita" }, el("summary", { texto: "Texto oficial" }), el("blockquote", { texto: `«${sinNumeracion(c.texto)}»` })))))];
    }
    // Pocos: el párrafo y, detrás, su importe (delante parecería del párrafo anterior si ese no tiene cifra).
    return [cabecera, ...parrafos.flatMap((c) => {
      const resumen = resumenCredito(c, estatal);
      return [el("blockquote", { texto: `«${sinNumeracion(c.texto)}»` }), resumen.length ? el("p", { clase: "dato-clave" }, ...resumen) : null].filter(Boolean);
    })];
  });
}

// Destinos tal como se leen detrás de «A dónde va:» (la clasificación económica, en boe/importes_creditos.py).
const DESTINO_LEGIBLE = {
  "Préstamos y aportaciones de capital (activos financieros)": "un préstamo o una aportación de capital (puede devolverse)",
  "Personal": "sueldos del personal público",
  "Organismos del Estado, que lo gestionan o reparten": "un organismo del Estado, que lo reparte",
};

function cifraEuros(euros) {
  return euros >= 1e6
    ? `${(euros / 1e6).toLocaleString("es-ES", { maximumFractionDigits: 2, useGrouping: "always" })} millones de euros`
    : `${miles(Math.round(euros))} euros`;
}

// Importe de un crédito, leído del texto oficial con su unidad (boe/importes_creditos.py), solo cuando sale de una
// regla segura. Sin cifra segura, una línea que lo dice (solo en normas del Estado). Nunca se suman normas distintas.
function resumenCredito(c, estatal) {
  if (c.importe == null) {
    return estatal ? [el("strong", { texto: "Sin cifra aquí: " }), "no se puede leer con seguridad (está en una tabla o en letra, o no cuadra). Consulta el texto oficial."] : [];
  }
  const suma = /^suma de (\d+) importes/.exec(c.como || "");
  const destinos = (c.destinos || []).map((d) => DESTINO_LEGIBLE[d] || d.charAt(0).toLowerCase() + d.slice(1));
  return [el("strong", { texto: "Importe concedido: " }),
    cifraEuros(c.importe) + (suma ? ` (suma de los ${suma[1]} importes del párrafo)` : c.como === "suma de la tabla" ? " (suma de la tabla de la norma)" : "") +
    (destinos.length ? ` · A dónde va: ${destinos.join("; ")}` : "")];
}

function preguntaQueEs(n) {
  const ficha = n.ficha || {};
  const ok = ficha.estado === "ok";
  const rc = n.resumen_cambios || {};
  const cambia = rc.articulos ? ` Cambia ${plural(rc.articulos, "artículo", "artículos")} de ${plural(rc.normas, "norma", "normas")}.`
    : ((n.vida || {}).modifica || []).length ? ` Modifica ${plural(n.vida.modifica.length, "norma", "normas")}.` : "";
  const oficial = textosOficiales(n);
  // Si la fila «Qué» de «Lo esencial» ya contiene entera la frase que iría aquí, no se repite.
  const citaObjeto = !ok && oficial.objeto ? normalizarCita(primeraFrase(sinNumeracion(oficial.objeto.texto), 230)) : "";
  const queCita = (filasCapa1(n) || []).some(([clave]) => clave === "que") ? normalizarCita(n.capa1.que.cita) : "";
  const repetida = citaObjeto !== "" && queCita.includes(citaObjeto);
  const respuesta = ok
    ? [el("span", { clase: "etiqueta experimental", texto: "IA experimental" }), " ", ficha.que_cambia]
    : oficial.objeto && !repetida
      ? [el("span", { clase: "fuente-respuesta", texto: "Según la propia norma: " }), `«${primeraFrase(sinNumeracion(oficial.objeto.texto), 230)}»`]
      : `${n.rango || "Norma"}${n.organo ? ` (${n.organo})` : ""}.${cambia}`;

  const detalle = [lineaTipo(n)];
  if (!ok && oficial.objeto && !repetida && cambia) detalle.push(el("p", { texto: cambia.trim() }));
  const aprobada = fechaDeLaNorma(n.titulo, n.rango);
  detalle.push(el("p", { clase: "dato-clave" }, el("strong", { texto: "Fechas: " }),
    aprobada ? `es del ${aprobada} (la fecha de su título: cuando se aprobó, firmó o dictó) y se publicó en el BOE el ${fechaMedia(n.fecha)}. ` : `se publicó en el BOE el ${fechaMedia(n.fecha)}. `,
    "Publicarse no es lo mismo que aplicarse: ", termino("cuándo se aplica", "entrada en vigor"), " lo dice la propia norma."));
  if (n.vida && n.vida.entrada_en_vigor && !esNotaSinVigencia(n.vida.entrada_en_vigor)) {
    detalle.push(el("p", { clase: "dato-clave" }, el("strong", {}, termino("Desde cuándo", "entrada en vigor"), " (según el BOE): "), n.vida.entrada_en_vigor));
  } else if (oficial.entrada_en_vigor) {
    detalle.push(el("p", { clase: "dato-clave" }, el("strong", {}, termino("Desde cuándo", "entrada en vigor"), " (copiado de la norma): "),
      `«${sinNumeracion(oficial.entrada_en_vigor.texto).replace(/\n/g, " ")}»`));
  }
  detalle.push(...bloqueCreditos(n));
  if (ok) {
    detalle.push(el("p", { clase: "aviso-ia", role: "note" }, el("strong", { texto: "Puede contener errores. " }),
      ficha.aviso_ia || "Resumen automático experimental: compruébalo siempre en el texto oficial."));
    const citas = ficha.citas || {};
    detalle.push(el("dl", { clase: "apartados" }, ...[
      ["Qué cambia", "que_cambia"], ["A quién afecta", "a_quien_afecta"], ["Desde cuándo", "desde_cuando"], ["Qué tienes que hacer", "que_hacer"],
    ].flatMap(([titulo, campo]) => {
      const dd = el("dd", {}, el("span", { texto: ficha[campo] }));
      const fuentes = Array.isArray(citas[campo]) ? citas[campo] : [];
      if (fuentes.length) {
        const etiqueta = fuentes.length === 1 ? `párrafo ${fuentes[0].parrafo}` : `párrafos ${fuentes.map((c) => c.parrafo).join(", ")}`;
        dd.append(el("details", { clase: "cita" }, el("summary", { texto: `De dónde sale (${etiqueta} del texto oficial)` }),
          ...fuentes.map((c) => el("blockquote", { texto: c.texto }))));
      }
      return [el("dt", { texto: titulo }), dd];
    })));
  } else {
    detalle.push(el("p", { clase: "nota", texto: "Todavía no hay un resumen de esta norma que haya superado las comprobaciones. El titular es una versión simplificada del título oficial; las frases entre comillas están copiadas del texto oficial, sin cambiar nada." }));
  }
  detalle.push(el("p", { clase: "oficial" }, el("strong", { texto: "Título oficial: " }), n.titulo));
  if (n.detalle_error) detalle.push(el("p", { clase: "nota", texto: "No se ha podido cargar el antes y el después de esta norma." }));
  else detalle.push(seccionCambios(n));

  const c = n.clasificacion || {};
  const datos = [["Publicada", fechaLarga(n.fecha)], ["Ámbito", n.ambito], ["Tema", n.tema], ["A quién afecta", n.impacto ? el("span", {}, `${nombreImpacto(n.impacto)}. Estimación con reglas automáticas, no una valoración (`,
    el("a", { href: "como.html#clasificacion", texto: "cómo se calcula" }), ").") : null], ["¿Se votó?", n.decision ? nombreDecision(n.decision) : null], ["Identificador", n.id]];
  const mas = el("details", { clase: "mas-detalles" }, el("summary", { texto: "Datos y clasificación" }),
    el("dl", { clase: "datos" }, ...datos.filter(([, v]) => v).flatMap(([t, v]) => [el("dt", { texto: t }), el("dd", {}, v)])));
  if (n.decision) mas.append(el("p", { clase: "nota", texto: NOTA_SE_VOTO }));
  if (c.metodo === "reglas") {
    mas.append(el("p", { clase: "motivos", texto: `Clasificada con reglas automáticas: ${[...(c.motivos_tema || []), ...(c.motivos_impacto || [])].join(" · ")}.` }));
  } else if (c.metodo === "ia") {
    mas.append(el("p", { clase: "motivos", texto: `Clasificada con IA (${c.modelo}): ${c.motivo || ""}` }));
  }
  detalle.push(mas);
  return pregunta("¿Qué es?", respuesta, detalle);
}

function preguntaPorQue(n) {
  const p = n.preambulo;
  if (!p || !p.parrafos || !p.parrafos.length) {
    return sinDato("por qué");
  }
  const detalle = [
    el("p", { clase: "nota" }, "Párrafos copiados literalmente del preámbulo, donde quien aprueba la norma explica sus motivos. ", termino("", "preámbulo")),
    ...p.parrafos.map((t) => el("blockquote", { texto: t })),
  ];
  if (p.parrafos.length < (p.total_parrafos || 0)) detalle.push(el("p", { clase: "nota", texto: "No se ha podido cargar el resto del preámbulo." }));
  if (p.recortado) detalle.push(el("p", { clase: "nota", texto: "El preámbulo completo sigue en el texto oficial." }));
  return pregunta("¿Por qué?", [el("span", { clase: "fuente-respuesta", texto: "Lo que dice la propia norma en su preámbulo: " }), `«${primeraFrase(p.parrafos[0], 200)}»`], detalle);
}

function preguntaCompetencia(n) {
  // Solo si la norma dice con qué competencia se dicta (disposición «Título competencial»).
  const primero = textosOficiales(n).competencia;
  if (!primero) return null;
  // Si la disposición sigue en otros apartados («El resto de este real decreto se dicta al amparo…»), se usa entera
  // (boe/competencias.py): así cita las mismas reglas que «¿Quién la aplica?».
  const entero = (n.competencias || {}).titulo_competencial;
  const c = entero ? { texto: entero.texto, articulos: entero.reglas } : primero;
  const articulos = c.articulos || [];
  const lista = articulos.length > 1 ? `los artículos ${articulos.slice(0, -1).join(", ")} y ${articulos.at(-1)}` : `el artículo ${articulos[0]}`;
  // Con muchos artículos, el resumen plegado dice cuántos y qué es el 149.1; la lista va en el detalle.
  const muchos = articulos.length > 3;
  const del1491 = muchos && articulos.every((a) => /^149\.1\b/.test(a));
  const respuesta = !articulos.length
    ? [el("span", { clase: "fuente-respuesta", texto: "Según la propia norma: " }), `«${primeraFrase(sinNumeracion(c.texto), 200)}»`]
    : del1491
      ? `Según la propia norma, ${articulos.length} apartados del artículo 149.1 de la Constitución: la lista de materias en las que el Estado tiene la competencia exclusiva.`
      : muchos ? `Según la propia norma, ${articulos.length} artículos de la Constitución.` : `Según la propia norma, ${lista} de la Constitución.`;
  const detalle = [
    ...(muchos ? [el("p", { clase: "dato-clave" }, el("strong", { texto: "Artículos que cita: " }), `${lista} de la Constitución.`)] : []),
    el("p", { clase: "nota" }, entero ? "Disposición copiada literalmente de la norma, con todos sus apartados, donde dice qué " : "Párrafo copiado literalmente de la norma, donde dice qué ",
      termino("competencia", "competencia"), " usa para aprobarla."),
    ...c.texto.split("\n").map((t) => el("blockquote", { texto: t })),
    el("p", { clase: "nota", texto: "Es la competencia que la norma dice usar. Si una comunidad autónoma (o el Estado, en una norma autonómica) cree que invade la suya, puede llevarla al Tribunal Constitucional." }),
  ];
  return pregunta("¿Con qué competencia?", respuesta, detalle);
}

// ¿A quién obliga? y ¿Quién la aplica? (boe/competencias.py): reglas fijas sobre los metadatos del BOE y el título
// competencial, sin IA. Arriba lo esencial; en el detalle, el motivo, el párrafo «Ámbito de aplicación» copiado y lo
// que el dato no dice.
const REPARTO_LEGIBLE = { estado: "del Estado", compartida: "compartida", depende: "depende" };

function preguntaQuienAplica(n) {
  const c = n.competencias;
  if (!c || !c.a_quien || !c.quien_aplica) return null;
  const a = c.a_quien;
  const q = c.quien_aplica;
  const ambito = c.ambito_aplicacion;
  if (a.valor === "sin_dato" && q.valor === "sin_dato" && !ambito) return null;
  const conMayuscula = (t) => t.charAt(0).toUpperCase() + t.slice(1);
  const motivoA = a.motivo || "";
  const motivoQ = q.motivo || "";
  // Con párrafo «Ámbito de aplicación», arriba van las palabras de la propia norma en lugar del texto genérico.
  const obliga = ambito && a.valor === "general"
    ? [el("span", { clase: "fuente-respuesta", texto: "según la propia norma, " }), `«${primeraFrase(sinNumeracion(ambito.texto), 160)}»`]
    : [a.texto];
  // Correcciones, tribunales, avisos y tratados no se aplican por sí mismos: arriba no se dice «Quién la aplica: Sin dato».
  const noSeAplica = q.valor === "sin_dato" && ["tribunal", "corrige", "informa", "exterior"].includes(a.valor);
  const respuesta = [el("strong", { texto: "A quién obliga: " }), ...obliga, ". ",
    ...(noSeAplica ? [] : [el("strong", { texto: "Quién la aplica: " }), `${q.texto}.`]),
    // Providencia con el artículo 161.2: la suspensión es lo que cambia algo ya, y va arriba.
    ...(a.valor === "tribunal" && /161\.2/.test(motivoA) ? [" La norma recurrida queda suspendida (artículo 161.2 de la Constitución)."] : [])];

  const detalle = [el("p", { clase: "dato-clave" }, el("strong", { texto: "A quién obliga: " }), `${a.texto}.`, motivoA ? ` ${conMayuscula(motivoA)}.` : "")];
  if (ambito) {
    detalle.push(el("p", { clase: "nota", texto: "Párrafo «Ámbito de aplicación» copiado literalmente de la norma:" }),
      ...ambito.texto.split("\n").map((t) => el("blockquote", { texto: t })));
    if (/:\s*$/.test(ambito.texto)) detalle.push(el("p", { clase: "nota", texto: "El párrafo sigue en el texto oficial." }));
  }
  detalle.push(el("p", { clase: "dato-clave" }, el("strong", { texto: "Quién la aplica: " }), `${q.texto}.`));
  const reglas = q.detalle_reglas || [];
  if (reglas.length && q.valor !== "comunidad") {
    detalle.push(el("p", { clase: "nota" }, "Según su ", termino("título competencial", "competencia"), ", leído con el artículo 149 de la Constitución:"),
      el("ul", {}, ...reglas.map((r) => el("li", {}, el("strong", { texto: `${r.regla}, ` }), `${r.materia}: ${REPARTO_LEGIBLE[r.reparto] || r.reparto}`,
        r.matiz ? `, porque ${r.matiz}.` : "."))));
  } else if (motivoQ) {
    detalle.push(el("p", { clase: "nota", texto: `${conMayuscula(motivoQ)}.` }));
  }
  if (q.aviso) detalle.push(el("p", { clase: "nota", texto: q.aviso }));
  detalle.push(el("p", { clase: "no-dice" }, el("span", { clase: "no-dice-etiqueta", texto: "Lo que este dato no dice: " }),
    "es lo que afirma la propia norma, leído con reglas fijas y sin IA. Una comunidad autónoma puede discutirlo y el Tribunal Constitucional puede decir otra cosa. No dice qué organismo concreto la gestiona en cada sitio ni el papel de los ayuntamientos. ",
    el("a", { href: "guia.html#g-decide", texto: "Quién decide qué, por temas" }), " · ",
    el("a", { href: "como.html#competencias", texto: "Cómo se calcula" }), "."));
  return pregunta("¿A quién obliga y quién la aplica?", respuesta, detalle);
}

const RANGOS_DE_GOBIERNO = ["Real Decreto", "Decreto", "Orden", "Resolución", "Circular", "Instrucción", "Corrección (errores o erratas)"];

// Qué hizo el Senado con la ley (boe.senado).
const SENADO_EN_FICHA = {
  sin_cambios: () => "La aprobaron las Cortes Generales. El Senado no la cambió.",
  con_enmiendas: (s) => `La aprobaron las Cortes Generales. El Senado la cambió con enmiendas y el Congreso ${
    { todas: "las aceptó todas", en_parte: "aceptó una parte", ninguna: "las rechazó todas" }[s.congreso] || "votó después si las aceptaba"}.`,
  veto: (s) => `La aprobaron las Cortes Generales. El Senado la vetó${s.congreso === "veto_levantado" ? " y el Congreso levantó el veto: se publicó con su texto" : ""}.`,
  veto_por_rechazo: () => "La aprobaron las Cortes Generales. El Senado rechazó el texto por mayoría absoluta y lo registra como veto.",
};

const QUE_VOTO_LEY = {
  dictamen: "la votación del texto final (dictamen)", conjunto: "la votación de conjunto, que en las leyes orgánicas exige mayoría absoluta (176)",
  senado_veto: "la votación para levantar el veto del Senado", senado_conjunto: "la votación de conjunto tras las enmiendas del Senado",
};

function lineaVotacionLey(v, que) {
  const t = v.totales;
  const g = gruposPorVoto(v);
  let linea = `${que} en el Congreso (${fechaCorta(v.fecha)} ${v.fecha.slice(0, 4)}): ${t.afavor} sí, ${t.enContra} no${t.abstenciones ? `, ${t.abstenciones} abstenciones` : ""}.`;
  if (v.grupos) {
    if (g["Sí"].length) linea += ` A favor: ${g["Sí"].join(", ")}.`;
    if (g["No"].length) linea += ` En contra: ${g["No"].join(", ")}.`;
    if (g["Abstención"].length) linea += ` Abstención: ${g["Abstención"].join(", ")}.`;
  }
  return linea;
}

// Reformas de la Constitución (art. 167): tres quintos de cada Cámara; el Pleno vota el texto una sola vez (lectura única).
const QUE_VOTO_REFORMA = "la votación de conjunto, que en las reformas de la Constitución exige tres quintos (210 de 350)";

function detalleVotacionLey(v, que, reforma) {
  const explicacion = reforma && v.etapa === "conjunto" ? QUE_VOTO_REFORMA : QUE_VOTO_LEY[v.etapa] || "votación";
  const partes = [el("p", { clase: "nota", texto: `${mayusculaInicial(explicacion)}, ${fechaMedia(v.fecha)}${v.telematicos ? ` (${v.telematicos} votos telemáticos)` : ""}.` })];
  if (v.grupos) partes.push(bloqueGrupos(v));
  else partes.push(barraVotos(votosTotales(v.totales), { etiqueta: que }),
    el("p", { clase: "nota" }, "Votación pública por llamamiento: el Congreso solo publica los totales. ", termino("", "votación por llamamiento")));
  if (v.fuente) partes.push(el("p", { clase: "nota" }, el("a", { href: v.fuente, target: "_blank", rel: "noopener", texto: "Votación oficial (datos abiertos del Congreso)" })));
  return partes;
}

function preguntaLey(titulo, n) {
  const s = n.senado, vl = n.votacion_ley || {};
  const lineas = [], detalle = [];
  if (vl.final) {
    lineas.push(lineaVotacionLey(vl.final, "Aprobada"));
    detalle.push(...detalleVotacionLey(vl.final, "Votación final", vl.reforma_constitucional));
  } else if (/competencia legislativa plena/i.test(vl.tramitacion || "")) {
    lineas.push("La aprobó una comisión del Congreso con competencia legislativa plena, sin votación final en el Pleno.");
    detalle.push(el("p", { clase: "nota" }, "Con ", termino("competencia legislativa plena", "competencia legislativa plena"),
      ", la comisión aprueba la ley en nombre del Congreso: no hay votación final en el Pleno."));
  } else if (vl.congreso) {
    lineas.push("La aprobaron las Cortes Generales; su votación final en el Pleno del Congreso no está en los datos abiertos.");
  }
  if (s) {
    const senado = (SENADO_EN_FICHA[s.resultado] || (() => ""))(s).replace("La aprobaron las Cortes Generales. ", "");
    if (!vl.final && !vl.congreso) lineas.push("La aprobaron las Cortes Generales.");
    lineas.push(senado);
  }
  if (vl.tras_senado) {
    lineas.push(lineaVotacionLey(vl.tras_senado, vl.tras_senado.etapa === "senado_veto" ? "Veto levantado" : "Tras el Senado, votación de conjunto"));
    detalle.push(...detalleVotacionLey(vl.tras_senado, "Tras el Senado"));
  }
  const presentadas = s && s.enmiendas_presentadas != null
    ? `En el Senado se presentaron ${plural(s.enmiendas_presentadas, "enmienda", "enmiendas")}${s.vetos_presentados ? ` y ${plural(s.vetos_presentados, "propuesta de veto", "propuestas de veto")}` : ""}` +
      (vl.votaciones_enmiendas_senado ? `; el Congreso votó las aprobadas en ${plural(vl.votaciones_enmiendas_senado, "votación", "votaciones")}. ` : ". ") : "";
  detalle.push(leyendaVotos(), el("p", { clase: "nota" }, presentadas, "Voto por grupo parlamentario: lo que votó la mayoría de sus diputados; no se muestran votos individuales. ",
    "El Senado puede cambiar una ley con ", termino("enmiendas", "enmiendas del Senado"), " o ", termino("vetarla", "veto del Senado"), "; la última palabra la tiene el Congreso. ",
    s ? el("a", { href: s.url, target: "_blank", rel: "noopener", texto: `Expediente ${s.expediente} en el Senado` }) : ""));
  const barra = vl.final ? barraVotos(votosTotales(vl.final.totales), { etiqueta: "Votación final en el Congreso:" }) : undefined;
  return pregunta(titulo, lineas.filter(Boolean).join(" "), detalle, barra);
}

function preguntaQuienApoyo(n) {
  const titulo = "¿Quién la apoyó?";
  const congreso = n.congreso;
  if (congreso && congreso.convalidacion) {
    const c = congreso.convalidacion;
    const t = c.totales;
    const g = gruposPorVoto(c);
    let linea = `${c.resultado === "convalidado" ? "Convalidado" : "Derogado"} en el Congreso: ${t.afavor} sí, ${t.enContra} no.`;
    if (!c.solo_totales) {
      if (g["Sí"].length) linea += ` A favor: ${g["Sí"].join(", ")}.`;
      if (g["No"].length) linea += ` En contra: ${g["No"].join(", ")}.`;
    }
    const detalle = [
      el("p", { clase: `resultado-votacion ${c.resultado}`, texto: resumenVotacion(c) }),
      el("p", { clase: "nota" }, margen(c), " ",
        c.resultado === "convalidado" ? termino("¿Qué es convalidar?", "convalidar") : termino("¿Qué es derogar?", "derogar")),
      contextoLegislatura(congreso.rdl),
      congreso.discrepancia ? el("p", { clase: "nota", texto: congreso.discrepancia }) : null,
      leyendaVotos(),
    ];
    if (c.solo_totales) {
      detalle.push(barraVotos(votosTotales(t), { etiqueta: "Total" }),
        el("p", { clase: "nota" }, c.nota || "", " ", /llamamiento/.test(c.nota || "") ? termino("", "votación por llamamiento") : ""));
    } else {
      detalle.push(bloqueGrupos(c), el("p", { clase: "nota" }, "Voto por grupo parlamentario; el ", termino("voto telemático", "voto telemático"),
        " cuenta como voto. En el ", termino("Grupo Mixto", "grupo mixto"), " se desglosa por lista cuando votan distinto. No se muestran votos individuales."));
    }
    if (c.fuente_pdf) detalle.push(el("p", { clase: "nota" }, el("a", { href: c.fuente_pdf, target: "_blank", rel: "noopener", texto: "Votación oficial (PDF)" })));
    return pregunta(titulo, linea, detalle, barraVotos(votosTotales(t), { etiqueta: "Votación en el Congreso:" }));
  }
  if (congreso && congreso.organo === "Diputación Permanente") {
    return pregunta(titulo, `${congreso.estado === "convalidado" ? "Convalidado" : "Derogado"} por la Diputación Permanente del Congreso.`, [
      el("p", { texto: congreso.nota || "" }),
      el("p", { clase: "nota" }, "Con las Cortes disueltas, la ", termino("Diputación Permanente", "diputación permanente"),
        " decide si se ", termino("convalida", "convalidar"), " o se ", termino("deroga", "derogar"), " cada real decreto-ley."),
      contextoLegislatura(congreso.rdl),
    ]);
  }
  if (congreso || n.rango === "Real Decreto-ley") {
    const linea = congreso && congreso.estado === "pendiente de votación" ? "Pendiente de votación en el Congreso."
      : "No tenemos datos de su votación de convalidación.";
    return pregunta(titulo, linea, [
      congreso && congreso.nota ? el("p", { texto: congreso.nota }) : null,
      el("p", { clase: "nota" }, "El Congreso debe ", termino("convalidarlo", "convalidar"), " o ", termino("derogarlo", "derogar"),
        " en 30 días hábiles; con las Cortes disueltas lo hace la ", termino("Diputación Permanente", "diputación permanente"), ", cuyas votaciones no están en los datos abiertos."),
    ]);
  }
  if (n.ambito !== "Estatal" && /^(Ley|Ley Foral|Decreto-ley)$/.test(n.rango || "")) {
    return sinDato("quién la apoyó");
  }
  if (n.rango === "Ley" || n.rango === "Ley Orgánica") {
    return n.senado || n.votacion_ley ? preguntaLey(titulo, n)
      : sinDato("quién la apoyó");
  }
  if (n.rango === "Sentencia" || n.rango === "Providencia") {
    return pregunta(titulo, "Es una decisión de un tribunal: no hay votación política.", []);
  }
  if (RANGOS_DE_GOBIERNO.includes(n.rango)) {
    return pregunta(titulo, `No se vota en el Parlamento: es una norma del Gobierno o la Administración${n.organo ? ` (${n.organo})` : ""}.`, []);
  }
  return sinDato("quién la apoyó");
}

// Lo que decidió el Tribunal Constitucional (boe.sentencias_tc), por norma juzgada.
const RESULTADO_TC = {
  nulidad: "declaró inconstitucional y nula una parte o toda la norma",
  inconstitucional_sin_nulidad: "la declaró inconstitucional en parte, sin anularla",
  desestima: "desestimó el recurso o la cuestión",
  pierde_objeto: "lo dio por terminado sin pronunciarse sobre el fondo, porque el asunto había perdido su objeto",
  extinguido: "dio por terminado el asunto",
  inadmite: "no lo admitió",
  constitucional: "la consideró constitucional",
  levanta_suspension: "levantó la suspensión de la norma recurrida",
  mantiene_suspension: "mantuvo la suspensión de la norma recurrida, al menos en parte",
};
const NOMBRE_RESULTADO_TC_FICHA = {
  nulidad: "nulidad en todo o en parte", inconstitucional_sin_nulidad: "inconstitucional sin nulidad", desestima: "desestimación",
  pierde_objeto: "pérdida de objeto, sin entrar en el fondo", extinguido: "extinción", inadmite: "inadmisión", constitucional: "constitucional",
  levanta_suspension: "se levanta la suspensión", mantiene_suspension: "se mantiene la suspensión",
};
const mayusculaInicial = (t) => t.charAt(0).toUpperCase() + t.slice(1);
const cualTc = (s) => `${s.rango === "Auto" ? "auto" : "sentencia"} ${s.numero}`;
const fechaTc = (s) => (s.fecha ? `${fechaCorta(s.fecha)} ${s.fecha.slice(0, 4)}` : "");

function decisionesTc(n) {
  const partes = [], detalle = [];
  const lista = n.sentencias_tc || [];
  if (lista.length > 2) {
    // Muchas sentencias sobre la misma norma: se resumen por resultado y se listan en el detalle.
    const cuenta = {};
    for (const s of lista) cuenta[s.resultado] = (cuenta[s.resultado] || 0) + 1;
    partes.push(`El Tribunal Constitucional se pronunció sobre esta norma en ${miles(lista.length)} sentencias o autos (${fechaTc(lista[0])} a ${fechaTc(lista[lista.length - 1])}): ` +
      Object.entries(cuenta).sort((a, b) => b[1] - a[1]).map(([r, k]) => `${NOMBRE_RESULTADO_TC_FICHA[r] || r}, ${miles(k)}`).join("; ") + ".");
  } else {
    for (const s of lista) partes.push(`El Tribunal Constitucional ${RESULTADO_TC[s.resultado] || "se pronunció"} (${cualTc(s)}, ${fechaTc(s)}).`);
  }
  if (lista.length) {
    detalle.push(el("ul", { clase: "lista-sentencias" }, ...lista.map((s) => el("li", {},
      `${mayusculaInicial(cualTc(s))}, ${fechaTc(s)}${s.tipo ? ` (${s.tipo.toLowerCase()} ${s.asunto || ""})`.replace(" )", ")") : ""}`,
      s.texto ? `: «${s.texto}». ` : ". ", enlaceBoe(s.id, "Texto en el BOE")))));
  }
  const r = n.resuelto_por;
  if (r) {
    partes.push(`Resuelto por la ${cualTc(r)} del Tribunal Constitucional (${fechaTc(r)}): ${r.resultados.map((x) => RESULTADO_TC[x] || x).join("; ")}.`);
    detalle.push(el("p", { clase: "nota" }, enlaceBoe(r.id, `Sentencia ${r.numero} en el BOE`)));
  }
  return { partes, detalle };
}

// Etiquetas de relación del BOE (legislación consolidada) en lenguaje llano, solo en el resumen plegado: el
// detalle (línea de tiempo) mantiene la literal. «Se declara» se queda: según el caso es una sentencia, un auto o
// la vigencia de algo, y traducirlo podría equivocarse. Lo que no está aquí se muestra tal cual.
const RELACION_LEGIBLE = {
  "Se modifica": "La cambia otra norma",
  "Se dicta de conformidad": "Otra norma la desarrolla o aplica",
  "Se dicta en relación": "Otra norma se aprueba en relación con ella",
  "Se deroga": "Otra norma la deroga (en todo o en parte)",
  "Se deja sin efecto": "Otra norma la deja sin efecto (en todo o en parte)",
  "Se añade": "Otra norma le añade algo",
  "Se sustituye": "Otra norma sustituye una parte",
  "Se suprime": "Otra norma suprime una parte",
  "Corrección de errores": "Se corrigen errores", "Se corrigen errores": "Se corrigen errores",
  "Corrección de erratas": "Se corrigen erratas", "Se corrigen erratas": "Se corrigen erratas",
  "Se publica acuerdo de convalidación": "Se publica su convalidación",
  "Recurso": "Recurso de inconstitucionalidad", "Cuestión": "Cuestión de inconstitucionalidad",
  "Conflicto": "Conflicto ante el Tribunal Constitucional",
};

// Un real decreto-ley derogado por el Congreso: el BOE consolidado lo anota como «Se deroga · por Resolución de…»
// (la del Congreso que publica la derogación). No es otra norma que lo deroga después.
const esDerogacionDelCongreso = (n, h) => n.rango === "Real Decreto-ley" && n.congreso && n.congreso.estado === "derogado" &&
  h.relacion === "Se deroga" && /^por Resolución de/i.test(h.texto || "");
const relacionLegible = (n, h) => (esDerogacionDelCongreso(n, h) ? "Se publica su derogación por el Congreso" : RELACION_LEGIBLE[h.relacion] || h.relacion);

function preguntaDespues(n) {
  const v = n.vida;
  const t = n.tramitacion;
  const partes = [];
  const detalle = [];
  // Sus correcciones de errores o erratas, del BOE del día (exportar.enlazar_correcciones): se saben aunque el
  // BOE no tenga versión consolidada.
  const corregida = n.corregida_por || [];
  const idsCorreccion = new Set(corregida.map((c) => c.id));
  let primero = []; // la nulidad y la pérdida de vigencia, delante de todo, como en «Después»
  if (v && v.consolidada) {
    // Las sentencias del Constitucional ya van aparte, con su fecha y su resultado; las correcciones, también.
    const conSentencia = new Set((n.sentencias_tc || []).map((s) => s.id));
    const despues = (v.despues || []).filter((h) => !conSentencia.has(h.id) && !idsCorreccion.has(h.id));
    const declarado = declaracionTribunal(despues, n.sentencias_tc || []);
    primero = [...(declarado ? [declarado] : []), ...notasSinVigencia(v)].map((x) => `${mayusculaInicial(x.texto)}.`);
    const resto = despues.filter((h) => !(declarado && declarado.casan.includes(h)));
    if (resto.length) partes.push(resto.map((h) => `${relacionLegible(n, h)}${h.fecha ? ` (${fechaCorta(h.fecha)} ${h.fecha.slice(0, 4)})` : ""}`).join(" · ") + "."); // con año: hay normas de 2023 y 2024
    else if (!(primero.length || (n.sentencias_tc || []).length || corregida.length)) partes.push("Nada por ahora, según el BOE.");
    detalle.push(lineaTiempoVida(n));
  } else if (!t) {
    partes.push(corregida.length ? "El BOE no tiene (todavía) una versión consolidada: de otros cambios, sin datos."
      : "Sin datos: el BOE no tiene (todavía) una versión consolidada de esta norma.");
  }
  if (corregida.length) {
    partes.unshift(corregida.map((c) => `${c.relacion === "Corrección de erratas" ? "Se corrigen erratas" : "Se corrigen errores"} (${fechaCorta(c.fecha)} ${c.fecha.slice(0, 4)})`).join(" · ") + ".");
    detalle.push(el("ul", { clase: "lista-sentencias" }, ...corregida.map((c) => el("li", {},
      `${c.relacion}, publicada el ${fechaMedia(c.fecha)}: `, el("a", { href: `#${c.id}`, texto: "ver la corrección" })))));
  }
  partes.unshift(...primero);
  if (t) {
    partes.push(/caducad/i.test(t.resultado || "") ? "Su tramitación como proyecto de ley caducó." : `Se tramita como proyecto de ley${t.resultado ? ` (${t.resultado})` : ""}.`);
    detalle.push(tramitacionVista(t));
  }
  const tc = n.congreso && n.congreso.tramitacion;
  if (tc && !t) partes.push(`El Congreso votó también: ${tc.resultado}.`);
  const tribunal = decisionesTc(n);
  if (tribunal.partes.length && partes[0] && partes[0].startsWith("Sin datos")) partes.shift(); // si hay sentencia, sí hay algo que contar
  partes.push(...tribunal.partes);
  detalle.push(...tribunal.detalle);
  if (partes.length === 1 && partes[0].startsWith("Sin datos:") && !detalle.filter(Boolean).length) return sinDato("qué pasó después");
  return pregunta("¿Qué ha pasado después?", partes.join(" "), detalle);
}

// Lo que la norma encarga (boe.encargos): frases literales y, aparte, las normas posteriores que dicen
// desarrollarla. Sin veredictos y sin asociar ninguna norma a un encargo concreto.
function plazoEncargo(e, conFecha) {
  const aPartir = e.sentido === "a_partir_de";
  const fecha = aPartir ? e.desde_fecha : e.vence;
  const desde = e.desde_texto ? ` desde ${e.desde_texto}` : "";
  const cuando = conFecha && fecha ? ` (${e.vence_aprox ? "hacia el" : "el"} ${fechaMedia(fecha)})` : "";
  return `${aPartir ? "A partir de" : "Como máximo"} ${e.plazo_texto}${desde}${cuando}.`;
}

// La frase literal y, si acaba en «:», los párrafos de la lista que sigue (con su propia numeración). La marca de
// lista cortada no es texto del BOE: va fuera de la cita.
const MARCA_SIGUE = "(sigue en el texto oficial)";
function citaEncargo(e) {
  const apartados = e.apartados || [];
  return [el("blockquote", {}, sinNumeracion(e.frase), ...apartados.filter((p) => p !== MARCA_SIGUE).map((p) => el("p", { texto: p }))),
    apartados.includes(MARCA_SIGUE) ? el("p", { clase: "nota", texto: MARCA_SIGUE }) : null].filter(Boolean);
}

function listaEncargos(encargos, conFecha = true) {
  return el("ul", { clase: "lista-sentencias" }, ...encargos.map((e) => el("li", {},
    e.lugar ? el("strong", { texto: `${e.lugar}. ` }) : null,
    e.tipo === "plazo" ? plazoEncargo(e, conFecha) : null,
    ...citaEncargo(e))));
}

function normasEnlazadas(normas, campo) {
  return el("ul", { clase: "lista-sentencias" }, ...normas.map((x) => el("li", {},
    `${fechaMedia(x.fecha)}: `, el("a", { href: `#${x.id}`, texto: x[campo] }))));
}

function preguntaEncargos(n) {
  const encargos = n.encargos || [];
  if (!encargos.length) return null;
  const propios = encargos.filter((e) => !e.en_texto_modificado);
  const plazos = propios.filter((e) => e.tipo === "plazo");
  const habilitaciones = propios.filter((e) => e.tipo === "habilitacion");
  const concretas = habilitaciones.filter((e) => e.alcance !== "generica");
  const generales = habilitaciones.filter((e) => e.alcance === "generica");
  const ajenos = encargos.filter((e) => e.en_texto_modificado);
  // Derogado: se conservan las frases, sin fechas calculadas ni «Qué ha llegado».
  const c = n.rango === "Real Decreto-ley" ? n.congreso : null;
  const derogado = c && c.estado === "derogado";
  const derogacion = derogado ? `${c.organo === "Diputación Permanente" ? "La Diputación Permanente del Congreso" : "El Congreso"} derogó este real decreto-ley.` : "";

  const aviso = ["Frases copiadas de la norma y localizadas con reglas automáticas, no con IA: puede faltar alguna."];
  if (encargos.some((e) => e.tipo === "habilitacion" && !e.revisada)) aviso.push("Las habilitaciones no se han revisado una a una.");
  if (!derogado && plazos.some((e) => e.vence || e.desde_fecha)) aviso.push("Las fechas son un cálculo aproximado a partir del plazo.");
  const detalle = [el("p", { clase: "nota", texto: aviso.join(" ") })];
  if (derogado) detalle.unshift(el("p", {}, el("strong", { texto: derogacion })));
  else if (c && c.estado === "pendiente de votación") detalle.unshift(el("p", {}, el("strong", { texto: "Pendiente de votación en el Congreso." })));

  if (plazos.length) detalle.push(el("h4", { texto: "Con plazo" }), listaEncargos(plazos, !derogado));
  if (habilitaciones.length) detalle.push(el("h4", { texto: "Habilitaciones, sin plazo" }));
  if (concretas.length) detalle.push(listaEncargos(concretas, !derogado));
  if (generales.length) {
    const lugares = generales.map((e) => e.lugar).filter(Boolean).join("; ");
    detalle.push(el("p", { clase: "nota", texto: `${plural(generales.length, "habilitación general", "habilitaciones generales")} para el desarrollo o la aplicación de la propia norma${lugares ? ` (${lugares})` : ""}.` }),
      el("details", { clase: "cita" }, el("summary", { texto: generales.length === 1 ? "Ver la frase" : "Ver las frases" }),
        ...generales.flatMap(citaEncargo)));
  }
  if (ajenos.length) {
    detalle.push(el("h4", { texto: "En el texto de otras normas que modifica" }),
      el("p", { clase: "nota", texto: "No son encargos propios de esta norma: están en la redacción que da a otra. Van sin fecha." }));
    for (const norma of new Set(ajenos.map((e) => e.norma_modificada || null))) {
      const titulo = norma ? `En el texto que modifica ${/^real/i.test(norma) ? "del" : "de la"} ${norma}` : "En el texto de otra norma que modifica";
      detalle.push(el("p", {}, el("strong", { texto: titulo })),
        listaEncargos(ajenos.filter((e) => (e.norma_modificada || null) === norma), false));
    }
  }

  const desarrollos = derogado ? null : n.desarrollos;
  const citas = n.citas_preambulo || [];
  if (desarrollos) {
    detalle.push(el("h4", { texto: "Qué ha llegado" }));
    if (desarrollos.length) {
      detalle.push(el("p", { texto: `Normas publicadas después, hasta el ${fechaMedia(n.encargos_corte)}, que dicen en su título desarrollarla:` }),
        normasEnlazadas(desarrollos, "titulo"));
    } else {
      detalle.push(el("p", { texto: `Entre las normas de la sección I del BOE que recoge esta web, publicadas hasta el ${fechaMedia(n.encargos_corte)}, ningún título dice desarrollar esta norma. Esto no indica si los encargos se han cumplido.` }));
    }
    detalle.push(el("p", { clase: "nota", texto: "Para esto solo se mira el título de cada norma: puede haberlas que la desarrollen sin decirlo en él. Ninguna se asocia a un encargo concreto." }));
    if (citas.length) {
      detalle.push(el("details", { clase: "cita" },
        el("summary", { texto: `${plural(citas.length, "norma posterior la cita", "normas posteriores la citan")} en su preámbulo` }),
        el("p", { clase: "nota", texto: "Citarla no es desarrollarla. Solo se mira el extracto del preámbulo que guarda esta web." }),
        normasEnlazadas(citas, "titular")));
    }
  }

  const resumen = [];
  if (plazos.length) resumen.push(plural(plazos.length, "encargo con plazo", "encargos con plazo"));
  if (habilitaciones.length) resumen.push(plural(habilitaciones.length, "habilitación", "habilitaciones"));
  const respuesta = [resumen.length ? `${resumen.join(" y ")}.`
    : `${plural(ajenos.length, "frase", "frases")} en el texto de otras normas que modifica.`];
  if ((desarrollos || []).length) respuesta.push(` ${plural(desarrollos.length, "norma posterior dice", "normas posteriores dicen")} en su título desarrollarla.`);
  if (derogado) respuesta.unshift(`${derogacion} `);
  return pregunta(derogado ? "¿Qué encargaba?" : "¿Qué encarga y qué ha llegado?", respuesta.join(""), detalle);
}

// ---------- Compartir ----------

function enlaceFicha(id) {
  // Enlace limpio a la ficha: la página actual sin parámetros y con #BOE-… (la semana se deduce del id).
  const url = new URL(location.href);
  url.search = "";
  url.hash = id;
  return url.href;
}

function contextoCompartir(n) {
  // «Real Decreto · publicado el 28 nov 2026 · BOE-A-2026-25029»; se omite lo que falte.
  const fecha = n.fecha ? aFecha(n.fecha).toLocaleDateString("es-ES", { day: "numeric", month: "short", year: "numeric" }).replace(".", "") : "";
  return [n.rango, fecha && `publicado el ${fecha}`, n.id].filter(Boolean).join(" · ");
}

async function compartirNorma(n, aviso) {
  const url = enlaceFicha(n.id);
  const texto = [titular(n), contextoCompartir(n)].filter(Boolean).join("\n");
  const datos = { title: `${titular(n)} · El BOE en llano`, text: texto, url };
  try {
    if (navigator.share) { await navigator.share(datos); return; }
    await navigator.clipboard.writeText(`${texto}\n${url}`);
    aviso.textContent = "Texto y enlace copiados";
  } catch (error) {
    if (error && error.name === "AbortError") return; // la persona cerró el menú de compartir
    // Sin portapapeles (p. ej. página sin HTTPS): se enseña el enlace para copiarlo a mano.
    aviso.textContent = url;
  }
  setTimeout(() => { aviso.textContent = ""; }, 4000);
}

function botonCompartir(n) {
  const aviso = el("span", { clase: "compartir-aviso", role: "status" });
  const boton = el("button", { type: "button", clase: "boton-compartir", onclick: () => compartirNorma(n, aviso) },
    el("span", { "aria-hidden": "true", texto: "↗ " }), "Compartir");
  return el("p", { clase: "compartir" }, boton, aviso);
}

// Identificador del BOE (enlazado a la norma) y botón para copiarlo.
async function copiarTexto(texto) {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(texto); return true; }
  } catch (e) { /* se prueba el respaldo */ }
  const t = el("textarea", { readonly: "", "aria-hidden": "true" });
  t.style.position = "fixed"; // por CSSOM: el atributo style en línea lo bloquea la política de seguridad (style-src 'self')
  t.style.opacity = "0";
  t.value = texto;
  document.body.appendChild(t);
  t.select();
  let ok = false;
  try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
  t.remove();
  return ok;
}

function identificadorBoe(n, enlace) {
  const boton = el("button", { type: "button", clase: "boton-compartir", "aria-live": "polite", texto: "Copiar" });
  let espera;
  boton.onclick = async () => {
    if (!await copiarTexto(n.id)) return;
    boton.textContent = "Copiado";
    clearTimeout(espera);
    espera = setTimeout(() => { boton.textContent = "Copiar"; }, 2000);
  };
  return el("p", { clase: "compartir" },
    el("span", { texto: "Identificador BOE: " }),
    el("a", { href: enlace, target: "_blank", rel: "noopener", texto: n.id }),
    boton);
}

// ---------- El recorrido de la norma ----------
// Una tira de pasos (quién la aprueba, el BOE, la entrada en vigor, el Congreso…) para ver de un vistazo
// lo que la ficha cuenta con palabras. Solo hechos con fecha o estado de los datos; lo que no sabemos se
// dice «sin dato» y nunca se pinta como si no hubiera ocurrido. Estados: hecho, pendiente, no (derogado,
// vetado), neutro (no aplica o terminó sin resultado, como una tramitación caducada) y sin-dato.

const ICONO_PASO = { hecho: "✓", pendiente: "…", no: "✕", neutro: "–", "sin-dato": "?", novedad: "•" };
const ESTADO_PASO = { hecho: "hecho", pendiente: "pendiente", no: "resultado en contra", neutro: "sin votación o sin resultado", "sin-dato": "sin dato", novedad: "hay novedades" };

const paso = (estadoPaso, nombre, detalle = "", ayuda = "", corto = nombre, enlace = null) => ({ estado: estadoPaso, nombre, detalle, ayuda, corto, enlace });
const fechaPaso = (iso) => (iso ? `${fechaCorta(iso)} ${iso.slice(0, 4)}` : "");

// Sin fecha del BOE, la calculada desde la frase de la propia norma (exportar.vigencia_desde_frase), diciendo de dónde sale.
const REGLA_VIGOR = { mismo_dia: "el mismo día de su publicación", dia_siguiente: "el día siguiente al de su publicación", mes_siguiente: "el día primero del mes siguiente al de su publicación", fecha_escrita: "la fecha que fija" };
function pasoVigor(n) {
  const c = !n.fecha_vigencia && n.vigencia_calculada;
  if (c) {
    const hoy = (estado.indice && estado.indice.generado || new Date().toISOString()).slice(0, 10);
    const ayuda = `Calculado con la frase de la norma: «${c.frase.replace(/\.$/, "")}». En sus datos, el BOE no da esta fecha o la que da es imposible.`;
    const segun = `según la propia norma, ${REGLA_VIGOR[c.regla] || "su texto"}`;
    return c.fecha <= hoy ? paso("hecho", "En vigor", `desde el ${fechaPaso(c.fecha)} (${segun})`, ayuda, "En vigor")
      : paso("pendiente", "Entra en vigor", `el ${fechaPaso(c.fecha)} (${segun})`, ayuda, `En vigor el ${fechaCorta(c.fecha)}`);
  }
  if (!n.fecha_vigencia) return paso("sin-dato", "Entra en vigor", "sin dato", "La fecha de entrada en vigor no está en nuestros datos: consulta el texto oficial.", "En vigor: sin dato");
  const hoy = (estado.indice && estado.indice.generado || new Date().toISOString()).slice(0, 10);
  return n.fecha_vigencia <= hoy ? paso("hecho", "En vigor", `desde el ${fechaPaso(n.fecha_vigencia)}`)
    : paso("pendiente", "Entra en vigor", `el ${fechaPaso(n.fecha_vigencia)}`, "", `En vigor el ${fechaCorta(n.fecha_vigencia)}`);
}
const pasoBoe = (n) => paso("hecho", "Se publica en el BOE", fechaPaso(n.fecha), "", "BOE");

function pasosDecretoLey(n) {
  const c = n.congreso;
  let congreso;
  if (!c) congreso = paso("sin-dato", "El Congreso lo convalida o deroga", "sin dato", "", "Congreso: sin dato");
  else if (c.estado === "pendiente de votación") congreso = paso("pendiente", "El Congreso lo convalida o deroga", "pendiente: tiene 30 días hábiles", "", "Congreso: pendiente");
  else if (c.estado === "convalidado" || c.estado === "derogado") {
    const quien = c.organo === "Diputación Permanente" ? "la Diputación Permanente" : "el Congreso";
    const fecha = c.convalidacion && c.convalidacion.fecha;
    congreso = paso(c.estado === "convalidado" ? "hecho" : "no", c.estado === "convalidado" ? "Convalidado" : "Derogado",
      `por ${quien}${fecha ? `, ${fechaPaso(fecha)}` : ""}`);
  } else congreso = paso("sin-dato", "El Congreso lo convalida o deroga", "sin dato", "", "Congreso: sin dato");
  const pasos = [paso("hecho", "Lo aprueba el Gobierno", "por urgencia", "", "Gobierno"), pasoBoe(n), pasoVigor(n), congreso];
  const t = n.tramitacion;
  if (t) {
    const caducado = /caducad/i.test(t.resultado || "");
    pasos.push(caducado ? paso("neutro", "Se tramita también como ley", "caducó; el decreto-ley sigue valiendo", "La tramitación como ley caducó; el decreto-ley ya convalidado sigue valiendo.", "Como ley: caducó")
      : paso("pendiente", "Se tramita también como ley", t.resultado || "en tramitación", "", "Como ley: en curso"));
  }
  return pasos;
}

function pasosLey(n) {
  const s = n.senado, vl = n.votacion_ley || {};
  const pasos = [];
  if (vl.final) pasos.push(paso("hecho", "Aprobada en el Congreso", `${fechaPaso(vl.final.fecha)}: ${vl.final.totales.afavor} sí, ${vl.final.totales.enContra} no`));
  else if (/competencia legislativa plena/i.test(vl.tramitacion || "")) pasos.push(paso("hecho", "Aprobada en el Congreso", "en comisión, sin votación final en el Pleno"));
  else pasos.push(paso("hecho", "Aprobada en el Congreso", (vl.congreso || s) ? "votación no disponible" : ""));
  if (s) {
    const senado = {
      sin_cambios: paso("hecho", "Senado", "no la cambió"),
      con_enmiendas: paso("hecho", "Senado", "la cambió con enmiendas"),
      veto: paso("no", "Senado", "la vetó"),
      veto_por_rechazo: paso("no", "Senado", "rechazó el texto"),
    }[s.resultado] || paso("sin-dato", "Senado", "sin dato");
    pasos.push(senado);
    const ultima = s.resultado === "con_enmiendas"
      ? { todas: "aceptó todas las enmiendas", en_parte: "aceptó una parte de las enmiendas", ninguna: "rechazó las enmiendas" }[s.congreso]
      : s.congreso === "veto_levantado" ? "levantó el veto" : null;
    const fechaUltima = vl.tras_senado && vl.tras_senado.fecha;
    if (ultima) pasos.push(paso("hecho", "El Congreso, última palabra", fechaUltima ? `${ultima}, ${fechaPaso(fechaUltima)}` : ultima));
  } else pasos.push(paso("sin-dato", "Senado", "sin dato"));
  pasos.push(pasoBoe(n), pasoVigor(n));
  return pasos;
}

// «Después»: lo que el BOE (versión consolidada) y el Constitucional registran sobre la norma, agrupado y
// contado, sin valorar. Es lo mismo que «¿Qué ha pasado después?», en una línea. Van primero dos cosas que dejan sin
// efecto la norma o parte: un «Se declara» sin sentencia del TC ya contada que empieza por la nulidad o la
// inconstitucionalidad (no la desestimación, la suspensión ni la pérdida de objeto) y la nota del BOE que dice que ya
// no rige (no las suspensiones ni las vigencias con fecha límite). La publicación de la convalidación (ya va en su
// paso) no se cuenta.
const DECLARA_DESPUES = /^(?:en (?:el|la) (?:recurso|cuestión)[^,]*,\s*)?(?:conforme al fj[^,]*,\s*)?(la nulidad|la inconstitucionalidad y nulidad|la inconstitucionalidad)\b/i;
const NOTAS_SIN_VIGENCIA = [
  { patron: /^Esta (norma|disposición) ha dejado de estar vigente/, texto: "el BOE indica que ha dejado de estar vigente", corto: "ya no vigente" },
  { patron: /^Esta (norma|disposición) se entiende implícitamente derogada/, texto: "el BOE la da por derogada implícitamente", corto: "derogación implícita" },
];
const esNotaSinVigencia = (t) => NOTAS_SIN_VIGENCIA.some((g) => g.patron.test(t));
// Las notas del BOE que dicen que la norma ya no rige, cada una con su frase.
const notasSinVigencia = (v) => NOTAS_SIN_VIGENCIA.flatMap((g) => {
  const nota = (v.notas || []).find((t) => g.patron.test(t));
  return nota ? [{ ...g, nota }] : [];
});
const GRUPOS_DESPUES = [
  { clave: "deroga", relaciones: ["Se deroga", "Se deja sin efecto", "Se deroga lo indicado", "Se deroga con la excepción indicada",
    "Se deroga en cuanto se oponga", "Se deroga en la forma indicada", "Se deroga parcialmente", "Se deroga de forma reiterada", "Se deroga tácitamente"],
    texto: () => "otra norma la deroga o deja sin efecto, en todo o en parte",
    corto: "derogación (total o parcial)" }, // los datos no permiten asegurar cuál de las dos
  { clave: "anula", relaciones: ["Se anula"], delante: true, // delante, como las nulidades
    texto: () => "el BOE anota que se anula, en todo o en parte", corto: "anulación (total o parcial)" },
  { clave: "suspende", relaciones: ["Se suspende"], texto: () => "el BOE anota su suspensión, en todo o en parte", corto: "suspensión" },
  { clave: "recurso", relaciones: ["Recurso", "Cuestión", "Conflicto"],
    texto: (k) => `${k === 1 ? "llevada al Constitucional" : `llevada ${k} veces al Constitucional`}, sin sentencia en nuestros datos`,
    corto: "ante el Constitucional" },
  { clave: "cambia", relaciones: ["Se modifica", "Se añade", "Se sustituye", "Se suprime", "Se amplía", "Se actualiza", "Se prorroga"],
    texto: (k) => k === 1 ? "la cambia otra norma" : `la cambian ${k} normas`, corto: "cambios" },
  { clave: "desarrolla", relaciones: ["Se dicta de conformidad", "Se dicta en relación", "Se desarrolla"], texto: (k) => k === 1 ? "otra norma la desarrolla o aplica" : `${k} normas la desarrollan o aplican`, corto: "desarrollo" },
  { clave: "corrige", relaciones: ["Corrección de errores", "Se corrigen errores", "Corrección de erratas", "Se corrigen erratas"], texto: () => "se corrigen errores", corto: "correcciones" },
];
const MAX_PARTES_DESPUES = 3;
// Con su regla («Se declara») o ya contada en su paso (la convalidación). Cualquier otra relación que no esté en un
// grupo (una rara o nueva del BOE) se anuncia como «otras novedades», para no decir «nada por ahora».
const RELACIONES_APARTE = ["Se declara", "Se publica acuerdo de convalidación"];
const sinTratar = (h) => !RELACIONES_APARTE.includes(h.relacion) && !GRUPOS_DESPUES.some((g) => g.relaciones.includes(h.relacion));

// Lo que un «Se declara» dice de la nulidad o la inconstitucionalidad, y las entradas que lo dicen; null si ninguna
// o si las sentencias del Constitucional ya contadas declararon la nulidad.
function declaracionTribunal(hechos, sentencias) {
  if (sentencias.some((x) => x.resultado === "nulidad")) return null;
  const casan = hechos.filter((h) => h.relacion === "Se declara" && DECLARA_DESPUES.test(h.texto || ""));
  if (!casan.length) return null;
  // «la inconstitucionalidad de…, y la inconstitucionalidad y nulidad de…» también anula.
  const nula = casan.some((h) => /inconstitucionalidad y nulidad/i.test(h.texto) || (h.texto.match(DECLARA_DESPUES)[1].toLowerCase() === "la nulidad"));
  return nula ? { casan, texto: "un tribunal declaró nula una parte o toda la norma, según el BOE", corto: "nulidad (total o parcial)" }
    : { casan, texto: "un tribunal declaró inconstitucional una parte o toda la norma, según el BOE", corto: "inconstitucionalidad" };
}

function pasoDespues(n) {
  const v = n.vida || {};
  const sentencias = n.sentencias_tc || [];
  const partes = [], cortos = [], anuladas = [];
  let notas = [];
  if (sentencias.length) {
    const nulas = sentencias.filter((x) => x.resultado === "nulidad").length;
    partes.push(nulas ? `el Constitucional declaró nula una parte o toda la norma${sentencias.length > 1 ? ` (en ${nulas} de sus ${sentencias.length} sentencias o autos)` : ""}`
      : `${sentencias.length > 1 ? `${sentencias.length} sentencias o autos del Constitucional` : "sentencia del Constitucional"}: ${NOMBRE_RESULTADO_TC_FICHA[sentencias[0].resultado] || "ver la ficha"}${sentencias.length > 1 ? " y otros" : ""}`);
    cortos.push("Constitucional");
  }
  const corregida = n.corregida_por || [];
  if (corregida.length) {
    const dias = diasEntre(n.fecha, corregida[0].fecha);
    partes.push(`${corregida.length === 1 ? "se corrigen errores" : `se corrigen errores ${corregida.length} veces`} (${corregida.length === 1 ? "" : "la primera, "}${dias === 0 ? "el mismo día" : `${plural(dias, "día", "días")} después`})`);
    cortos.push("corrección");
  }
  if (v.consolidada) {
    const conSentencia = new Set(sentencias.map((x) => x.id));
    const hechos = (v.despues || []).filter((h) => !conSentencia.has(h.id) && !esDerogacionDelCongreso(n, h));
    if ((v.despues || []).some((h) => esDerogacionDelCongreso(n, h))) { partes.push("el BOE publica su derogación por el Congreso"); cortos.push("derogación"); }
    for (const g of GRUPOS_DESPUES) {
      // Con sentencia del Constitucional ya contada, sus recursos no se repiten (no se pueden casar uno a uno).
      if (g.clave === "recurso" && sentencias.length) continue;
      if (g.clave === "corrige" && corregida.length) continue; // ya contadas con su fecha, desde el BOE del día
      const ids = new Set(hechos.filter((h) => g.relaciones.includes(h.relacion)).map((h) => h.id || h.texto));
      if (ids.size && g.delante) anuladas.push({ texto: g.texto(ids.size, n), corto: g.corto });
      else if (ids.size) { partes.push(g.texto(ids.size, n)); cortos.push(g.corto); }
    }
    if (hechos.some(sinTratar)) { partes.push("el BOE anota otras novedades; el detalle, en la ficha"); cortos.push("otras novedades"); }
    // Delante de lo demás: la tira y el detalle se recortan por detrás.
    const primero = [];
    const declarado = declaracionTribunal(hechos, sentencias);
    if (declarado) primero.push(declarado);
    primero.push(...anuladas);
    notas = notasSinVigencia(v);
    primero.push(...notas);
    partes.unshift(...primero.map((p) => p.texto));
    cortos.unshift(...primero.map((p) => p.corto));
  }
  const consulta = v.consultado ? `Según la versión consolidada del BOE, consultada el ${fechaMedia(v.consultado)}. El detalle, en «¿Qué ha pasado después?».` : "";
  const ayuda = [...notas.map((x) => `Nota del BOE: «${x.nota}»`), consulta].filter(Boolean).join(" ");
  if (partes.length && !v.consolidada && !sentencias.length) {
    // Solo sabemos de sus correcciones: sin versión consolidada no sabemos si otra norma la ha cambiado.
    return paso("novedad", "Después", `${partes.join("; ")}; de otros cambios, sin dato`, "Sin versión consolidada del BOE no sabemos si otra norma la ha cambiado.", `Después: ${cortos[0]}`);
  }
  if (partes.length) {
    const mas = partes.length > MAX_PARTES_DESPUES ? "; y más en la ficha" : "";
    return paso("novedad", "Después", partes.slice(0, MAX_PARTES_DESPUES).join("; ") + mas, ayuda, `Después: ${cortos.slice(0, 2).join(", ")}${cortos.length > 2 ? ", …" : ""}`);
  }
  if (v.consolidada) return paso("neutro", "Después", "nada por ahora, según el BOE", ayuda, "Después: nada aún");
  return paso("sin-dato", "Después", "sin dato: el BOE aún no tiene su versión consolidada", "Sin versión consolidada del BOE no sabemos si otra norma la ha cambiado.", "Después: sin dato");
}

// Una corrección de errores o erratas: la norma corregida (enlazada a su ficha si está en nuestros datos o al BOE)
// y cuándo se corrigió. El campo «corrige» sale del análisis del propio BOE.
const diasEntre = (a, b) => Math.round((aFecha(b) - aFecha(a)) / 86400000);
function pasosCorreccion(n) {
  const c = (n.corrige || [])[0];
  if (!c) return null;
  const dentro = Boolean(c.fecha);
  // El BOE la nombra «del Real Decreto 676/2023, de 18 de julio»: sin el «del» inicial.
  const nombreBoe = (c.texto || c.id).replace(/^(del|de la|de los|de las|de)\s+/i, "");
  const original = paso("hecho", "Norma corregida", dentro ? `${c.titular}, publicada el ${fechaPaso(c.fecha)}` : mayusculaInicial(nombreBoe), "", "Norma",
    dentro ? `#${c.id}` : `https://www.boe.es/buscar/doc.php?id=${c.id}`);
  const dias = dentro ? diasEntre(c.fecha, n.fecha) : null;
  const corregida = paso("hecho", c.relacion, `${fechaPaso(n.fecha)}${dias != null ? `, ${plural(dias, "día", "días")} después` : ""}`, "", "Corrección");
  return [original, corregida];
}

// Un acuerdo internacional: la firma (si el título dice «hecho en…»), la autorización de las Cortes y el
// instrumento de España solo si el texto oficial los menciona, la publicación y la entrada en vigor, en orden de
// fechas: muchos entran en vigor para España antes de publicarse en el BOE.
const AYUDA_CORTES_ACUERDO = "Algunos tratados necesitan la autorización previa de las Cortes (artículo 94.1 de la Constitución); de los demás se informa al Congreso y al Senado (artículo 94.2). El texto publicado de este no lo dice.";
const AYUDA_VIGOR_ACUERDO = "Un acuerdo puede obligar a España desde su entrada en vigor internacional; forma parte del derecho interno una vez publicado oficialmente en España (artículo 96.1 de la Constitución).";
const INSTRUMENTO_PASO = { ratificación: "España lo ratifica", adhesión: "España se adhiere", aceptación: "España lo acepta", aprobación: "España lo aprueba" };

function pasosAcuerdo(n) {
  const a = n.acuerdo || {};
  const pasos = [];
  // Dónde y cuándo se firmó, con las palabras del título («hecho en Madrid y París el 11, 13 y 16 de octubre de
  // 2023»). La fecha de la disposición no sirve: en un instrumento de ratificación es la del instrumento.
  const firma = (n.titulo || "").match(/\bhech[oa]s? (en .+?)\.?$/);
  if (firma) pasos.push(paso("hecho", "Se firma", firma[1], "", "Firma"));
  pasos.push(a.cortes_94_1 ? paso("hecho", "Lo autorizan las Cortes", "artículo 94.1 de la Constitución", "", "Cortes")
    : paso("sin-dato", "Cortes", "el texto publicado no dice si lo autorizaron", AYUDA_CORTES_ACUERDO, "Cortes: sin dato"));
  if (a.instrumento) pasos.push(paso("hecho", INSTRUMENTO_PASO[a.instrumento] || "Instrumento de España", `instrumento de ${a.instrumento}`, "", mayusculaInicial(a.instrumento)));
  const v = n.fecha_vigencia;
  if (v && v < n.fecha) {
    pasos.push(paso("hecho", "En vigor", `desde el ${fechaPaso(v)}, antes de publicarse en el BOE`, AYUDA_VIGOR_ACUERDO, "En vigor"), pasoBoe(n));
  } else {
    pasos.push(pasoBoe(n), pasoVigor(n));
  }
  return pasos;
}

// Quién aprueba una norma autonómica, según su rango. Un acuerdo solo es del parlamento si trata de su reglamento.
const AUTONOMICAS_DEL_PARLAMENTO = ["Ley", "Ley Foral", "Reglamento"];
const AUTONOMICAS_DECRETO_LEY = ["Decreto-ley", "Decreto-ley Foral"];
const AUTONOMICAS_DELEGADAS = ["Decreto Legislativo", "Decreto Foral Legislativo"];
const AUTONOMICAS_ADMINISTRATIVAS = ["Decreto", "Resolución", "Acuerdo"];
const REGLAMENTO_PARLAMENTARIO = /Reglamento (?:de|del) (?:(?:las|les|la) )?(?:Cortes|Corts|Asamblea|Parlamento)(?![a-záéíóú])/i;

function pasosAutonomicos(n) {
  const rango = n.rango || "";
  const delReglamento = rango === "Acuerdo" && REGLAMENTO_PARLAMENTARIO.test(n.titulo || "");
  if (AUTONOMICAS_DEL_PARLAMENTO.includes(rango) || delReglamento) {
    // Una ley autonómica publicada la aprobó su parlamento (lo que no recogemos es la votación).
    return [paso("hecho", `La aprueba el parlamento de ${n.ambito}`, "no recogemos sus votaciones", "", `Parlamento de ${n.ambito}`)];
  }
  if (AUTONOMICAS_DECRETO_LEY.includes(rango)) {
    // Lo aprueba su gobierno y lo convalida después el parlamento, que tampoco recogemos.
    return [paso("hecho", `Lo aprueba el gobierno de ${n.ambito}`, "", "", `Gobierno de ${n.ambito}`),
      paso("sin-dato", "El parlamento lo convalida o deroga", "no recogemos las votaciones autonómicas", "", "Convalidación: sin dato")];
  }
  if (AUTONOMICAS_DELEGADAS.includes(rango)) {
    return [paso("hecho", `Lo aprueba el gobierno de ${n.ambito}`, "por delegación de su parlamento", "", `Gobierno de ${n.ambito}`)];
  }
  if (AUTONOMICAS_ADMINISTRATIVAS.includes(rango)) {
    return [paso("hecho", `La aprueba el gobierno o la administración de ${n.ambito}`, "", "", `Administración de ${n.ambito}`)];
  }
  return null;
}

function pasosBase(n) {
  if ((n.rango || "").startsWith("Corrección")) return pasosCorreccion(n);
  if (n.rango === "Acuerdo Internacional") return pasosAcuerdo(n);
  if (n.rango === "Real Decreto-ley") return pasosDecretoLey(n);
  if (n.ambito === "Estatal" && (n.rango === "Ley" || n.rango === "Ley Orgánica")) return pasosLey(n);
  if (n.decision === "autonomica") {
    const pasos = pasosAutonomicos(n);
    return pasos && [...pasos, pasoBoe(n), pasoVigor(n)];
  }
  if (n.decision === "gobierno") {
    return [paso("hecho", "La aprueba", n.organo || "el Gobierno o la Administración", "", "Gobierno o Administración"),
      paso("neutro", "No pasa por las Cortes", "la ley no exige votarla", NOTA_SE_VOTO, "Sin votación"), pasoBoe(n), pasoVigor(n)];
  }
  return null; // tribunales, acuerdos internacionales, correcciones: la ficha lo explica con palabras
}

function pasosRecorrido(n) {
  const pasos = pasosBase(n);
  if (!pasos) return null;
  return (n.rango || "").startsWith("Corrección") ? pasos : [...pasos, pasoDespues(n)];
}

// La tira de las tarjetas: una línea de iconos y nombres cortos, con el estado para lectores de pantalla. Si no
// cabe, se cortan con «…» los pasos intermedios; se ven enteros el último y el del Congreso que deroga o tiene
// pendiente un decreto-ley (solo si ni esos caben, pasan a otra línea). El recorrido completo va en la ficha.
// Un «Después: nada aún» que sigue a la entrada en vigor no se pinta, y ella dice su fecha (con el año solo si no es
// el de publicación), solo si no hay nada más que contar: la fecha la da el BOE (no se ha calculado con la frase de
// la norma) y su versión consolidada no trae notas ni ninguna entrada posterior, tampoco las que «Después» no cuenta
// (un «Se declara» que desestima o suspende, por ejemplo). La ficha no cambia.
function tiraEnLinea(n) {
  const v = n.vida || {};
  const sinMas = Boolean(n.fecha_vigencia) && !v.entrada_en_vigor && !(v.notas || []).length && !(v.despues || []).length;
  const vigorConFecha = (p) => sinMas && Boolean(p) && ["En vigor", "Entra en vigor"].includes(p.nombre);
  const sobra = (p, i, todos) => p.nombre === "Después"
    && (p.estado === "sin-dato" || (p.estado === "neutro" && vigorConFecha(todos[i - 1])));
  const pasos = (pasosRecorrido(n) || []).flatMap((p, i, todos) => {
    if (sobra(p, i, todos)) return [];
    const siguiente = todos[i + 1];
    if (!siguiente || siguiente.estado !== "neutro" || !sobra(siguiente, i + 1, todos)) return [p];
    const anio = n.fecha_vigencia.slice(0, 4) === n.fecha.slice(0, 4) ? "" : ` ${n.fecha_vigencia.slice(0, 4)}`;
    return [{ ...p, corto: `En vigor ${p.estado === "hecho" ? "desde el" : "el"} ${fechaCorta(n.fecha_vigencia)}${anio}` }];
  });
  if (!pasos.length) return null;
  const sep = () => el("span", { clase: "tira-linea-sep", "aria-hidden": "true", texto: " › " });
  const protegido = (p, i) => i === pasos.length - 1 || p.nombre === "Derogado"
    || (p.nombre === "El Congreso lo convalida o deroga" && p.estado === "pendiente");
  const hijos = [];
  let corte = null; // tramo de pasos seguidos que se pueden recortar
  pasos.forEach((p, i) => {
    const nodo = el("span", { clase: `tira-linea-paso paso-${p.estado}` },
      el("span", { clase: "paso-icono", "aria-hidden": "true", texto: ICONO_PASO[p.estado] }), ` ${p.corto}`,
      el("span", { clase: "solo-lectores", texto: ` (${ESTADO_PASO[p.estado]})` }));
    if (protegido(p, i)) {
      if (i) hijos.push(sep());
      hijos.push(el("span", { clase: "tira-linea-fijo" }, nodo));
      corte = null;
    } else if (corte) {
      corte.append(sep(), nodo);
    } else {
      if (i) hijos.push(sep());
      corte = el("span", { clase: "tira-linea-corte" }, nodo);
      hijos.push(corte);
    }
  });
  return el("span", { clase: "tira-linea" }, ...hijos);
}

// Una norma del Gobierno sin nada fuera de lo normal (aprobada, sin votación, publicada y en vigor el mismo día, nada
// después): en las listas basta «Del Gobierno o la Administración, sin votación»; los cuatro pasos iguales en cada fila
// no informaban. Con una fecha de vigor distinta, algo pendiente o algo ocurrido después, la tira sigue. La ficha no cambia.
function esRutinaria(n) {
  if (n.decision !== "gobierno") return false;
  const pasos = pasosRecorrido(n);
  const v = n.vida || {};
  // Solo con la fecha de vigor dada por el BOE e igual a la de publicación, y sin notas, entradas en vigor
  // posteriores ni nada «después» (incluso lo que el paso «Después» no cuenta): como `sinMas` de `tiraEnLinea`.
  if (!pasos || n.fecha_vigencia !== n.fecha || v.entrada_en_vigor || (v.notas || []).length || (v.despues || []).length) return false;
  return pasos.every((p) => p.nombre === "Después" ? ["sin-dato", "neutro"].includes(p.estado) : ["hecho", "neutro"].includes(p.estado));
}

function recorrido(n, { compacto = false, destacado = false } = {}) {
  let pasos = pasosRecorrido(n);
  if (!pasos) return null;
  // En la tira compacta, un «Después» sin dato ocuparía sitio sin decir nada: se deja para la ficha.
  if (compacto) pasos = pasos.filter((p) => !(p.nombre === "Después" && p.estado === "sin-dato"));
  const lista = el("ol", { clase: `tira${compacto ? " tira-compacta" : ""}`, "aria-label": `Recorrido: ${n.rango || "norma"}` },
    ...pasos.map((p) => el("li", p.ayuda ? { clase: `paso paso-${p.estado}`, title: p.ayuda } : { clase: `paso paso-${p.estado}` },
      el("span", { clase: "paso-icono", "aria-hidden": "true", texto: ICONO_PASO[p.estado] }),
      el("span", { clase: "paso-texto" },
        el("span", { clase: "paso-nombre", texto: compacto ? p.corto : p.nombre }),
        p.detalle && !compacto ? el("span", { clase: "paso-detalle" }, p.enlace ? el("a", { href: p.enlace, texto: p.detalle }) : p.detalle) : null,
        el("span", { clase: "solo-lectores", texto: ` (${ESTADO_PASO[p.estado]})` })))));
  const rotulo = destacado ? `En resumen: el recorrido${n.rango ? ` (${n.rango.toLowerCase()})` : ""}` : n.rango ? `${n.rango}: el recorrido` : "El recorrido";
  return el("div", { clase: `tira-caja${destacado ? " tira-destacada" : ""}` }, el("p", { clase: "tira-rango", texto: rotulo }), lista);
}

// ---------- Lectura por capas: «Lo esencial» (capa 1) ----------
// Citas literales del texto oficial sacadas por reglas (boe.capa1; datos/normas/<id>.json → «capa1»), nunca texto
// generado. El bloque solo existe con dos filas con cita si una es «Qué», o con tres si no; el resto de normas no lo lleva.
const FILAS_CAPA1 = [["que", "Qué"], ["a_quien", "A quién"], ["cuando", "Cuándo"], ["cuanto", "Cuánto"], ["plazo", "Plazo"]];
const MIN_FILAS_CAPA1 = 3;
const MIN_FILAS_CAPA1_CON_QUE = 2;
const ETIQUETA_IMPORTE = { maximo: "Máximo:", total: "Total:" }; // «tipo_importe» de Cuánto (boe.capa1.tipo_importe)

// Filas con cita que enseña el bloque, o null si la norma no lo lleva.
function filasCapa1(n) {
  const c = n.capa1;
  if (!c) return null;
  const filas = FILAS_CAPA1.filter(([clave]) => c[clave] && c[clave].cita);
  const minimo = filas.some(([clave]) => clave === "que") ? MIN_FILAS_CAPA1_CON_QUE : MIN_FILAS_CAPA1;
  return filas.length < minimo ? null : filas;
}

// Para comparar dos citas: sin numeración inicial, sin «…», punto o dos puntos finales y sin distinguir mayúsculas.
const normalizarCita = (t) => sinNumeracion((t || "").replace(/\s+/g, " ").trim()).replace(/[\s….:]+$/, "").toLowerCase();

function bloqueLecturaPorCapas(n) {
  const c = n.capa1;
  const filas = filasCapa1(n);
  if (!filas) return null;
  return el("section", { clase: "capa1", "aria-labelledby": "capa1-titulo" },
    el("h3", { id: "capa1-titulo", texto: "Lo esencial del texto oficial" }),
    el("p", { clase: "nota", texto: "Extraído del texto por reglas, no por IA: son citas literales del BOE." }),
    el("dl", { clase: "capa1-filas" }, ...filas.map(([clave, etiqueta]) => {
      const f = c[clave];
      // Cuánto enseña solo el importe (trozo literal de la cita), como en la maqueta; las demás filas, la frase.
      const literal = clave === "cuanto" && f.importe ? f.importe : `${/^\p{Ll}/u.test(f.cita) ? "[…] " : ""}${f.cita}${f.truncada ? " […]" : ""}`;
      const tipo = clave === "cuanto" && f.importe ? ETIQUETA_IMPORTE[f.tipo_importe] : null;
      return el("div", { clase: "capa1-fila" },
        el("dt", { texto: etiqueta }),
        el("dd", {}, tipo ? el("strong", { clase: "capa1-tipo", texto: tipo }) : "", tipo ? " " : "", `«${literal}»`, " ", el("span", { clase: "capa1-parrafo", texto: `párrafo ${f.parrafo}` })));
    })));
}

function pintarFicha(n) {
  const ficha = n.ficha || {};
  $("ficha").replaceChildren(
    etiquetas(n),
    el("h2", { id: "ficha-titulo", clase: "articulo-titular", texto: titularLargo(n) }),
    bloqueUnVistazo(n) || "",
    recorrido(n, { destacado: true }) || "", // replaceChildren escribiría «null» si no hay recorrido
    bloqueLecturaPorCapas(n) || "",
    botonCompartir(n),
    listaPreguntas(preguntaQueEs(n), preguntaPorQue(n), preguntaCompetencia(n), preguntaQuienAplica(n), preguntaQuienApoyo(n), preguntaDespues(n), preguntaEncargos(n)),
    el("a", { clase: "enlace", href: ficha.enlace || n.url_html, target: "_blank", rel: "noopener", texto: "Leer el texto oficial en boe.es →" }),
    identificadorBoe(n, ficha.enlace || n.url_html),
    el("p", { clase: "aviso", texto: ficha.aviso || "Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial." }),
  );
}

const TITULO_BASE = document.title;
let aperturaEnCurso = 0;
// true si la ficha abierta añadió su propia entrada al historial (#BOE-…):
// al cerrarla se vuelve atrás en lugar de añadir otra, para que «Atrás» no la reabra.
let fichaEmpujada = false;

async function abrirArticulo(id, actualizarUrl = true) {
  const turno = ++aperturaEnCurso;
  const semana = await semanaDeNorma(id);
  if (!semana || turno !== aperturaEnCurso) return;
  const dialogo = $("articulo");
  try {
    if (semana !== estado.edicion) await cambiarEdicion(semana);
  } catch (error) {
    console.warn(error);
    return;
  }
  const n = estado.normas.find((x) => x.id === id);
  if (!n || turno !== aperturaEnCurso) return;
  $("ficha").replaceChildren(etiquetas(n), el("h2", { id: "ficha-titulo", clase: "articulo-titular", texto: titularLargo(n) }),
    el("p", { clase: "nota", texto: "Cargando la ficha…" }));
  document.title = `${titular(n)} · El BOE en llano`;
  const yaAbierta = dialogo.open;
  if (!yaAbierta) dialogo.showModal();
  dialogo.scrollTop = 0;
  if (!actualizarUrl) {
    fichaEmpujada = false;
  } else if (location.hash !== `#${id}`) {
    const url = `${location.pathname}${location.search}#${id}`;
    // Pasar de una ficha a otra sin cerrar reutiliza la entrada ya añadida.
    if (yaAbierta && fichaEmpujada) history.replaceState(null, "", url);
    else { history.pushState(null, "", url); fichaEmpujada = true; }
  }
  let detalle;
  try {
    detalle = await cargarDetalle(id);
  } catch (error) {
    console.warn(error);
    detalle = { detalle_error: true };
  }
  if (turno !== aperturaEnCurso || !dialogo.open) return;
  pintarFicha({ ...n, ...detalle });
  dialogo.scrollTop = 0;
}

function prepararArticulo() {
  const dialogo = $("articulo");
  dialogo.addEventListener("close", () => {
    document.title = TITULO_BASE;
    const empujada = fichaEmpujada;
    fichaEmpujada = false;
    if (!location.hash.startsWith("#BOE-")) return; // ya se cerró con «Atrás»
    if (empujada) history.back();
    else history.replaceState(null, "", location.pathname + location.search);
  });
  // Cerrar al pulsar fuera del artículo.
  dialogo.addEventListener("click", (e) => { if (e.target === dialogo) dialogo.close(); });
  const desdeUrl = () => {
    const id = location.hash.slice(1);
    if (id.startsWith("BOE-")) abrirArticulo(id, false);
    else if (dialogo.open) dialogo.close();
  };
  window.addEventListener("hashchange", desdeUrl);
  window.addEventListener("popstate", desdeUrl);
  desdeUrl();
}

// ---------- Arranque ----------

// En portada y «Explorar» la etiqueta de la semana está dentro de la pastilla plegada: se abre para que se lea.
function avisarError(texto) {
  const nodo = $("edicion-etiqueta") || $("legislatura-etiqueta");
  if (!nodo) return;
  nodo.textContent = texto;
  nodo.hidden = false;
  const plegado = nodo.closest("details");
  if (plegado) plegado.open = true;
}

async function iniciar() {
  try {
    estado.indice = await cargarJson("indice.json");
  } catch (error) {
    avisarError("No se han podido cargar los datos. Genera web/datos/ con «python -m boe.exportar» y abre la página con un servidor local.");
    return;
  }
  // Páginas que no dependen de la edición semanal (p. ej. la legislatura).
  if (window.PAGINA.sinEdicion) {
    if (window.PAGINA.preparar) window.PAGINA.preparar();
    pintarActualizado();
    window.PAGINA.pintar();
    return;
  }
  if (!estado.indice.ediciones || !estado.indice.ediciones.length) {
    avisarError("Todavía no hay ninguna edición.");
    return;
  }
  // Edición: la de ?e=, la de la norma enlazada (#BOE-…) o la más reciente.
  const hash = location.hash.slice(1);
  const pedida = new URLSearchParams(location.search).get("e") || (hash ? await semanaDeNorma(hash) : null);
  if (window.PAGINA.preparar) window.PAGINA.preparar();
  const irA = async (id) => {
    try {
      await cambiarEdicion(id);
    } catch (error) {
      // Si la semana no se carga, el selector vuelve a la edición que se está viendo.
      console.warn(error);
      $("f-edicion").value = estado.edicion;
      $("edicion-estado").hidden = false;
      $("edicion-estado").textContent = "No se ha podido cargar esa edición.";
    }
  };
  const vecina = (paso) => {
    const lista = estado.indice.ediciones;
    const k = lista.findIndex((x) => x.id === estado.edicion) + paso;
    if (k >= 0 && k < lista.length) irA(lista[k].id);
  };
  $("f-edicion").addEventListener("change", (e) => irA(e.target.value));
  $("semana-anterior").addEventListener("click", () => vecina(1)); // más antigua
  $("semana-siguiente").addEventListener("click", () => vecina(-1)); // más reciente
  try {
    await cambiarEdicion(pedida || edicionPorDefecto().id);
  } catch (error) {
    console.warn(error);
    avisarError("No se ha podido cargar esta edición.");
    return;
  }
  prepararArticulo();
}

function activarTerminos(raiz = document) {
  // En el HTML, <span data-termino="clave">texto</span> se convierte en el texto con su ⓘ del glosario.
  for (const n of raiz.querySelectorAll("[data-termino]")) {
    const t = termino("", n.dataset.termino);
    n.removeAttribute("data-termino");
    n.append(" ", ...t.childNodes);
  }
}

document.addEventListener("DOMContentLoaded", () => { activarTerminos(); iniciar(); });
