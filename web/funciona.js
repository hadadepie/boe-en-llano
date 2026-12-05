/* El BOE en llano — las dos imágenes de «Cómo funciona» que comparten guia.html y vistazo.html:
   «¿Quién elige a quién?» (.funciona-elige) y la parte fija de «Ley o decreto-ley» (.funciona-ley, los tres carriles).
   Pinta en cada contenedor con esas clases; los textos son constantes de este archivo (no vienen de datos externos).
   En .funciona-elige, data-enlace es la dirección de «Ver el esquema completo →». Sin dependencias. */

"use strict";

const FUNCIONA_FLECHA = '<svg class="vistazo-flecha-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
const FUNCIONA_SEPARADOR = `<li class="vistazo-flecha" aria-hidden="true">${FUNCIONA_FLECHA}</li>`;

function funcionaIcono(trazos) {
  return `<svg class="vistazo-icono" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${trazos}</svg>`;
}

function funcionaPaso(rol, trazos, palabra, linea) {
  return `<li class="vistazo-paso ${rol}">${funcionaIcono(trazos)}<strong class="vistazo-palabra">${palabra}</strong><span class="vistazo-linea">${linea}</span></li>`;
}

function funcionaFicha(clase, fuerte, resto) {
  return `<li class="vistazo-ficha ${clase}"><strong>${fuerte}</strong>${resto ? `<span>${resto}</span>` : ""}</li>`;
}

function funcionaCarril(extra, etiqueta, nombre, fichas, pie) {
  return `<div class="vistazo-carril ${extra}" role="group" aria-label="${etiqueta}">` +
    `<p class="vistazo-carril-nombre">${nombre}</p><ol class="vistazo-fichas">${fichas.join(FUNCIONA_SEPARADOR)}</ol>${pie || ""}</div>`;
}

function funcionaPintarElige(caja) {
  const pasos = [
    funcionaPaso("rol-ciudadania", '<circle cx="12" cy="7" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>', "Tú", "Votas en las elecciones generales."),
    funcionaPaso("rol-cortes", '<path d="M3 22h18"/><path d="M6 18v-7M10 18v-7M14 18v-7M18 18v-7"/><path d="M12 2 20.5 7H3.5z"/>', "Las Cortes", "Congreso y Senado votan las leyes."),
    funcionaPaso("rol-gobierno", '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>', "El Gobierno", "El Congreso elige al presidente. El Gobierno aprueba decretos y órdenes."),
    funcionaPaso("rol-boe", '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>', "El BOE", "Todo se publica aquí. Sin publicarse, ninguna norma se puede aplicar."),
    funcionaPaso("rol-justicia", '<path d="M12 3v18M7 21h10M5 7h14"/><path d="m5 7-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/>', "Los tribunales", "Pueden anular una norma que no respete la Constitución o la ley."),
  ];
  caja.innerHTML =
    '<h2 id="v-quien" class="vistazo-pregunta">¿Quién elige a quién?</h2>' +
    '<p class="vistazo-idea">Tu voto elige las Cortes; el Congreso elige al presidente del Gobierno; lo que aprueban sale en el BOE, y los tribunales pueden anularlo.</p>' +
    '<div class="vistazo-dibujo" role="group" aria-label="Cadena de cinco pasos: tú votas en las elecciones generales; las Cortes (Congreso y Senado) votan las leyes; el Gobierno, que elige el Congreso, aprueba decretos y órdenes; el BOE publica todo, y sin publicarse ninguna norma se puede aplicar; los tribunales pueden anular una norma que no respete la Constitución o la ley.">' +
    `<ol class="vistazo-cadena">${pasos.join(FUNCIONA_SEPARADOR)}</ol></div>` +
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
  const ley = funcionaCarril("", "Ley: primero la propuesta del Gobierno o de los grupos, después el voto del Congreso y el Senado, con enmiendas, y por último la entrada en vigor al publicarse en el BOE.", "Ley", [
    funcionaFicha("vistazo-neutra", "Propuesta", "del Gobierno o de los grupos"),
    funcionaFicha("vistazo-voto", "VOTO", "Congreso y Senado, con enmiendas"),
    funcionaFicha("vistazo-vigor", "EN VIGOR", "se publica en el BOE"),
  ]);
  const decretoLey = funcionaCarril("", "Decreto-ley: primero el Gobierno, por urgencia; después la entrada en vigor al publicarse en el BOE; y al final el voto del Congreso, en 30 días hábiles: sí o no, sin cambiarlo.", "Decreto-ley", [
    funcionaFicha("vistazo-neutra", "Gobierno", "por urgencia"),
    funcionaFicha("vistazo-vigor", "EN VIGOR", "se publica en el BOE"),
    funcionaFicha("vistazo-voto", "VOTO", "el Congreso, en 30 días hábiles: sí o no, sin cambiarlo"),
  ]);
  const decreto = funcionaCarril("vistazo-carril-chico", "Real decreto u orden: el Gobierno o el ministerio lo aprueba y entra en vigor al publicarse en el BOE; sin votación.", "Real decreto u orden", [
    funcionaFicha("vistazo-neutra", "Gobierno o ministerio", ""),
    funcionaFicha("vistazo-vigor", "EN VIGOR", "se publica en el BOE"),
  ], '<p class="vistazo-etiqueta">sin votación</p>');
  caja.innerHTML =
    '<h2 id="v-orden" class="vistazo-pregunta">Ley o decreto-ley: ¿se vota antes o después?</h2>' +
    '<p class="vistazo-idea">Una ley se vota antes de entrar en vigor. Un decreto-ley entra en vigor primero y se vota después.</p>' +
    `<div class="vistazo-dibujo vistazo-carriles">${ley}${decretoLey}${decreto}</div>`;
}

document.querySelectorAll(".funciona-elige").forEach(funcionaPintarElige);
document.querySelectorAll(".funciona-ley").forEach(funcionaPintarLey);
