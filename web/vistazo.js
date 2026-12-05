/* El BOE en llano — «En un vistazo» (vistazo.html, maqueta): seis infografías. La 1.ª y la 3.ª son texto fijo
   en el HTML; en las demás las cifras salen de los datos y, si falta uno, esa línea o ese dibujo no sale:
   la 2.ª, de datos/informe.json (las cuentas de «La legislatura en pocas frases» de legislatura.js); la 4.ª
   (sin_presupuestos) y la 5.ª (sentencias_tc), del mismo informe, con las condiciones de dinero.js y tribunales.js;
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
}

const cuadrados = (id, total, conClase) =>
  $(id).replaceChildren(...Array.from({ length: total }, (_, k) => el("i", conClase(k) ? { clase: conClase(k) } : {})));

// Tarjeta 4 · ¿Hay Presupuestos nuevos? (informe.sin_presupuestos; las mismas cuentas que dinero.js)
function pintarDinero(I) {
  const S = I && I.sin_presupuestos;
  mostrarTarjeta("v-dinero", "vi-dinero", !!S);
  if (!S) return;
  $("vd-idea").textContent = S.leyes.length
    ? `En la legislatura se publicaron ${plural(S.leyes.length, "ley", "leyes")} de Presupuestos.`
    : "En toda la legislatura no se publicó ninguna ley de Presupuestos: siguieron prorrogados los de 2023.";

  const ordenes = S.ordenes_elaboracion;
  $("vd-ejercicios").hidden = !ordenes.length;
  $("vd-ejercicios").replaceChildren(...ordenes.map((o) => {
    const ley = S.leyes.find((l) => String(l.ejercicio) === String(o.ejercicio));
    const linea = (marca, texto) => el("span", { clase: "vistazo-ejercicio-linea" }, el("span", { clase: "vistazo-marca", texto: marca, "aria-hidden": "true" }), ` ${texto}`);
    const lineas = [linea("✓", `Orden para elaborarlos · ${fechaMedia(o.fecha)}`)];
    if (ley) lineas.push(linea("✓", `Ley de Presupuestos: publicada${ley.fecha ? ` · ${fechaMedia(ley.fecha)}` : ""}`));
    else if (!S.leyes.length) lineas.push(linea("✗", "Ley de Presupuestos: no publicada"));
    return el("li", { clase: `vistazo-ejercicio${ley || S.leyes.length ? "" : " sin-ley"}` }, el("strong", { clase: "vistazo-ejercicio-anio", texto: o.ejercicio }), ...lineas);
  }));

  const ultimo = S.por_anio[S.por_anio.length - 1];
  $("vd-creditos").hidden = !S.rdl;
  if (!S.rdl) return;
  cuadrados("vd-cuadros", S.rdl, (k) => (k < S.rdl_con_creditos ? "" : "sin"));
  const texto = `${miles(S.rdl_con_creditos)} de los ${miles(S.rdl)} decretos-ley conceden créditos extraordinarios o suplementos de crédito: el gasto no previsto se aprueba norma a norma.`;
  $("vd-proporcion").textContent = texto;
  $("vd-anio").textContent = ultimo ? `En ${ultimo.anio}, ${miles(ultimo.con_creditos)} de ${miles(ultimo.rdl)}.` : "";
  $("vd-cuadros").setAttribute("aria-label", `${S.rdl} decretos-ley, ${S.rdl_con_creditos} con créditos.`);
}

// Tarjeta 5 · ¿Cuánto tarda el Constitucional? (informe.sentencias_tc; la lectura de tribunales.js)
function pintarTribunalesVistazo(I) {
  const S = I && I.sentencias_tc;
  mostrarTarjeta("v-tribunales", "vi-tribunales", !!S && !!S.admisiones);
  if (!S || !S.admisiones) return;
  const sin = S.admisiones - S.admisiones_resueltas, d = S.dias;
  $("vt-idea").textContent = `De los ${miles(S.admisiones)} recursos y cuestiones de inconstitucionalidad admitidos en la legislatura, ${miles(S.admisiones_resueltas)} tienen ya sentencia.`;
  $("vt-admisiones").hidden = false;
  cuadrados("vt-cuadros", S.admisiones, (k) => (k < S.admisiones_resueltas ? "" : "vacia"));
  $("vt-cuadros").setAttribute("aria-label", `${S.admisiones} recursos y cuestiones admitidos: ${S.admisiones_resueltas} con sentencia y ${sin} sin sentencia publicada.`);
  $("vt-con").textContent = `con sentencia (${miles(S.admisiones_resueltas)})`;
  $("vt-sin").textContent = `sin sentencia publicada (${miles(sin)})`;

  const regla = $("vt-regla");
  regla.hidden = !(d && d.n && d.max);
  if (!regla.hidden) {
    const poner = (clave, valor, texto) => {
      $(`vt-tick-${clave}`).style.setProperty("--p", (100 * valor) / d.max);
      $(`vt-${clave}`).style.setProperty("--p", (100 * valor) / d.max);
      $(`vt-${clave}`).textContent = texto;
    };
    poner("min", d.min, `el más rápido: ${plural(d.min, "día", "días")}`);
    poner("mediana", d.mediana, `la mitad, ${plural(d.mediana, "día", "días")} o menos`);
    poner("max", d.max, `el más lento: ${plural(d.max, "día", "días")}`);
    regla.setAttribute("aria-label", `Días entre la admisión y la sentencia: el más rápido, ${d.min}; la mitad, ${d.mediana} o menos; el más lento, ${d.max}.`);
  }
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
