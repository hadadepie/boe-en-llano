/* El BOE en llano — mejoras de la cabecera en las nueve páginas. «Menú» y el selector de semana son
   <details name="cabecera"> y funcionan sin esto; aquí solo se cierran con Esc, al pulsar fuera y al salir con Tab. */

"use strict";

(() => {
  const abiertos = () => document.querySelectorAll("details.desplegable[open]");
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    for (const d of abiertos()) {
      const teniaElFoco = d.contains(document.activeElement);
      d.open = false;
      if (teniaElFoco) d.querySelector("summary").focus();
    }
  });
  // composedPath() y no contains(): «Ver la edición en curso» se borra a sí mismo al pulsarlo.
  document.addEventListener("click", (e) => {
    const camino = e.composedPath();
    for (const d of abiertos()) if (!camino.includes(d)) d.open = false;
  });
  // Sin relatedTarget (texto del panel, Safari al pulsar un botón, cambio de ventana) no se cierra.
  document.addEventListener("focusout", (e) => {
    const destino = e.relatedTarget;
    if (destino) for (const d of abiertos()) if (d.contains(e.target) && !d.contains(destino)) d.open = false;
  });
})();
