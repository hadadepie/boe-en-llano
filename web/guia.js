/* Guía: la fecha de la última actualización de los datos (la guía no carga app.js). */
(async () => {
  try {
    const r = await fetch("datos/indice.json", { cache: "no-cache" });
    const generado = new Date((await r.json()).generado);
    if (Number.isNaN(generado.getTime())) return;
    const fecha = generado.toLocaleDateString("es-ES", { dateStyle: "long" });
    document.getElementById("datos-al").textContent = `Datos actualizados el ${fecha}`;
    document.getElementById("datos-al-guia").textContent = `La última actualización es del ${fecha}.`;
  } catch {
    /* Sin datos, la guía se lee igual. */
  }
})();

/* Anclas que llegan a contenido plegado (p. ej. guia.html#g-actores, dentro de «Ver los tres esquemas completos»):
   se abre cada <details> que lo contiene y se baja hasta él. Es lo mismo que hace informe.js (abrirHasta/irAlAncla),
   que aquí no se carga porque depende de app.js. */
function abrirHasta(destino) {
  for (let d = destino.closest("details"); d; d = d.parentElement && d.parentElement.closest("details")) d.open = true;
  // Un título visible con su contenido plegado al lado (p. ej. #g-actores y #g-actores-detalle): se abre también.
  const plegado = document.getElementById(`${destino.id}-detalle`);
  if (plegado && plegado.tagName === "DETAILS") plegado.open = true;
}
function irAlAncla() {
  const destino = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (destino) { abrirHasta(destino); destino.scrollIntoView(); }
}
irAlAncla();
window.addEventListener("hashchange", irAlAncla);
// Un enlace de la propia página al ancla en la que ya se está no cambia el hash: se despliega al pulsarlo.
document.addEventListener("click", (e) => {
  const a = e.target.closest && e.target.closest('a[href^="#"]');
  const destino = a && a.getAttribute("href").length > 1 && document.getElementById(a.getAttribute("href").slice(1));
  if (destino) abrirHasta(destino);
});
