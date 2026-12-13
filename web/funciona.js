/* El BOE en llano — las dos imágenes de «Cómo funciona» de guia.html:
   «¿Quién elige a quién?» (.funciona-elige) y la parte fija de «Ley o decreto-ley» (.funciona-ley, los tres carriles).
   Pinta en cada contenedor con esas clases; los textos son constantes de este archivo (no vienen de datos externos).
   En .funciona-elige, data-enlace es la dirección de «Ver el esquema completo →». Sin dependencias. */

"use strict";

/* Nodo de cada paso: círculo (cuadrado de 4 px si «entra en vigor»), con el mismo color por papel en las dos imágenes:
   gob (Gobierno), voto (Cortes, «se vota»), vigor (BOE, «entra en vigor»), sin o vacío (gris: Tú, tribunales, «sin voto»). */
function funcionaNodo(tipo, contenido) {
  return `<span class="fn-nodo ${tipo}" aria-hidden="true">${contenido}</span>`;
}

function funcionaIcono(trazos) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${trazos}</svg>`;
}

/* Paso de «¿Quién elige a quién?»; el verbo (texto real) va en su propio elemento de la lista, entre este paso y el siguiente. */
function funcionaPaso(tipo, trazos, palabra, linea, verbo) {
  return `<li class="fn-paso">${funcionaNodo(tipo, funcionaIcono(trazos))}<div class="fn-tx"><b>${palabra}</b><span>${linea}</span></div></li>` +
    (verbo ? `<li class="fn-verbo" aria-hidden="true">${verbo}</li>` : "");
}

/* Carril de «Ley o decreto-ley»: pasos [tipo, nombre, detalle]; los tres nodos van en el orden de la historia. */
function funcionaCarril(etiqueta, nombre, pasos) {
  const filas = pasos.map(([tipo, n, d], i) =>
    `<li>${funcionaNodo(tipo, tipo === "sin" ? "–" : i + 1)}<span class="fn-n">${n}</span><span class="fn-d">${d}</span></li>`).join("");
  return `<div class="fn-carril" role="group" aria-label="${etiqueta}"><p class="fn-nombre">${nombre}</p><ol class="fn-fila">${filas}</ol></div>`;
}

function funcionaPintarElige(caja) {
  const pasos = [
    funcionaPaso("", '<circle cx="12" cy="7" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>', "Tú", "Votas en las elecciones generales.", "eliges"),
    funcionaPaso("voto", '<path d="M3 22h18"/><path d="M6 18v-7M10 18v-7M14 18v-7M18 18v-7"/><path d="M12 2 20.5 7H3.5z"/>', "Las Cortes", "Congreso y Senado votan las leyes.", "el Congreso elige al presidente"),
    funcionaPaso("gob", '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>', "El Gobierno", "El Congreso elige al presidente. El Gobierno aprueba decretos y órdenes.", "publica"),
    funcionaPaso("vigor", '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>', "El BOE", "Todo se publica aquí. Sin publicarse, ninguna norma se puede aplicar.", "los tribunales pueden anular"),
    funcionaPaso("", '<path d="M12 3v18M7 21h10M5 7h14"/><path d="m5 7-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/>', "Los tribunales", "Pueden anular una norma que no respete la Constitución o la ley.", ""),
  ];
  caja.innerHTML =
    '<h2 id="v-quien" class="vistazo-pregunta">¿Quién elige a quién?</h2>' +
    '<p class="vistazo-idea">Tu voto elige las Cortes; el Congreso elige al presidente del Gobierno; lo que aprueban sale en el BOE, y los tribunales pueden anularlo.</p>' +
    '<div class="vistazo-dibujo" role="group" aria-label="Cadena de cinco pasos: tú votas en las elecciones generales y eliges las Cortes; las Cortes (Congreso y Senado) votan las leyes, y el Congreso elige al presidente del Gobierno; el Gobierno aprueba decretos y órdenes, y los publica; el BOE publica todo, y sin publicarse ninguna norma se puede aplicar; los tribunales pueden anular una norma que no respete la Constitución o la ley.">' +
    `<ol class="fn-cadena" role="list">${pasos.join("")}</ol></div>` +
    '<p class="vistazo-nota">El Rey firma las leyes y los decretos, pero no decide lo que dicen. Las comunidades autónomas tienen su propia cadena.</p>';
  const enlace = document.createElement("p");
  enlace.className = "vistazo-enlace";
  const a = document.createElement("a");
  a.href = caja.dataset.enlace || "guia.html#g-actores";
  a.textContent = "Ver el esquema completo →";
  enlace.append(a);
  caja.append(enlace);
}

function funcionaPintarLey(caja) {
  const ley = funcionaCarril("Ley: primero la propuesta del Gobierno o de los grupos, después el voto del Congreso y el Senado, con enmiendas, y por último la entrada en vigor al publicarse en el BOE.", "Ley", [
    ["gob", "Se propone", "Gobierno o grupos"],
    ["voto", "Se vota", "Congreso y Senado, con enmiendas"],
    ["vigor", "Entra en vigor", "al publicarse en el BOE"],
  ]);
  const decretoLey = funcionaCarril("Decreto-ley: primero el Gobierno, por urgencia; después la entrada en vigor al publicarse en el BOE; y al final el voto del Congreso, en 30 días hábiles: sí o no, sin cambiarlo.", "Decreto-ley", [
    ["gob", "Lo aprueba el Gobierno", "por urgencia"],
    ["vigor", "Entra en vigor", "al publicarse en el BOE"],
    ["voto", "Se vota", "Congreso, en 30 días hábiles: sí o no"],
  ]);
  const decreto = funcionaCarril("Real decreto u orden: el Gobierno o el ministerio lo aprueba y entra en vigor al publicarse en el BOE; sin votación.", "Real decreto u orden", [
    ["gob", "Lo aprueba", "Gobierno o ministerio"],
    ["vigor", "Entra en vigor", "al publicarse en el BOE"],
    ["sin", "Sin voto", "no pasa por el Congreso"],
  ]);
  caja.innerHTML =
    '<h2 id="v-orden" class="vistazo-pregunta">Ley o decreto-ley: ¿se vota antes o después?</h2>' +
    '<p class="vistazo-idea">Una ley se vota antes de entrar en vigor. Un decreto-ley entra en vigor primero y se vota después.</p>' +
    `<div class="fn-carriles">${ley}${decretoLey}${decreto}</div>` +
    '<p class="fn-leyenda"><i class="g" aria-hidden="true"></i>Lo propone el Gobierno o un grupo; lo aprueba el Gobierno<i class="c" aria-hidden="true"></i>Se vota<i class="q" aria-hidden="true"></i>Entra en vigor (BOE)</p>';
}

document.querySelectorAll(".funciona-elige").forEach(funcionaPintarElige);
document.querySelectorAll(".funciona-ley").forEach(funcionaPintarLey);
