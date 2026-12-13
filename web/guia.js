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

/* Dibujo de cuadrados «leyes frente a decretos-ley» de la tarjeta «Ley o decreto-ley»: un cuadrado por norma, con las
   cuentas de datos/informe.json. Sin esas cifras, el bloque entero (nota y fuente incluidas) se queda oculto.
   Las ayudas de texto son las de app.js e informe.js, que la guía no carga. */
(async () => {
  const leer = async (nombre) => (await fetch(`datos/${nombre}`, { cache: "no-cache" })).json();
  const miles = (n) => n.toLocaleString("es-ES", { useGrouping: "always" });
  const plural = (k, uno, varios) => `${miles(k)} ${k === 1 ? uno : varios}`;
  const unos = (x) => (Number.isInteger(x) ? miles(x) : `unos ${miles(Math.round(x))}`);
  const porId = (id) => document.getElementById(id);
  try {
    const informe = await leer("informe.json");
    const cat = Object.fromEntries(informe.categorias.map((c) => [c.clave, c]));
    const leyes = cat.cortes ? cat.cortes.n : 0, rdl = cat.rdl ? cat.rdl.n : 0;
    if (!(leyes && rdl)) return;
    // Un cuadrado por norma, en grupos de 10 (cada grupo, un bloque que no se parte) para poder contarlos.
    const cuadros = (id, n) => porId(id).replaceChildren(...Array.from({ length: Math.ceil(n / 10) }, (_, g) => {
      const grupo = document.createElement("span");
      grupo.className = "vistazo-grupo";
      grupo.append(...Array.from({ length: Math.min(10, n - g * 10) }, () => document.createElement("i")));
      return grupo;
    }));
    cuadros("vistazo-cuadros-leyes", leyes);
    cuadros("vistazo-cuadros-rdl", rdl);
    porId("vistazo-etiqueta-leyes").textContent = plural(leyes, "ley", "leyes");
    porId("vistazo-etiqueta-rdl").textContent = plural(rdl, "decreto-ley", "decretos-ley");
    const proporcion = `${unos(rdl / leyes)} decretos-ley por cada ley.`;
    porId("vistazo-proporcion").textContent = proporcion.charAt(0).toUpperCase() + proporcion.slice(1);
    const pictograma = porId("vistazo-pictograma");
    pictograma.setAttribute("role", "img");
    pictograma.setAttribute("aria-label", `${plural(leyes, "ley", "leyes")} y ${plural(rdl, "decreto-ley", "decretos-ley")}: ${proporcion}`);
    porId("guia-cuadros").hidden = false;
    // El número de la legislatura del subtítulo es opcional: sin él queda «En la legislatura».
    const L = (await leer("indice.json")).legislatura;
    if (L && L.legislatura) {
      // «hasta el…» es el último día que cuentan las cifras (informe.json); sin fecha válida, queda sin ella.
      const hasta = new Date(`${informe.hasta}T12:00:00`);
      const cola = Number.isNaN(hasta.getTime()) ? "" : `, hasta el ${hasta.toLocaleDateString("es-ES", { dateStyle: "long" })}`;
      porId("vistazo-subtitulo").textContent = `En la ${L.legislatura} legislatura${cola}`;
    }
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
