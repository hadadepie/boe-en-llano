/* El BOE en llano — la legislatura (legislatura.html): lo que pasó en toda la
   legislatura, no en una semana. Primero el informe «Quién decidió» (datos/informe.json):
   quién aprobó las normas, mes a mes, por tema y su entrada en vigor; después, los
   reales decretos-ley, las leyes con su votación y el Senado, qué pasó después con las normas
   (cambios y derogaciones) y las correcciones.
   El dinero público (dinero.js) y los tribunales (tribunales.js) tienen página propia desde el
   25/11/2026. Usa lo común de app.js e informe.js; no depende de la edición semanal. */

"use strict";

// Bloques que pasaron a otra página (25/11/2026): los enlaces antiguos con su ancla siguen llevando a ellos.
{
  const MOVIDOS = { "sin-presupuestos": "dinero.html", presupuestos: "dinero.html",
    tribunales: "tribunales.html", "sentencias-tc": "tribunales.html" };
  const irSiSeMovio = () => {
    const ancla = location.hash.slice(1);
    if (MOVIDOS[ancla]) location.replace(`${MOVIDOS[ancla]}#${ancla}`);
  };
  irSiSeMovio();
  window.addEventListener("hashchange", irSiSeMovio);
}

const graficosLegislatura = { temas: null, tamano: null };

function pintarLegislatura() {
  const L = estado.indice.legislatura;
  $("legislatura").hidden = !L;
  if (!L) return;
  const r = L.resumen;
  const sinVotacion = decretosSinVotacion(estado.indice);
  $("esencial-legislatura").textContent =
    `El Congreso convalidó ${plural(r.convalidado, "decreto-ley", "decretos-ley")} y derogó ${miles(r.derogado)}.` +
    (sinVotacion > 0 ? ` De ${sinVotacion === 1 ? "otro" : `otros ${miles(sinVotacion)}`} no hay votación publicada todavía.` : "");
  $("legislatura-resumen").textContent =
    `En la ${L.legislatura} legislatura se han convalidado ${r.convalidado} reales decretos-ley y derogado ${r.derogado}` +
    (r.empates ? ` (${r.empates === 1 ? "uno de ellos" : `${r.empates} de ellos`} por empate)` : "") + `. ` +
    `El Pleno votó ${r.pleno}; la Diputación Permanente, ${r.diputacion_permanente} que constan en el BOE. ` +
    `De otros ${sinVotacion} no hay votación publicada todavía (pendientes, votados por la Diputación Permanente sin resolución en nuestros datos o publicados después de la última consulta al Congreso).`;
  const filas = L.decretos_ley.map((x) => el("tr", { clase: x.resultado === "derogado" ? "fila-derogado" : "" },
    el("td", { texto: x.rdl }),
    el("td", { clase: "celda-titular" }, x.titular ? enlaceBoe(x.id_boe, x.titular) : "—"),
    el("td", { texto: x.tema || "—" }),
    el("td", { texto: x.normas_modificadas != null ? String(x.normas_modificadas) : "—" }),
    el("td", { texto: x.fecha ? `${fechaCorta(x.fecha)} ${x.fecha.slice(0, 4)}` : x.organo === "Diputación Permanente" ? "Dip. Permanente" : "—" }),
    el("td", { texto: x.discrepancia ? `${x.resultado} (según el BOE)` : x.empate ? "derogado (empate)" : x.resultado,
      title: x.discrepancia || "" }),
    el("td", { texto: x.afavor != null ? `${x.afavor} / ${x.enContra} / ${x.abstenciones}` : "—" }),
    el("td", { texto: x.margen != null ? (x.margen > 0 ? `+${x.margen}` : String(x.margen)) : "—" })));
  $("tabla-legislatura").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Real decreto-ley", "De qué trata", "Tema", "Normas que modifica", "Votación", "Resultado", "Sí / No / Abst.", "Margen"]
      .map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...filas));
  const discrepancias = L.decretos_ley.filter((x) => x.discrepancia).map((x) => `Real Decreto-ley ${x.rdl}: ${x.discrepancia}`);
  $("legislatura-nota").textContent = `${L.nota} Consultado el ${fechaMedia(L.consultado)} (${L.dias_consultados} días laborables revisados). ` +
    "Tema, título y normas que modifica: documento oficial de cada real decreto-ley en el BOE." +
    (discrepancias.length ? ` ${discrepancias.join(" ")}` : "");
  pintarTemasRdl(L);
  pintarTamanoRdl(L);
}

// Colores por resultado (los de sí y no de las votaciones; nunca colores de partido).
const COLORES_RESULTADO = { convalidado: "--voto-si", derogado: "--voto-no", "sin votación publicada": "--voto-abst" };
const NOMBRE_RESULTADO = { convalidado: "Convalidados", derogado: "Derogados", "sin votación publicada": "Sin votación publicada" };

function pintarTemasRdl(L) {
  const decretos = L.decretos_ley.filter((x) => x.tema);
  const caja = $("grafico-temas-rdl").closest(".grafico");
  // Nota si el gráfico no los cuenta todos. La lista del Congreso numera sin huecos: los que faltan en ella son los últimos.
  // Si alguno de la lista no tiene tema, la causa sería otra y no se dice nada.
  const total = (estado.indice.cifras_legislatura || {}).rdl || 0;
  const faltan = total - decretos.length;
  $("nota-temas-rdl").hidden = !(decretos.length && decretos.length === L.decretos_ley.length && faltan > 0);
  $("nota-temas-rdl").textContent = `El gráfico cuenta ${miles(decretos.length)} de los ${miles(total)} decretos-ley: ` +
    `${faltan === 1 ? "del más reciente" : `de los ${miles(faltan)} más recientes`} aún no tenemos los datos del Congreso.`;
  if (!decretos.length) { caja.hidden = true; return; }
  const porTema = {};
  for (const x of decretos) {
    porTema[x.tema] = porTema[x.tema] || { total: 0, convalidado: 0, derogado: 0, "sin votación publicada": 0 };
    porTema[x.tema].total += 1;
    porTema[x.tema][x.resultado] += 1;
  }
  const temas = Object.keys(porTema).sort((a, b) => porTema[b].total - porTema[a].total);
  // Lectura: el tema con más decretos-ley y dónde más se derogaron (sobre los votados, con al menos 3).
  const votados = (t) => porTema[t].convalidado + porTema[t].derogado;
  const masDerogados = temas.filter((t) => votados(t) >= 3)
    .sort((a, b) => porTema[b].derogado / votados(b) - porTema[a].derogado / votados(a))[0];
  $("lectura-temas-rdl").textContent = `El tema con más reales decretos-ley es «${temas[0]}» (${porTema[temas[0]].total}).` +
    (masDerogados && porTema[masDerogados].derogado
      ? ` Donde más se derogaron, en proporción a los votados, es «${masDerogados}»: ${porTema[masDerogados].derogado} de ${votados(masDerogados)}.` : "");
  if (!window.Chart) return;
  if (graficosLegislatura.temas) graficosLegislatura.temas.destroy();
  // En pantallas estrechas, los nombres de tema largos se parten en líneas para que no se corten.
  const estrecho = window.matchMedia("(max-width: 560px)").matches; // el mismo corte que estilos.css
  const enLineas = (texto) => texto.split(" ").reduce((lineas, palabra) => {
    const ultima = lineas[lineas.length - 1];
    if (ultima && (ultima + " " + palabra).length <= 18) lineas[lineas.length - 1] = `${ultima} ${palabra}`;
    else lineas.push(palabra);
    return lineas;
  }, []);
  graficosLegislatura.temas = new Chart($("grafico-temas-rdl"), {
    type: "bar",
    data: {
      labels: temas.map((t) => (estrecho ? enLineas(t) : t)),
      datasets: Object.keys(COLORES_RESULTADO).map((r) => ({
        label: NOMBRE_RESULTADO[r], data: temas.map((t) => porTema[t][r]),
        backgroundColor: variable(COLORES_RESULTADO[r]), maxBarThickness: 22,
      })),
    },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: {
        x: { stacked: true, beginAtZero: true, ticks: { precision: 0, color: variable("--tinta-2") }, grid: { color: variable("--linea") } },
        y: { stacked: true, ticks: { color: variable("--tinta"), autoSkip: false }, grid: { display: false } },
      },
      plugins: {
        legend: { position: "top", align: "start", labels: { color: variable("--tinta"), boxWidth: 12, boxHeight: 12 } },
        tooltip: { callbacks: { title: (items) => temas[items[0].dataIndex], footer: (items) => `Total: ${porTema[temas[items[0].dataIndex]].total}` } },
      },
    },
  });
}

const CORTE_TAMANO = 10; // solo para la frase de lectura; el gráfico muestra todos los tamaños

function pintarTamanoRdl(L) {
  const votados = L.decretos_ley.filter((x) => x.margen != null && x.normas_modificadas != null);
  const caja = $("grafico-tamano-rdl").closest(".grafico");
  if (!votados.length) { caja.hidden = true; return; }
  const grandes = votados.filter((x) => x.normas_modificadas >= CORTE_TAMANO);
  const resto = votados.filter((x) => x.normas_modificadas < CORTE_TAMANO);
  const derogados = (lista) => lista.filter((x) => x.resultado === "derogado").length;
  $("lectura-tamano-rdl").textContent =
    `De los ${grandes.length} reales decretos-ley votados en el Pleno que modifican ${CORTE_TAMANO} normas o más, ` +
    `se derogaron ${derogados(grandes)}; de los ${resto.length} que modifican menos, ${derogados(resto)}. ` +
    "Son pocos casos y el gráfico no explica por qué: solo muestra cómo se votaron.";
  if (!window.Chart) return;
  if (graficosLegislatura.tamano) graficosLegislatura.tamano.destroy();
  const puntos = (resultado) => votados.filter((x) => x.resultado === resultado)
    .map((x) => ({ x: x.normas_modificadas, y: x.margen, decreto: x }));
  graficosLegislatura.tamano = new Chart($("grafico-tamano-rdl"), {
    type: "scatter",
    data: {
      datasets: ["convalidado", "derogado"].map((r) => ({
        label: NOMBRE_RESULTADO[r], data: puntos(r),
        backgroundColor: variable(COLORES_RESULTADO[r]), pointRadius: 5, pointHoverRadius: 7,
      })),
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      scales: {
        x: { beginAtZero: true, title: { display: true, text: "Normas que modifica", color: variable("--tinta-2") },
          ticks: { precision: 0, color: variable("--tinta-2") }, grid: { color: variable("--linea") } },
        y: { title: { display: true, text: "Margen (sí − no)", color: variable("--tinta-2") },
          ticks: { color: variable("--tinta-2") },
          grid: { color: (c) => (c.tick && c.tick.value === 0 ? variable("--tinta-2") : variable("--linea")) } },
      },
      plugins: {
        legend: { position: "top", align: "start", labels: { color: variable("--tinta"), boxWidth: 12, boxHeight: 12 } },
        tooltip: {
          callbacks: {
            title: (items) => `Real Decreto-ley ${items[0].raw.decreto.rdl}`,
            label: (item) => {
              const d = item.raw.decreto;
              return [d.titular || "", `Modifica ${plural(d.normas_modificadas, "norma", "normas")} · ${d.afavor} sí, ${d.enContra} no (margen ${d.margen > 0 ? "+" : ""}${d.margen})`];
            },
          },
        },
      },
    },
  });
}

// ---------- Lo que las normas encargan (indice.encargos, boe.exportar) ----------
// El recuento de las frases que ya enseñan las fichas: sin decir si los encargos se han cumplido.
function pintarEncargos() {
  const E = estado.indice.encargos;
  $("encargos").hidden = !E;
  if (!E) return;
  const uno = (k, singular, varios) => (k === 1 ? singular : varios);
  $("esencial-encargos").textContent =
    `De las ${miles(E.analizadas)} leyes y reales decretos-ley del Estado de la legislatura publicados hasta el ${fechaMedia(E.hasta)}, ` +
    `y sin contar los decretos-ley que el Congreso derogó, ${miles(E.normas_con_plazo)} ${uno(E.normas_con_plazo, "encarga", "encargan")} algo con plazo: ` +
    `${plural(E.plazos, "encargo", "encargos")}. En ${miles(E.maximos)} el plazo es un máximo; en ${miles(E.con_fecha)} de ellos se puede calcular ` +
    `una fecha aproximada y, a ${fechaMedia(E.corte)}, ${miles(E.pasadas)} de esas fechas ya ${uno(E.pasadas, "ha pasado", "han pasado")} ` +
    `(en ${plural(E.normas_pasadas, "norma", "normas")}).`;
  $("lectura-encargos-habilitaciones").hidden = !E.habilitaciones;
  $("lectura-encargos-habilitaciones").textContent =
    `Además hay ${plural(E.habilitaciones, "habilitación", "habilitaciones")} sin plazo` +
    (E.habilitaciones_sin_revisar ? `, que no se ${uno(E.habilitaciones, "ha revisado", "han revisado una a una")}.` : ".");
  const n = E.normas_con_desarrollos;
  const posterior = (cual, dice) => `${cual} norma posterior, publicada hasta el ${fechaMedia(E.corte)}, que ${dice} en su título desarrollarla`;
  $("lectura-encargos-desarrollos").textContent =
    `De las ${miles(E.normas_con_encargos)} normas con encargos o habilitaciones, en ` +
    (n ? `${miles(n)} hay ${posterior(uno(n, "una", "alguna"), "dice")}` : `ninguna hay ${posterior("una", "diga")}`) +
    ". Solo se mira el título.";
  $("tabla-encargos").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Norma", "Publicada", "Encargos con plazo", "Con fecha calculada", "Fecha ya pasada"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...E.filas.map((x) => el("tr", {},
      el("td", {}, el("a", { href: `index.html#${x.id}`, texto: x.nombre })),
      el("td", { texto: fechaMedia(x.fecha) }),
      el("td", { texto: miles(x.plazos) }),
      el("td", { texto: miles(x.con_fecha) }),
      el("td", { texto: miles(x.pasadas) })))));
}

// ---------- Informe: quién decidió (datos/informe.json, boe.informe) ----------

const VIAS = [
  { clave: "cortes", nombre: "Leyes de las Cortes", color: "--s1" },
  { clave: "rdl", nombre: "Reales decretos-ley", color: "--s2" },
  { clave: "rd", nombre: "Reales decretos", color: "--s3" },
];
const TIPOS_VIGOR = [
  { clave: "mismo_dia", nombre: "El mismo día", color: "--s1" },
  { clave: "dia_siguiente", nombre: "Al día siguiente", color: "--s3" },
  { clave: "plazo", nombre: "Tras un plazo (días o meses)", color: "--s4" },
  { clave: "fecha", nombre: "En una fecha concreta", color: "--s7" },
  { clave: "otro", nombre: "Otro (mes siguiente, depende de otro hecho, sin clasificar)", color: "--voto-abst" },
];

function pintarInforme(I) {
  $("informe").hidden = !I;
  $("vigencia").hidden = !I;
  if (!I) return;
  const cat = Object.fromEntries(I.categorias.map((c) => [c.clave, c]));
  const leyes = cat.cortes.n;
  const sd = I.subvenciones_directas;
  $("esencial-informe").textContent =
    `Entre el ${fechaMedia(I.desde)} y el ${fechaMedia(I.hasta)}, la sección I del BOE publicó ${miles(I.estatales)} normas y decisiones del Estado.`;
  $("informe-resumen").textContent =
    `Entre el ${fechaMedia(I.desde)} y el ${fechaMedia(I.hasta)}, la sección I del BOE («Disposiciones generales») publicó ${miles(I.total)} textos. ` +
    `Quitadas ${miles(I.correcciones)} correcciones de errores y ${miles(I.convalidaciones_publicadas)} publicaciones de convalidaciones de decretos-ley, ` +
    `${miles(I.estatales)} son normas y decisiones del Estado y ${miles(I.autonomicas)}, normas autonómicas que también se publican en el BOE. ` +
    (leyes ? `Por cada ley de las Cortes (${miles(leyes)} en total), el Gobierno aprobó ${unos(cat.rdl.n / leyes)} reales decretos-ley y ${unos(cat.rd.n / leyes)} reales decretos. ` : "") +
    (sd.de ? `De los ${miles(sd.de)} reales decretos, ${miles(sd.n)} (${pct(sd.n, sd.de)} %) regulan la concesión directa de una subvención.` : "");
  $("informe-categorias").replaceChildren(...I.categorias.flatMap((c) => [
    el("dt", { texto: `${c.etiqueta}: ${miles(c.n)}` }), el("dd", { texto: c.explicacion })]));
  pintarPocasFrases(I);
  pintarLeyes(I);
  pintarLecturas(I);
  pintarTramitados(I);
  pintarSenado(I);
  pintarGrupos(I);  // después de pintarSenado: el de las leyes va en su sección y Chart.js no dibuja en una oculta
  pintarDespues(I);
  pintarCorrecciones(I);
  $("informe-nota").textContent =
    `Qué pasó después con estas normas (cambios y derogaciones) está más abajo, en «Qué pasó después». Datos: sumarios y textos oficiales del BOE del ${fechaMedia(I.desde)} al ${fechaMedia(I.hasta)}. ` +
    "Quién aprueba cada norma se deduce de su rango y su departamento en el BOE.";
  if (!window.Chart) return;
  pintarQuien(I);
  pintarMeses(I);
  pintarTemasVia(I);
  pintarVigencia(I);
  pintarVigenciaMinisterios(I);
  pintarGraficoSenado(I);
  pintarGraficoDespues(I);
  pintarGraficoCorrecciones(I);
}

// «La legislatura en pocas frases»: una frase por apartado, con sus cifras y un enlace a él. Sin IA ni valoraciones:
// cada frase sale solo si tiene sus datos.
function frasesLegislatura(I, resumenDecretos) {
  const cat = Object.fromEntries(I.categorias.map((c) => [c.clave, c]));
  const frases = [];
  const di = (texto, href) => frases.push({ texto, href });

  if (cat.cortes.n)
    di(`Las Cortes aprobaron ${plural(cat.cortes.n, "ley", "leyes")}; el Gobierno, ${plural(cat.rdl.n, "real decreto-ley", "reales decretos-ley")} ` +
      `y ${plural(cat.rd.n, "real decreto", "reales decretos")}: ${unos(cat.rdl.n / cat.cortes.n)} decretos-ley por cada ley.`, "#informe");

  const porAnio = {};
  I.por_mes.meses.forEach((m, i) => { porAnio[m.slice(0, 4)] = (porAnio[m.slice(0, 4)] || 0) + I.por_mes.rdl[i]; });
  const anios = Object.keys(porAnio);
  if (anios.length > 1)
    di(`Decretos-ley publicados cada año: ${lista(anios.map((a) => `${miles(porAnio[a])} en ${a}`))} ` +
      `(contados desde el ${fechaMedia(I.desde)} hasta el ${fechaMedia(I.hasta)}).`, "#informe-meses");

  const t = I.ritmo && I.ritmo.tras_disolucion, g = I.ritmo && I.ritmo.con_gobierno;
  if (t && t.dias)
    di(`Desde la disolución de las Cortes, el ${fechaMedia(t.desde)}, se publicaron ${plural(t.rdl, "decreto-ley", "decretos-ley")} ` +
      `y ${plural(t.rd, "real decreto", "reales decretos")} en ${miles(t.dias)} días: ${unos(t.rdl_cada_30_dias)} decretos-ley cada 30 días, ` +
      `frente a ${unos(g.rdl_cada_30_dias)} antes, con el Gobierno ya formado. Con las Cortes disueltas, los convalida o deroga la Diputación Permanente del Congreso.`,
    "#informe-meses");

  const S = I.sin_presupuestos;
  if (S && !S.leyes.length)
    di(`No se publicó ninguna ley de Presupuestos Generales del Estado; ${miles(S.rdl_con_creditos)} de los ${miles(S.rdl)} decretos-ley conceden créditos extraordinarios o suplementos de crédito.`,
      "dinero.html#sin-presupuestos");

  const T = I.tramitados_como_ley, R = resumenDecretos;
  const sinVotacion = R ? decretosSinVotacion(estado.indice) : 0;
  const derogados = R && R.derogado ? `El Congreso derogó ${plural(R.derogado, "decreto-ley", "decretos-ley")} al no convalidarlo${R.derogado === 1 ? "" : "s"}` +
    (sinVotacion ? ` (de ${plural(sinVotacion, "decreto-ley", "decretos-ley")} no hay votación publicada todavía)` : "") : "";
  const caducados = T && T.n && (T.resultados.Caducado || 0) === T.n
    ? `de los ${miles(T.n)} que se tramitaron además como proyecto de ley, ninguno terminó: caducaron todos` : "";
  if (derogados || caducados)
    di(`${mayuscula([derogados, caducados].filter(Boolean).join("; "))}.`, "#legislatura");

  const L = I.senado_leyes, C = I.senado;
  if (L) {
    const r = L.resultados;
    const delSenado = C ? C.por_quien["el Senado"] || 0 : 0;
    di(`El Senado enmendó ${miles(r.con_enmiendas)} de las ${miles(L.n)} leyes que le llegaron y vetó o rechazó ${miles(r.veto + r.veto_por_rechazo)}` +
      (delSenado ? `; planteó ${miles(delSenado)} de los ${miles(C.n)} conflictos entre órganos constitucionales que admitió el Constitucional.` : ".") +
      (r.veto + r.veto_por_rechazo ? " Ningún veto impidió que la ley se publicara." : ""), "#senado");
  }

  const v = I.vigencia.find((x) => x.grupo === "Reales decretos-ley");
  if (v && v.total - v.sin_parrafo)
    di(`${mayuscula(miles(v.tipos.mismo_dia + v.tipos.dia_siguiente))} de los ${miles(v.total - v.sin_parrafo)} decretos-ley entraron en vigor el mismo día de publicarse o al siguiente.`,
      "#vigencia");

  const D = I.cambios_despues;
  if (D && D.consolidadas)
    di(`De las ${miles(D.consolidadas)} normas de la legislatura que el BOE consolida, ${miles(D.cambiadas)} ya se han cambiado o derogado ` +
      `(de las otras ${miles(D.no_consolidadas)} no se sabe)` +
      (D.anteriores ? `; y la legislatura cambió ${miles(D.anteriores.normas)} normas anteriores.` : "."), "#despues");
  return frases;
}

function pintarPocasFrases(I) {
  const frases = frasesLegislatura(I, (estado.indice.legislatura || {}).resumen);
  $("pocas-frases").hidden = !frases.length;
  $("lista-pocas-frases").replaceChildren(...frases.map((f) =>
    el("li", {}, el("span", { texto: `${f.texto} ` }), el("a", { href: f.href, texto: "Ver" }))));
}

function pintarLecturas(I) {
  const r = I.ritmo;
  const m = I.por_mes;
  const maxRd = m.rd.indexOf(Math.max(...m.rd));
  $("lectura-meses").textContent = (r
    ? `Con el Gobierno en funciones, hasta que el nuevo reorganizó los ministerios el ${fechaMedia(I.nuevo_gobierno.fecha)} ` +
      `(${I.nuevo_gobierno.titulo.split(",")[0]}), se publicaron ${plural(r.en_funciones.rd, "real decreto", "reales decretos")} en ${miles(r.en_funciones.dias)} días ` +
      `(${unos(r.en_funciones.rd_cada_30_dias)} cada 30 días), ${r.en_funciones.rdl ? plural(r.en_funciones.rdl, "real decreto-ley", "reales decretos-ley") : "ningún real decreto-ley"} ` +
      `y ${r.en_funciones.cortes ? plural(r.en_funciones.cortes, "ley", "leyes") : "ninguna ley"}. ` +
      `Desde entonces y hasta ${I.disolucion ? `la disolución de las Cortes, el ${fechaMedia(I.disolucion)}` : "hoy"}: ${unos(r.con_gobierno.rd_cada_30_dias)} reales decretos cada 30 días. `
    : "") + `El mes con más reales decretos fue ${nombreMes(m.meses[maxRd])} (${miles(m.rd[maxRd])}).`;
  // (29/11/2026) Se quita «, con las Cortes ya disueltas»: junto a «el mes con más», se leía como una causa que los datos no dicen.

  const conVia = I.por_tema.filter((t) => t.cortes + t.rdl + t.rd >= 10)
    .map((t) => ({ ...t, total: t.cortes + t.rdl + t.rd, conLey: t.cortes + t.rdl }))
    .sort((a, b) => b.conLey / b.total - a.conLey / a.total);
  if (conVia.length >= 2) {
    const mas = conVia[0], menos = conVia[conVia.length - 1];
    $("lectura-temas-via").textContent =
      `En «${mas.tema}», el ${pct(mas.conLey, mas.total)} % de las normas fueron leyes o decretos-ley (${miles(mas.conLey)} de ${miles(mas.total)}). ` +
      `En «${menos.tema}», el ${pct(menos.conLey, menos.total)} %: casi todo se decidió por real decreto (${miles(menos.rd)}).`;
  }

  const g = Object.fromEntries(I.vigencia.map((x) => [x.grupo, x]));
  const conParrafo = (x) => x.total - x.sin_parrafo;
  const total = I.vigencia.reduce((s, x) => s + conParrafo(x), 0);
  const enseguida = I.vigencia.reduce((s, x) => s + x.tipos.mismo_dia + x.tipos.dia_siguiente, 0);
  const rdl = g["Reales decretos-ley"];
  const masPlazo = I.vigencia.filter((x) => conParrafo(x) >= 10)
    .sort((a, b) => b.tipos.plazo / conParrafo(b) - a.tipos.plazo / conParrafo(a))[0];
  const sinParrafo = I.vigencia.reduce((s, x) => s + x.sin_parrafo, 0);
  // En las leyes se dice qué se cuenta: las reformas de la Constitución (en I.leyes) no entran en el grupo.
  const sonLeyes = masPlazo && masPlazo.grupo === "Leyes";
  const reformas = sonLeyes ? I.leyes.filter((x) => x.rango === "Reforma").length : 0;
  const sinReformas = !reformas ? "" : reformas === 1 ? "aquí no se cuenta la reforma de la Constitución"
    : `aquí no se cuentan las ${miles(reformas)} reformas de la Constitución`;
  const dePlazo = sonLeyes ? `${miles(masPlazo.tipos.plazo)} de las ${miles(conParrafo(masPlazo))} en las que se ha encontrado ese párrafo` : "";
  $("esencial-vigencia").textContent =
    `De las ${miles(total)} normas que dicen cuándo entran en vigor, el ${pct(enseguida, total)} % lo hace el mismo día de publicarse o al siguiente. ` +
    (masPlazo && masPlazo.tipos.plazo ? `Las que más a menudo dejan un plazo antes de entrar en vigor son las ${masPlazo.grupo.toLowerCase()}: ` +
      (sonLeyes ? `${dePlazo}${sinReformas ? ` (${sinReformas})` : ""}. ` : `${miles(masPlazo.tipos.plazo)} de ${miles(conParrafo(masPlazo))}. `) : "") +
    (sinParrafo ? `De otras ${miles(sinParrafo)} no se ha encontrado ese párrafo (sin dato).` : "");
  $("lectura-vigencia").textContent =
    `El ${pct(enseguida, total)} % de las normas que dicen cuándo entran en vigor lo hacen el mismo día de publicarse o al siguiente. ` +
    (rdl ? `Reales decretos-ley: ${miles(rdl.tipos.mismo_dia + rdl.tipos.dia_siguiente)} de ${miles(conParrafo(rdl))}, ${rdl.tipos.plazo ? `y ${miles(rdl.tipos.plazo)} con plazo de espera` : "y ninguno con plazo de espera"}. ` : "") +
    (masPlazo && masPlazo.tipos.plazo ? `Donde más se da un plazo de espera es en las ${masPlazo.grupo.toLowerCase()}: ` +
      (sonLeyes ? `${dePlazo} (${pct(masPlazo.tipos.plazo, conParrafo(masPlazo))} %${sinReformas ? `; ${sinReformas}` : ""}).`
        : `${miles(masPlazo.tipos.plazo)} de ${miles(conParrafo(masPlazo))} (${pct(masPlazo.tipos.plazo, conParrafo(masPlazo))} %).`) : "");
}

function pintarQuien(I) {
  const datos = [...I.categorias].sort((a, b) => b.n - a.n);
  nuevoGrafico("quien", $("grafico-quien"), {
    type: "bar",
    data: { labels: datos.map((c) => (estrecho() ? enLineas(c.etiqueta, 16) : c.etiqueta)),
      datasets: [{ label: "Normas", data: datos.map((c) => c.n), backgroundColor: variable("--s1"), borderRadius: 4, maxBarThickness: 22 }] },
    // Cifra al final de cada barra: las pequeñas (36 leyes frente a miles de reales decretos) apenas se ven.
    plugins: [{ id: "cifraFinal", afterDatasetsDraw(chart) {
      const { ctx } = chart;
      ctx.save();
      ctx.fillStyle = variable("--tinta");
      ctx.font = `600 12px ${Chart.defaults.font.family}`;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      chart.getDatasetMeta(0).data.forEach((barra, i) => ctx.fillText(miles(datos[i].n), barra.x + 6, barra.y));
      ctx.restore();
    } }],
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      layout: { padding: { right: 44 } },
      scales: { x: ejeValores(), y: ejeNombres() },
      plugins: { legend: { display: false },
        tooltip: { callbacks: { title: (items) => datos[items[0].dataIndex].etiqueta,
          label: (item) => `${miles(item.raw)} (${pct(item.raw, I.estatales)} % de las normas del Estado)`,
          afterLabel: (item) => enLineas(datos[item.dataIndex].explicacion, 50) } } },
    },
  });
}

function pintarMeses(I) {
  const m = I.por_mes;
  const etiquetas = marcarIncompleto($("grafico-meses"), m.meses.map((x) => aFecha(`${x}-01`).toLocaleDateString("es-ES", { month: "short", year: "2-digit" })),
    m.meses[m.meses.length - 1], I.hasta);
  nuevoGrafico("meses", $("grafico-meses"), {
    type: "bar",
    data: { labels: etiquetas,
      datasets: VIAS.map((v) => ({ label: v.nombre, data: m[v.clave], backgroundColor: variable(v.color),
        borderColor: variable("--fondo"), borderWidth: { top: 1 } })) },
    options: {
      responsive: true, maintainAspectRatio: false,
      scales: { x: { stacked: true, ticks: { color: variable("--tinta-2"), maxRotation: 0, autoSkipPadding: 8, ...ticksConUltima(etiquetas) }, grid: { display: false } },
        y: { stacked: true, ...ejeValores() } },
      plugins: { legend: leyendaArriba(),
        tooltip: { mode: "index", callbacks: { title: (items) => nombreMes(m.meses[items[0].dataIndex]) } } },
    },
  });
}

// Barras al 100 %: cada tramo guarda también su cuenta para el tooltip.
function graficoPorcentajes(clave, lienzo, filas, nombreFila, series, totalDe, pie) {
  nuevoGrafico(clave, lienzo, {
    type: "bar",
    data: { labels: filas.map((f) => (estrecho() ? enLineas(nombreFila(f), 16) : nombreFila(f))),
      datasets: series.map((s) => ({ label: s.nombre, data: filas.map((f) => (100 * f.cuentas[s.clave]) / totalDe(f)),
        cuentas: filas.map((f) => f.cuentas[s.clave]),
        backgroundColor: variable(s.color), borderColor: variable("--fondo"), borderWidth: { right: 2 }, maxBarThickness: 22 })) },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: { x: { stacked: true, max: 100, ...ejeValores({ callback: (v) => `${v} %` }) }, y: { stacked: true, ...ejeNombres() } },
      plugins: { legend: leyendaArriba(),
        tooltip: { callbacks: { title: (items) => nombreFila(filas[items[0].dataIndex]),
          label: (item) => `${item.dataset.label}: ${miles(item.dataset.cuentas[item.dataIndex])} (${Math.round(item.raw)} %)`,
          footer: (items) => pie(filas[items[0].dataIndex]) } } },
    },
  });
}

function pintarTemasVia(I) {
  const temas = I.por_tema.map((t) => ({ tema: t.tema, cuentas: t, total: t.cortes + t.rdl + t.rd })).filter((t) => t.total);
  graficoPorcentajes("temasVia", $("grafico-temas-via"), temas, (t) => t.tema, VIAS, (t) => t.total,
    (t) => `Total: ${miles(t.total)}`);
}

function pintarVigencia(I) {
  const grupos = I.vigencia.map((g) => ({ ...g, cuentas: g.tipos, con: g.total - g.sin_parrafo })).filter((g) => g.con);
  graficoPorcentajes("vigencia", $("grafico-vigencia"), grupos, (g) => g.grupo, TIPOS_VIGOR, (g) => g.con,
    (g) => `Con párrafo de entrada en vigor: ${miles(g.con)} de ${miles(g.total)}`);
}

// Por ministerio (informe.vigencia_ministerios): reales decretos y órdenes, ordenados por cuántos publica.
function pintarVigenciaMinisterios(I) {
  const V = I.vigencia_ministerios;
  if (!V || !V.ministerios.length) return;
  const filas = V.ministerios.map((m) => ({ ...m, cuentas: m.tipos }));
  graficoPorcentajes("vigenciaMinisterios", $("grafico-vigencia-ministerios"), filas, (m) => organoCorto(m.ministerio), TIPOS_VIGOR,
    (m) => m.con_parrafo, (m) => `${m.ministerio}
Con párrafo de entrada en vigor: ${miles(m.con_parrafo)} de ${plural(m.total, "norma", "normas")}`);
  const enseguida = V.ministerios.reduce((s, m) => s + m.tipos.mismo_dia + m.tipos.dia_siguiente, 0);
  const con = V.ministerios.reduce((s, m) => s + m.con_parrafo, 0);
  const masPlazo = [...V.ministerios].sort((a, b) => b.tipos.plazo / b.con_parrafo - a.tipos.plazo / a.con_parrafo)[0];
  const sinPlazo = V.ministerios.filter((m) => !m.tipos.plazo).map((m) => organoCorto(m.ministerio));
  $("lectura-vigencia-ministerios").textContent =
    `En los ${V.ministerios.length} ministerios con más normas, el ${pct(enseguida, con)} % de sus reales decretos y órdenes entran en vigor el mismo día de publicarse o al siguiente. ` +
    (masPlazo.tipos.plazo ? `Donde más se deja un plazo de espera es en ${organoCorto(masPlazo.ministerio)}: ${miles(masPlazo.tipos.plazo)} de ${miles(masPlazo.con_parrafo)} (${pct(masPlazo.tipos.plazo, masPlazo.con_parrafo)} %). ` : "") +
    (sinPlazo.length ? `Sin ninguno con plazo de espera: ${sinPlazo.join("; ")}.` : ""); // «;»: hay nombres con comas
  $("nota-vigencia-ministerios").textContent =
    `Solo reales decretos y órdenes, que se pueden comparar entre sí: las resoluciones entran en vigor casi siempre el mismo día. ` +
    `El ministerio es el que propone la norma, con el nombre que le da el BOE (no se juntan los de antes y después de noviembre de 2023). ` +
    `Ministerios con al menos ${V.minimo} normas con párrafo de entrada en vigor, ordenados por cuántas publican, no por el resultado` +
    (V.fuera.ministerios ? `; quedan fuera ${V.fuera.ministerios} con menos (${plural(V.fuera.normas, "norma", "normas")}).` : ".") +
    ` Cuenta la regla general de cada norma, no sus excepciones.`;
}

// ---------- Cómo votó cada grupo (informe.votos_grupos) ----------
// Colores de sí, no y abstención de las votaciones (nunca colores de partido).
const POSICIONES_GRUPO = [
  { clave: "Sí", nombre: "Sí", color: "--voto-si" },
  { clave: "No", nombre: "No", color: "--voto-no" },
  { clave: "Abstención", nombre: "Abstención", color: "--voto-abst" },
  { clave: "No vota", nombre: "No vota (todo el grupo)", color: "--voto-nv" },
  { clave: "Dividido", nombre: "Dividido", color: "--s7" },
];

// Cuántas veces votó cada grupo cada opción: en las convalidaciones (I.votos_grupos) o en la votación
// final de las leyes (I.votos_grupos_leyes). `ids` es el sufijo de los elementos de la página.
function pintarGrupos(I) {
  pintarGruposDe(I.votos_grupos, "", "convalidación", "decretos-ley");
  pintarGruposDe(I.votos_grupos_leyes, "-leyes", "ley", "leyes");
}

function pintarGruposDe(G, ids, cosa, cosas) {
  $(`bloque-grupos${ids}`).hidden = !G;
  if (!G) return;
  const describir = (g) => POSICIONES_GRUPO.filter((p) => g.posiciones[p.clave])
    .map((p) => `${miles(g.posiciones[p.clave])} ${{ "Sí": "sí", "No": "no", "Abstención": g.posiciones[p.clave] === 1 ? "abstención" : "abstenciones",
      "No vota": "sin votar", "Dividido": g.posiciones[p.clave] === 1 ? "dividido" : "divididos" }[p.clave]}`).join(", ");
  const siempre = G.grupos.filter((g) => g.posiciones["Sí"] === g.votaciones).map((g) => g.nombre);
  const reparto = (g) => 1 - Math.max(...Object.values(g.posiciones)) / g.votaciones;
  const repartidos = G.grupos.filter((g) => reparto(g) > 0.25).sort((a, b) => reparto(b) - reparto(a)).slice(0, 2);
  const divididos = G.grupos.filter((g) => g.posiciones.Dividido);
  $(`lectura-grupos${ids}`).textContent =
    `En las ${miles(G.votaciones)} votaciones del Pleno con voto por grupos${ids ? " (votación final de cada ley)" : ""}, ` +
    (siempre.length ? `${siempre.join(" y ")} ${siempre.length === 1 ? "votó" : "votaron"} sí en todas. ` : "ningún grupo votó sí en todas. ") +
    (repartidos.length ? `Los grupos con el voto más repartido: ${repartidos.map((g) => `${g.nombre} (${describir(g)})`).join("; ")}. ` : "") +
    divididos.map((g) => `El ${g.nombre} se dividió en ${plural(g.posiciones.Dividido, "votación", "votaciones")}: sus diputados votaron distinto a partes iguales.`).join(" ");
  $(`nota-grupos${ids}`).textContent =
    `La posición de un grupo es lo que votó la mayoría de sus diputados en cada ${cosa}; los grupos van por número de diputados. ` +
    (ids ? `Cuenta la votación final de cada ley en el Pleno: la de conjunto en las leyes orgánicas y la del texto final (dictamen) en las demás. ` +
      `No incluye ${plural(G.solo_totales, "votación", "votaciones")} por llamamiento (el Congreso solo publica los totales)` +
      (G.sin_votacion_final ? ` ni ${plural(G.sin_votacion_final, "ley aprobada", "leyes aprobadas")} por una comisión con competencia legislativa plena, sin votación final en el Pleno` : "") + ". "
      : `No incluye ${plural(G.solo_totales, "votación", "votaciones")} por llamamiento (el Congreso solo publica los totales) ni lo que acordó la Diputación Permanente, que no publica sus votaciones. `) +
    `Las listas del Grupo Mixto votan a menudo distinto: su desglose está en la ficha de cada ${cosa === "ley" ? "ley" : "decreto-ley"}. La composición de los grupos cambió durante la legislatura; cada votación usa la de su día.`;
  $(`tabla-grupos${ids}`).replaceChildren(
    el("thead", {}, el("tr", {}, el("th", { texto: "Grupo" }), ...POSICIONES_GRUPO.map((p) => el("th", { texto: p.nombre })))),
    el("tbody", {}, ...G.grupos.map((g) => el("tr", {},
      el("td", { texto: g.nombre_completo }), ...POSICIONES_GRUPO.map((p) => el("td", { texto: miles(g.posiciones[p.clave]) }))))));
  if (!window.Chart) return;
  const grupos = G.grupos.map((g) => ({ ...g, cuentas: g.posiciones }));
  graficoPorcentajes(`grupos${ids}`, $(`grafico-grupos${ids}`), grupos, (g) => g.nombre, POSICIONES_GRUPO.filter((p) => grupos.some((g) => g.posiciones[p.clave])),
    (g) => g.votaciones, (g) => `${g.nombre_completo} · ${miles(g.votaciones)} votaciones`);
}

function pintarTramitados(I) {
  const T = I.tramitados_como_ley;
  $("bloque-tramitados").hidden = !T;
  if (!T) return;
  const caducados = T.resultados.Caducado || 0;
  const fechas = [...new Set(T.lista.filter((x) => x.resultado?.startsWith("Caducado")).map((x) => x.fecha_resultado))];
  const [faseMas, nFase] = Object.entries(T.fases)[0];
  $("lectura-tramitados").textContent =
    (T.convalidados ? `De los ${miles(T.convalidados)} decretos-ley convalidados, ${miles(T.n)} se tramitaron además como proyecto de ley. `
      : `${miles(T.n)} decretos-ley se tramitaron además como proyecto de ley. `) +
    (caducados === T.n ? `Ninguno terminó: ${T.n === 1 ? "caducó" : `caducaron los ${miles(T.n)}`}` : `${miles(caducados)} caducaron`) +
    (fechas.length === 1 ? `, con fecha ${fechaMedia(fechas[0])}. ` : ". ") +
    `${miles(nFase)} no pasaron de la fase «${faseMas.toLowerCase()}». ` +
    (T.dias ? `Estuvieron en trámite una mediana de ${miles(T.dias.mediana)} días (de ${miles(T.dias.min)} a ${miles(T.dias.max)}).` : "");
  $("resumen-tramitados").textContent = `Ver los ${miles(T.n)} decretos-ley tramitados como ley`;
  $("tabla-tramitados").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Decreto-ley", "Tema", "Presentado", "Se quedó en", "Días", "Comisión"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...T.lista.map((x) => el("tr", {},
      el("td", {}, el("a", { href: `index.html#${x.id}`, texto: x.nombre })),
      el("td", { texto: x.tema || "—" }),
      el("td", { texto: x.presentado ? `${fechaCorta(x.presentado)} ${x.presentado.slice(0, 4)}` : "—" }),
      el("td", { texto: x.fase || "—" }),
      el("td", { texto: x.dias == null ? "—" : miles(x.dias) }),
      el("td", { texto: (x.comision || "—").replace(/^Comisión de /, "") })))));
}

// ---------- Qué hizo el Senado con las leyes (informe.senado_leyes) ----------
// Cada fila: lo que hizo el Senado y, si la enmendó o vetó, lo que hizo después el Congreso.
const FILAS_SENADO = [
  { nombre: "Sin cambios", es: (x) => x.resultado === "sin_cambios", color: "--s3" },
  { nombre: "Con enmiendas: el Congreso aceptó todas", es: (x) => x.resultado === "con_enmiendas" && x.congreso === "todas", color: "--s1" },
  { nombre: "Con enmiendas: el Congreso aceptó una parte", es: (x) => x.resultado === "con_enmiendas" && x.congreso === "en_parte", color: "--s1" },
  { nombre: "Con enmiendas: el Congreso no aceptó ninguna", es: (x) => x.resultado === "con_enmiendas" && x.congreso === "ninguna", color: "--s1" },
  { nombre: "Vetada: el Congreso levantó el veto", es: (x) => x.resultado === "veto", color: "--s4" },
  { nombre: "Rechazada: el Senado lo registra como veto", es: (x) => x.resultado === "veto_por_rechazo", color: "--s4" },
  { nombre: "Caducada al disolverse las Cortes", es: (x) => x.resultado === "caducada", color: "--voto-abst" },
];
const filaSenado = (x) => (FILAS_SENADO.find((f) => f.es(x)) || { nombre: "Otro" }).nombre;

function pintarSenadoLeyes(I) {
  const L = I.senado_leyes;
  if (!L) return;
  const r = L.resultados, c = L.congreso;
  const enmendadas = r.con_enmiendas;
  const vetos = r.veto + r.veto_por_rechazo;
  $("lectura-senado-leyes").textContent =
    `Llegaron al Senado ${plural(L.n, "texto aprobado", "textos aprobados")} por el Congreso en la legislatura (proyectos y proposiciones de ley y reformas de la Constitución); ${miles(L.publicadas)} se publicaron en el BOE. ` +
    `El Senado no cambió ${miles(r.sin_cambios)}, enmendó ${miles(enmendadas)} y vetó o rechazó ${miles(vetos)}` +
    (r.caducada ? `; ${miles(r.caducada)} caducaron al disolverse las Cortes. ` : ". ") +
    (enmendadas ? `De las ${miles(enmendadas)} enmendadas, el Congreso aceptó todas las enmiendas en ${miles(c.todas)}, una parte en ${miles(c.en_parte)} y ninguna en ${miles(c.ninguna)}. ` : "") +
    (vetos ? `Ningún veto impidió que la ley se publicara.` : "");
  const filas = FILAS_SENADO.map((f) => ({ ...f, n: L.lista.filter(f.es).length })).filter((f) => f.n);
  nuevoGrafico("senadoLeyes", $("grafico-senado-leyes"), {
    type: "bar",
    data: { labels: filas.map((f) => enLineas(f.nombre, estrecho() ? 22 : 46)),
      datasets: [{ label: "Leyes", data: filas.map((f) => f.n), backgroundColor: filas.map((f) => variable(f.color)), borderRadius: 4, maxBarThickness: 24 }] },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: { x: ejeValores(), y: ejeNombres() },
      plugins: { legend: { display: false }, tooltip: { callbacks: { title: (items) => filas[items[0].dataIndex].nombre,
        label: (item) => plural(item.raw, "ley", "leyes") } } },
    },
  });
  $("resumen-senado-leyes").textContent = `Ver los ${miles(L.n)} textos`;
  $("tabla-senado-leyes").replaceChildren(
    el("thead", {}, el("tr", {}, ...["En el BOE", "Texto", "Qué hizo el Senado", "Enmiendas presentadas"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...L.lista.map((x) => el("tr", {},
      el("td", { texto: x.fecha ? `${fechaCorta(x.fecha)} ${x.fecha.slice(0, 4)}` : "—" }),
      el("td", { clase: "celda-titular" }, x.id ? el("a", { href: `index.html#${x.id}`, texto: recortar(x.titulo, 160) }) : el("span", { texto: recortar(x.titulo, 160) })),
      el("td", { texto: filaSenado(x) }),
      el("td", { texto: x.enmiendas_presentadas != null ? miles(x.enmiendas_presentadas) : "—" })))));
  $("senado-leyes-nota").textContent =
    `Datos abiertos del Senado: la situación de cada iniciativa en el Senado y lo que hizo después el Congreso, que el Senado anota en texto y aquí se lee con reglas, por ley y no por enmienda. ` +
    `Incluye los proyectos de ley del Gobierno, las proposiciones de ley del Congreso, las reformas de la Constitución y las proposiciones de las comunidades autónomas; no las que nacen en el propio Senado. ` +
    `«Enmiendas presentadas» cuenta las que propusieron los grupos del Senado (en total, ${miles(L.enmiendas_presentadas)}), no las aprobadas. ` +
    (I.senado_leyes.resultados.veto_por_rechazo ? `En octubre de 2024 el Senado rechazó por mayoría absoluta una ley orgánica y lo registra como veto; en la tramitación que publica el Congreso no consta una votación para levantarlo y la ley se publicó en el BOE. ` : "") +
    `Las votaciones de cada ley todavía no se recogen.`;
}

function pintarSenado(I) {
  const S = I.senado;
  $("senado").hidden = !S && !I.senado_leyes;
  pintarSenadoLeyes(I);
  if (!S) return;
  const p = S.parejas;
  const delSenado = S.por_quien["el Senado"] || 0;
  const [motivo, nMotivo] = Object.entries(S.motivos)[0];
  $("lectura-senado").textContent =
    `El BOE publicó ${plural(S.n, "conflicto", "conflictos")} entre órganos constitucionales que el Tribunal Constitucional admitió a trámite en la legislatura. ` +
    (delSenado ? `${miles(delSenado)} los planteó el Senado (${miles(p["el Senado frente a el Gobierno"] || 0)} frente al Gobierno y ${miles(p["el Senado frente a el Congreso"] || 0)} frente al Congreso)` : "") +
    (p["el Gobierno frente a el Senado"] ? ` y ${miles(p["el Gobierno frente a el Senado"])} el Gobierno frente al Senado. ` : ". ") +
    (motivo.startsWith("Enmiendas con gasto")
      ? `En ${miles(nMotivo)} de los ${miles(S.n)}, la discusión es sobre enmiendas o proposiciones que aumentan el gasto o reducen los ingresos, a las que el Gobierno puede oponerse (artículo 134.6 de la Constitución).`
      : `El motivo más repetido (${miles(nMotivo)} de ${miles(S.n)}): «${motivo}».`);
  $("resumen-senado").textContent = `Ver los ${miles(S.n)} conflictos`;
  $("tabla-senado").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Publicado", "Lo plantea", "Frente a", "Motivo", "Sobre"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...S.lista.map((x) => el("tr", {},
      el("td", { texto: `${fechaCorta(x.fecha)} ${x.fecha.slice(0, 4)}` }),
      el("td", { texto: x.quien ? mayuscula(x.quien) : "—" }),
      el("td", { texto: x.frente_a ? mayuscula(x.frente_a) : "—" }),
      el("td", { texto: x.motivo }),
      el("td", { clase: "celda-titular" }, el("a", { href: `index.html#${x.id}`, texto: mayuscula(recortar(x.sobre, 160)) }))))));
  $("senado-nota").textContent =
    "Son las admisiones a trámite que publica la sección I del BOE: dicen quién plantea el conflicto, frente a quién y sobre qué, no quién tiene razón. " +
    "Las sentencias del Tribunal Constitucional están en la página «Los tribunales». " +
    "El motivo se asigna con reglas sobre el título oficial; quién lo plantea y frente a quién, del propio texto.";
}

function pintarGraficoSenado(I) {
  const S = I.senado;
  if (!S) return;
  const motivos = Object.keys(S.motivos);
  const parejas = [
    { clave: "el Senado frente a el Gobierno", nombre: "El Senado frente al Gobierno", color: "--s1" },
    { clave: "el Senado frente a el Congreso", nombre: "El Senado frente al Congreso", color: "--s2" },
    { clave: "el Gobierno frente a el Senado", nombre: "El Gobierno frente al Senado", color: "--s3" },
  ].filter((x) => S.parejas[x.clave]);
  const pareja = (x) => (x.frente_a ? `${x.quien} frente a ${x.frente_a}` : x.quien);
  nuevoGrafico("senado", $("grafico-senado"), {
    type: "bar",
    data: { labels: motivos.map((m) => (estrecho() ? enLineas(m, 18) : enLineas(m, 40))),
      datasets: parejas.map((pp) => ({ label: pp.nombre, backgroundColor: variable(pp.color), borderColor: variable("--superficie"), borderWidth: 1, borderRadius: 4, maxBarThickness: 26,
        data: motivos.map((m) => S.lista.filter((x) => x.motivo === m && pareja(x) === pp.clave).length) })) },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: { x: { ...ejeValores(), stacked: true }, y: { ...ejeNombres(), stacked: true } },
      plugins: { legend: leyendaArriba(), tooltip: { callbacks: { title: (items) => motivos[items[0].dataIndex] } } },
    },
  });
}

// Qué pasó después (informe.cambios_despues): normas del Estado consolidadas cambiadas o derogadas.
const ESTADOS_DESPUES = [
  { clave: "sin_cambios", nombre: "Sin cambios", color: "--voto-abst" },
  { clave: "cambiada", nombre: "Cambiada (sigue en vigor)", color: "--s1" },
  { clave: "derogada", nombre: "Derogada entera por otra norma", color: "--s4" },
  { clave: "derogada_congreso", nombre: "Derogada por el Congreso (decreto-ley no convalidado)", color: "--s7" },
];
const QUIEN_CAMBIA = { rd: "un real decreto", rdl: "un real decreto-ley", ministerios: "una orden o resolución de un ministerio",
  cortes: "una ley", otros_organos: "otro órgano del Estado", fuera: "una norma de otra sección del BOE o de un diario autonómico" };
const ESTADO_DESPUES = { cambiada: "Sigue en vigor", derogada: "Derogada entera", derogada_congreso: "Derogada por el Congreso" };
const fechaConAño = (f) => `${fechaCorta(f)} ${f.slice(0, 4)}`;

function pintarDespues(I) {
  const D = I.cambios_despues;
  $("despues").hidden = !D;
  if (!D) return;
  const todas = D.consolidadas + D.no_consolidadas;
  $("esencial-despues").textContent =
    `De ${todas === 1 ? "la única norma" : `las ${miles(todas)} normas`} del Estado de la legislatura (sin acuerdos internacionales ni decisiones de tribunales), el BOE consolida ${miles(D.consolidadas)}` +
    (D.consolidadas ? `; de ${D.consolidadas === 1 ? "ella" : "ellas"}, ${plural(D.cambiadas, "se cambió o se derogó", "se cambiaron o se derogaron")} ` +
      `después por otra norma (${pct(D.cambiadas, D.consolidadas)} %).` : ".");
  const P = D.primer_cambio;
  const rdl = D.por_categoria.find((c) => c.clave === "rdl");
  const quien = D.quien_cambia[0];
  const totalQuien = D.quien_cambia.reduce((s, q) => s + q.n, 0);
  const totalDerogados = ((estado.indice.legislatura || {}).resumen || {}).derogado || 0;
  $("lectura-despues").textContent =
    `De las ${miles(D.consolidadas + D.no_consolidadas)} normas del Estado de la legislatura (leyes, decretos-ley, reales decretos, órdenes y resoluciones, y otros órganos; ` +
    `sin acuerdos internacionales ni decisiones de tribunales, por eso son menos que las ${miles(I.estatales)} de arriba), ` +
    `el BOE consolida ${miles(D.consolidadas)}: solo de ellas se sabe qué pasó después. ` +
    `${mayuscula(plural(D.cambiadas, "se cambió o se derogó", "se cambiaron o se derogaron"))} después por otra norma (${pct(D.cambiadas, D.consolidadas)} %). ` +
    `${D.derogada ? `De ellas, ${plural(D.derogada, "se derogó entera", "se derogaron enteras")}` : "Ninguna se derogó entera"}. ` +
    (rdl && rdl.cuentas.derogada_congreso ? `Entre las consolidadas hay además ${plural(rdl.cuentas.derogada_congreso, "decreto-ley que el Congreso derogó", "decretos-ley que el Congreso derogó")} al no convalidarlos` +
      (totalDerogados > rdl.cuentas.derogada_congreso ? ` (de los ${miles(totalDerogados)} que derogó en toda la legislatura: ver «Qué pasó con los decretos-ley»)` : "") + ". " : "") +
    (P ? `De las que se cambiaron, la mitad recibió su primer cambio en ${plural(P.mediana, "día", "días")} o menos desde su publicación; ` +
      `${miles(P.hasta_90)}, en los tres primeros meses, y ${miles(P.mas_365)}, pasado más de un año. ` : "") +
    (D.primer_anio.de ? `De las ${miles(D.primer_anio.de)} que ya llevan más de un año publicadas, ${miles(D.primer_anio.cambiadas)} (${pct(D.primer_anio.cambiadas, D.primer_anio.de)} %) se cambiaron en su primer año. ` : "") +
    (quien && totalQuien ? `De los ${miles(totalQuien)} cambios (cada norma que cambia otra cuenta una vez), ` +
      lista(D.quien_cambia.slice(0, 2).map((q) => `${miles(q.n)} los hizo ${QUIEN_CAMBIA[q.clave] || q.etiqueta.toLowerCase()}`)) + "." : "");

  const M = D.mas_cambiadas;
  const primera = M[0];
  $("lectura-mas-cambiadas").textContent = primera
    ? `La que más se cambió es el ${primera.nombre} (${recortar(primera.titulo.replace(/^[^,]*,[^,]*, /, "").replace(/\.$/, ""), 120)}): ` +
      `${plural(primera.veces, "norma distinta la cambió", "normas distintas la cambiaron")} desde el ${fechaMedia(primera.fecha)}. ` +
      "Las normas que organizan los ministerios se cambian a menudo: cada vez que se crea, se mueve o se suprime una unidad."
    : "Ninguna norma de la legislatura se ha cambiado más de una vez.";
  $("resumen-mas-cambiadas").textContent = `Ver las ${miles(M.length)} normas de la legislatura que más se cambiaron`;
  $("tabla-mas-cambiadas").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Norma", "Publicada", "Normas que la cambiaron", "Hoy"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...M.map((x) => el("tr", {},
      el("td", { clase: "celda-titular" }, el("a", { href: `index.html#${x.id}`, texto: recortar(x.titulo, 160) })),
      el("td", { texto: fechaConAño(x.fecha) }),
      el("td", {}, `${miles(x.veces)}: `, ...x.por.flatMap((c, i) => [i ? ", " : "",
        el("a", { href: `index.html#${c.id}`, texto: recortar(c.nombre, 60) })])),
      el("td", { texto: ESTADO_DESPUES[x.estado] || "" })))));

  const A = D.anteriores;
  $("lectura-anteriores").hidden = !A;
  if (!A) return;
  const top = A.lista[0];
  $("lectura-anteriores").textContent =
    `Las normas del Estado de la legislatura cambiaron también ${miles(A.normas)} normas anteriores (${miles(A.modificadoras)} normas cambian al menos una). ` +
    `${miles(A.de_antes_de_2000)} son de antes de 2000` +
    (A.mas_antigua ? `; la más antigua, de ${A.mas_antigua.año}${A.mas_antigua.titulo ? ` (${A.mas_antigua.titulo})` : ""}. ` : ". ") +
    (top ? `La que más veces se tocó es ${top.titulo ? `la ${recortar(top.titulo, 110)}` : top.id}: ${plural(top.veces, "norma distinta de la legislatura la cambió", "normas distintas de la legislatura la cambiaron")}.` : "");
  $("resumen-anteriores").textContent = `Ver las ${miles(A.lista.length)} normas anteriores más cambiadas`;
  const relaciones = (r) => Object.entries(r).map(([k, v]) => `${k.toLowerCase()} ${miles(v)}`).join(", ");
  $("tabla-anteriores").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Norma", "Año", "Normas de la legislatura que la cambian", "Cómo", "Última"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...A.lista.map((x) => el("tr", {},
      el("td", { clase: "celda-titular" }, el("a", { href: URL_DOC(x.id), target: "_blank", rel: "noopener", texto: x.titulo ? recortar(x.titulo, 160) : x.id })),
      el("td", { texto: x.año ? String(x.año) : "—" }),
      el("td", { texto: miles(x.veces) }),
      el("td", { texto: mayuscula(relaciones(x.relaciones)) }),
      el("td", { texto: fechaConAño(x.ultima) })))));
  $("despues-nota").textContent =
    "Solo cuentan los cambios expresos que el BOE anota en la legislación consolidada (modifica, añade, suprime, sustituye, deja sin efecto, prorroga, suspende o deroga); " +
    "no las sentencias, que están en «Los tribunales», ni las correcciones de errores. Cada norma que cambia otra cuenta una vez, aunque toque muchos artículos. " +
    "Una derogación es «entera» cuando el BOE no dice qué parte deroga. La fecha de un cambio es la de publicación de la norma que lo hace. " +
    "Las normas anteriores salen del análisis que el BOE publica con cada norma (también con las que no consolida). " +
    "Datos: legislación consolidada y diario oficial del BOE, datos abiertos.";
}

function pintarGraficoDespues(I) {
  const D = I.cambios_despues;
  if (!D) return;
  const filas = D.por_categoria.filter((c) => c.consolidadas);
  graficoPorcentajes("despues", $("grafico-despues"), filas, (c) => c.etiqueta,
    ESTADOS_DESPUES.filter((e) => filas.some((c) => c.cuentas[e.clave])), (c) => c.consolidadas,
    (c) => `Consolidadas: ${miles(c.consolidadas)} de ${miles(c.consolidadas + c.no_consolidadas)}`);
}

// «Ministerio de Asuntos Exteriores, …» → «Asuntos Exteriores, …» en el eje (el nombre entero va en la tabla y el tooltip).
const organoCorto = (o) => mayuscula(o.replace(/^Ministerio (?:para la |de la |del |de |para )/, ""));
const decimal = (x) => x.toLocaleString("es-ES", { maximumFractionDigits: 1 });

function pintarCorrecciones(I) {
  const C = I.correcciones_por_organo;
  $("correcciones").hidden = !C;
  if (!C) return;
  const mayor = C.organos.reduce((a, o) => (o.tasa > a.tasa ? o : a), C.organos[0]);
  const exteriores = C.organos.find((o) => o.organo.startsWith("Ministerio de Asuntos Exteriores"));
  $("esencial-correcciones").textContent =
    `Entre el ${fechaMedia(I.desde)} y el ${fechaMedia(I.hasta)}, la sección I del BOE publicó ${plural(C.total, "corrección de errores", "correcciones de errores")}; ` +
    `las de órganos del Estado son unas ${decimal((100 * C.estatales) / C.normas_estatales)} por cada 100 normas del Estado. ` +
    (C.dias ? `La mitad llegó en ${plural(C.dias.mediana, "día", "días")} o menos desde la norma corregida.` : "");
  $("lectura-correcciones").textContent =
    `Entre el ${fechaMedia(I.desde)} y el ${fechaMedia(I.hasta)}, la sección I del BOE publicó ${plural(C.total, "corrección de errores", "correcciones de errores")}: ` +
    `${miles(C.estatales)} de órganos del Estado y ${miles(C.autonomicas)} de comunidades autónomas. ` +
    `Son unas ${decimal((100 * C.estatales) / C.normas_estatales)} por cada 100 normas del Estado (${miles(C.normas_estatales)}). ` +
    (mayor ? `La proporción más alta, entre los órganos con al menos ${miles(C.minimo_normas)} normas, es la de ${mayor.organo === "Jefatura del Estado" ? "la Jefatura del Estado, que publica las leyes, los decretos-ley y los tratados que firma el Rey" : mayor.organo}: ` +
      `${miles(mayor.correcciones)} correcciones de ${miles(mayor.normas)} normas (${decimal(mayor.tasa)} por cada 100). ` : "") +
    (exteriores && exteriores.de_acuerdos_internacionales ? `De las ${miles(exteriores.correcciones)} de Exteriores, ${miles(exteriores.de_acuerdos_internacionales)} corrigen tratados, enmiendas a convenios y otros textos internacionales. ` : "") +
    (C.dias ? `La mitad de las correcciones llegan en ${plural(C.dias.mediana, "día", "días")} o menos desde la norma; ${miles(C.dias.hasta_7)} en la primera semana y ${miles(C.dias.mas_de_180)} más de seis meses después.` : "");
  const conVarias = C.ejemplos.filter((e) => e.correcciones.length > 1).length;
  $("resumen-correcciones").textContent = conVarias
    ? `Ver normas corregidas (${plural(conVarias, "norma del Estado corregida dos veces o más", "normas del Estado corregidas dos veces o más")} y las últimas corregidas)`
    : "Ver las últimas normas del Estado corregidas";
  $("tabla-correcciones").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Norma corregida", "Órgano", "Publicada", "Corrección"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...C.ejemplos.map((x) => el("tr", {},
      el("td", { clase: "celda-titular" }, el("a", { href: `index.html#${x.id}`, texto: recortar(x.titulo, 160) })),
      el("td", { texto: x.organo }),
      el("td", { texto: `${fechaCorta(x.fecha)} ${x.fecha.slice(0, 4)}` }),
      el("td", {}, ...x.correcciones.flatMap((c, i) => [i ? el("br") : "",
        el("a", { href: `index.html#${c.id}`, texto: `${fechaCorta(c.fecha)} ${c.fecha.slice(0, 4)} (${plural(c.dias, "día", "días")} después)` })]))))));
  $("correcciones-nota").textContent =
    `Solo se muestran los órganos con al menos ${miles(C.minimo_normas)} normas propias en el periodo (sin contar sus correcciones), ordenados por cuántas publican: con menos, una sola corrección mueve mucho la proporción. ` +
    "Los ministerios llevan el nombre que les da el BOE; los anteriores a la reestructuración de noviembre de 2023 se cuentan aparte, porque no siempre son el mismo ministerio con otro nombre. " +
    "Una corrección puede ser de una norma anterior al periodo, así que la proporción compara lo que cada órgano publicó y corrigió en estos años, no qué parte de sus normas tuvo errores. " +
    `${miles(C.enlazadas)} de las ${miles(C.total)} correcciones se han enlazado con la norma que corrigen (mismo título oficial y mismo órgano); el resto corrige normas anteriores o de otras secciones del BOE, o su título no coincide exactamente. ` +
    "Datos: sección I del BOE, rango «Corrección (errores o erratas)».";
}

function pintarGraficoCorrecciones(I) {
  const C = I.correcciones_por_organo;
  if (!C) return;
  const O = C.organos;
  const tasa = (n, o) => Math.round((1000 * n) / o.normas) / 10;
  const series = [
    { label: "De acuerdos internacionales", color: "--s2", n: (o) => o.de_acuerdos_internacionales },
    { label: "De otras normas", color: "--s1", n: (o) => o.correcciones - o.de_acuerdos_internacionales },
  ].filter((x) => O.some((o) => x.n(o)));
  nuevoGrafico("correcciones", $("grafico-correcciones"), {
    type: "bar",
    data: { labels: O.map((o) => enLineas(organoCorto(o.organo), estrecho() ? 22 : 52)),
      datasets: series.map((x) => ({ label: x.label, backgroundColor: variable(x.color), borderColor: variable("--superficie"), borderWidth: 1,
        borderRadius: 4, maxBarThickness: 20, data: O.map((o) => tasa(x.n(o), o)), cuantas: O.map(x.n) })) },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: { x: { ...ejeValores(), stacked: true, title: { display: true, text: "Correcciones por cada 100 normas", color: variable("--tinta-2") } },
        y: { ...ejeNombres(), stacked: true } },
      plugins: { legend: series.length > 1 ? leyendaArriba() : { display: false },
        tooltip: { callbacks: {
          title: (items) => O[items[0].dataIndex].organo,
          label: (item) => `${item.dataset.label}: ${plural(item.dataset.cuantas[item.dataIndex], "corrección", "correcciones")} (${decimal(item.raw)} por cada 100)`,
          footer: (items) => { const o = O[items[0].dataIndex]; return `En total: ${miles(o.correcciones)} de ${plural(o.normas, "norma", "normas")} (${decimal(o.tasa)} por cada 100)`; },
        } } },
    },
  });
}

function pintarLeyes(I) {
  $("resumen-leyes").textContent = `Ver las ${miles(I.leyes.length)} leyes y reformas de la Constitución de la legislatura`;
  $("tabla-leyes").replaceChildren(
    el("thead", {}, el("tr", {}, ...["Publicada", "Rango", "Ley", "Tema"].map((t) => el("th", { texto: t })))),
    el("tbody", {}, ...I.leyes.map((x) => el("tr", {},
      el("td", { texto: `${fechaCorta(x.fecha)} ${x.fecha.slice(0, 4)}` }),
      el("td", { texto: x.rango === "Reforma" ? "Reforma de la Constitución" : x.rango }),
      el("td", { clase: "celda-titular" }, el("a", { href: `index.html#${x.id}`, texto: x.titulo })),
      el("td", { texto: x.tema || "—" })))));
}

// ---------- El dinero, por tema (indice.dinero_por_tema, acumulado de todas las normas guardadas) ----------

// Color de cada tipo de dinero, en el orden de columnas; los mismos que .dinero-movil .c0-.c3 en estilos.css
const COLORES_DINERO = ["--s1", "--s2", "--s7", "--s3"];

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
  // Vista de móvil (<=640 px): lista plegable, una por tema; la barra apilada se mide contra el mayor total con dinero
  const maxTotal = Math.max(1, ...d.filas.map(suma));
  const punto = (k) => el("span", { clase: `pt c${k}`, "aria-hidden": "true" });
  $("lista-dinero-tema").replaceChildren(
    el("p", { clase: "leyenda-dinero" }, ...d.columnas.flatMap((c, k) => [k ? " · " : null, punto(k), leyenda[c] || c])),
    ...d.filas.map((f) => {
      const t = suma(f);
      const apil = el("div", { clase: "apil-marco", "aria-hidden": "true" });
      const interior = el("div", { clase: "apil" });
      interior.style.width = `${t / maxTotal * 100}%`;
      for (const [k, c] of d.columnas.entries()) {
        const seg = el("i", { clase: `c${k}` });
        seg.style.width = `${(f.celdas[c] || 0) / (t || 1) * 100}%`;
        interior.append(seg);
      }
      apil.append(interior);
      return el("details", { clase: "mz" },
        el("summary", {}, el("div", { clase: "cab" }, el("b", { texto: f.tema }), el("span", { clase: "n", texto: miles(t) })), apil),
        el("div", { clase: "lin" },
          ...d.columnas.flatMap((c, k) => {
            const n = f.celdas[c] || 0;
            const barra = el("span", { clase: "barra", "aria-hidden": "true" }, el("i"));
            barra.firstChild.style.width = `${n / maximo * 100}%`;
            return [el("span", {}, punto(k), leyenda[c] || c), el("span", { clase: "n", texto: miles(n) }), barra];
          }),
          el("span", { clase: "normas-tema", texto: "Normas del tema" }), el("span", { clase: "n", texto: miles(f.total) })));
    }));
  // Gráfico de escritorio (>640 px; en móvil se oculta con CSS): barras apiladas, escala común en número de normas
  const filasG = d.filas;
  const nombre = (c) => leyenda[c] || c;
  const mayor = filasG.reduce((a, f) => (suma(f) > suma(a) ? f : a), filasG[0]);
  $("grafico-dinero-tema").setAttribute("aria-label",
    `Barras horizontales apiladas: normas con dinero de cada uno de los ${filasG.length} temas, por tipo de dinero. El detalle está en la tabla de debajo.`);
  $("caja-grafico-dinero-tema").style.height = `${Math.max(180, 90 + filasG.length * 36)}px`;
  $("nota-grafico-dinero-tema").textContent =
    `La escala es la misma para todos los temas: ${mayor.tema} es el que tiene más normas con dinero (${miles(suma(mayor))}) y marca el ancho; ` +
    `los temas con pocas normas se ven muy cortos. Las cifras exactas están en la tabla.`;
  nuevoGrafico("dineroTema", $("grafico-dinero-tema"), {
    type: "bar",
    data: { labels: filasG.map((f) => f.tema),
      datasets: d.columnas.map((c, k) => ({ label: nombre(c), data: filasG.map((f) => f.celdas[c] || 0),
        backgroundColor: variable(COLORES_DINERO[k % COLORES_DINERO.length]), borderColor: variable("--fondo"), borderWidth: { right: 2 }, maxBarThickness: 24 })) },
    options: {
      indexAxis: "y", responsive: true, maintainAspectRatio: false,
      scales: { x: { stacked: true, ...ejeValores(), title: { display: true, text: "Normas con dinero", color: variable("--tinta-2") } },
        y: { stacked: true, ...ejeNombres() } },
      plugins: { legend: leyendaArriba(),
        tooltip: { callbacks: { title: (items) => filasG[items[0].dataIndex].tema,
          label: (item) => `${item.dataset.label}: ${plural(item.raw, "norma", "normas")}`,
          footer: (items) => `Total con dinero: ${miles(suma(filasG[items[0].dataIndex]))} de ${plural(filasG[items[0].dataIndex].total, "norma", "normas")} del tema` } } },
    },
  });
  seccion.hidden = false;
}

window.PAGINA = {
  sinEdicion: true,
  preparar() {
    repintarAlCambiar(() => { pintarLegislatura(); pintarEncargos(); pintarDineroPorTema(); cargarInforme().then(pintarInforme); });
  },
  pintar() {
    pintarEtiquetaLegislatura();
    pintarLegislatura();
    pintarEncargos();
    pintarDineroPorTema();
    cargarInforme().then(pintarInforme).then(irAlAncla);
  },
};
