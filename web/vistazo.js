/* El BOE en llano — «En un vistazo» (vistazo.html, maqueta): seis infografías. La 1.ª y la 3.ª son texto fijo
   en el HTML; en las demás las cifras salen de los datos y, si falta uno, esa línea o ese dibujo no sale:
   la 2.ª, de datos/informe.json (las cuentas de «La legislatura en pocas frases» de legislatura.js); la 4.ª
   (sin_presupuestos) y la 5.ª (sentencias_tc), del mismo informe, con las condiciones de dinero.js y tribunales.js
   y los dibujos comunes en informe.js;
   la 6.ª, de datos/umbrales.json (las tres tarjetas de umbrales.html, calculadas en informe.js).
   Usa lo común de app.js e informe.js. */

"use strict";

function pintarVistazo(I) {
  const caja = $("vistazo-cifras");
  const L = estado.indice.legislatura;
  if (!I) { caja.hidden = true; return; }
  if (L && L.legislatura) $("vistazo-subtitulo").textContent = `En la ${L.legislatura} legislatura`;
  const cat = Object.fromEntries(I.categorias.map((c) => [c.clave, c]));
  const leyes = cat.cortes ? cat.cortes.n : 0, rdl = cat.rdl ? cat.rdl.n : 0, rd = cat.rd ? cat.rd.n : 0;
  const R = L && L.resumen;
  const lineas = [];

  const pictograma = $("vistazo-pictograma");
  pictograma.hidden = !(leyes && cat.rdl);
  if (!pictograma.hidden) {
    const cuadros = (id, n) => $(id).replaceChildren(...Array.from({ length: n }, () => el("i", {})));
    cuadros("vistazo-cuadros-leyes", leyes);
    cuadros("vistazo-cuadros-rdl", rdl);
    $("vistazo-etiqueta-leyes").textContent = plural(leyes, "ley", "leyes");
    $("vistazo-etiqueta-rdl").textContent = plural(rdl, "decreto-ley", "decretos-ley");
    $("vistazo-proporcion").textContent = `${mayuscula(unos(rdl / leyes))} decretos-ley por cada ley.`;
    pictograma.setAttribute("role", "img");
    pictograma.setAttribute("aria-label", `${plural(leyes, "ley", "leyes")} y ${plural(rdl, "decreto-ley", "decretos-ley")}: ${unos(rdl / leyes)} decretos-ley por cada ley.`);
  }
  if (rd) lineas.push(`Además, ${plural(rd, "real decreto", "reales decretos")}, sin votación.`);

  const v = I.vigencia && I.vigencia.find((x) => x.grupo === "Reales decretos-ley");
  if (v && v.total - v.sin_parrafo)
    lineas.push(`${miles(v.tipos.mismo_dia + v.tipos.dia_siguiente)} de los ${miles(v.total - v.sin_parrafo)} decretos-ley entraron en vigor el mismo día de publicarse o al siguiente.`);

  if (R && R.derogado)
    lineas.push(`El Congreso derogó ${miles(R.derogado)} al no convalidar${R.derogado === 1 ? "lo" : "los"}.`);

  $("vistazo-lineas").replaceChildren(...lineas.map((t) => el("li", { texto: t })));
  caja.hidden = !(lineas.length || !pictograma.hidden);
}

// Una tarjeta y su entrada del índice salen o se ocultan juntas.
function mostrarTarjeta(id, indice, visible) {
  $(id).hidden = !visible;
  $(indice).hidden = !visible;
  // Si se llegó con #id (p. ej. desde las miniaturas de la portada), la tarjeta aún estaba oculta: saltar ahora.
  if (visible && location.hash === `#${id}`) $(id).scrollIntoView();
}

// Tarjeta 4 · ¿Hay Presupuestos nuevos? (informe.sin_presupuestos; las mismas cuentas que dinero.js)
function pintarDinero(I) {
  const S = I && I.sin_presupuestos;
  mostrarTarjeta("v-dinero", "vi-dinero", !!S);
  if (!S) return;
  $("vd-idea").textContent = S.leyes.length
    ? `En la legislatura se publicaron ${plural(S.leyes.length, "ley", "leyes")} de Presupuestos.`
    : "En toda la legislatura no se publicó ninguna ley de Presupuestos: siguieron prorrogados los de 2023.";

  // El dibujo (casillas por ejercicio y pictograma de decretos-ley) es común con dinero.html: está en informe.js.
  pintarImagenSinPresupuestos(S, { ejercicios: $("vd-ejercicios"), creditos: $("vd-creditos"), cuadros: $("vd-cuadros"),
    proporcion: $("vd-proporcion"), anio: $("vd-anio") });
}

// Tarjeta 5 · ¿Cuánto tarda el Constitucional? (informe.sentencias_tc; la lectura de tribunales.js)
function pintarTribunalesVistazo(I) {
  const S = I && I.sentencias_tc;
  mostrarTarjeta("v-tribunales", "vi-tribunales", !!S && !!S.admisiones);
  if (!S || !S.admisiones) return;
  $("vt-idea").textContent = `De los ${miles(S.admisiones)} recursos y cuestiones de inconstitucionalidad admitidos en la legislatura, ${miles(S.admisiones_resueltas)} tienen ya sentencia.`;
  // El dibujo (cuadrados y regla de días) es común con tribunales.html: está en informe.js.
  pintarImagenTribunales(S, { admisiones: $("vt-admisiones"), cuadros: $("vt-cuadros"), con: $("vt-con"), sin: $("vt-sin"), regla: $("vt-regla"),
    tick: { min: $("vt-tick-min"), mediana: $("vt-tick-mediana"), max: $("vt-tick-max") },
    rotulo: { min: $("vt-min"), mediana: $("vt-mediana"), max: $("vt-max") } });
  $("vt-nota").textContent = `Solo cuenta lo admitido desde el ${fechaMedia(I.desde)}: los asuntos anteriores, que llevan más tiempo esperando, no entran.`;
}

// Tarjeta 6 · ¿Lo de ahora es excepcional? (datos/umbrales.json; las tres tarjetas de umbrales.html)
function pintarUmbralVistazo(U) {
  const tarjetas = tarjetasUmbral(U);
  mostrarTarjeta("v-umbral", "vi-umbral", tarjetas.length > 0);
  $("vu-filas").replaceChildren(...tarjetas.map((t) => el("li", { clase: "vistazo-umbral-fila" },
    el("strong", { clase: "vistazo-umbral-titulo", texto: t.titulo }),
    el("span", { clase: "vistazo-umbral-cifra", texto: t.cifra }),
    el("span", { clase: `marcador-umbral ${t.encima ? "encima" : "debajo"}`, texto: textoMarcador(t.encima) }),
    el("span", { clase: "vistazo-umbral-serie", texto: `En toda la serie: ${t.serie}` }))));
}

function pintarTodo() {
  cargarInforme().then((I) => { pintarVistazo(I); pintarDinero(I); pintarTribunalesVistazo(I); });
  cargarUmbrales().then(pintarUmbralVistazo);
}

window.PAGINA = {
  sinEdicion: true,
  preparar() { repintarAlCambiar(pintarTodo); },
  pintar() {
    pintarEtiquetaLegislatura();
    pintarTodo();
  },
};
