/* El BOE en llano — «¿Quién decide qué?» por temas (guia.html#g-decide).
   Los textos son los de docs/borrador-quien-decide.md, contrastados con la Constitución, la Ley 7/1985 de Bases del
   Régimen Local (LBRL) y la Ley de Haciendas Locales. Sin dependencias: pinta en todo elemento con la clase
   «decide-selector»; con data-sin-aviso no repite el aviso (la guía ya lo lleva). */

"use strict";

const DECIDE_LEYENDA = [
  ["Hace la ley", "Regula la materia para todo el país."],
  ["Pone las bases", "Fija lo común para todo el país; las comunidades pueden desarrollarlo con normas propias."],
  ["Desarrolla y gestiona", "Hace sus propias normas dentro de las bases del Estado y presta el servicio."],
  ["La aplica", "Pone en práctica la ley que hace otro."],
  ["Materia suya", "La recoge el artículo 148.1 y la asume su estatuto."],
  ["Depende del estatuto", "No está en las listas de la Constitución: la tiene la comunidad que la asume en su estatuto."],
  ["Dentro de la ley", "Puede actuar, pero en los términos que fijan la Constitución y las leyes."],
  ["Lo de cerca", "Materia o servicio propio del ayuntamiento, en los términos de las leyes del Estado y de su comunidad."],
  ["No le toca", "No está entre sus materias."],
  ["Por otras vías", "No está en su lista, pero legisla usando otras reglas de la Constitución."],
];

// Iconos de trazo (estilo Lucide, licencia ISC), 24x24.
const DECIDE_ICONOS = {
  trabajo: '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>',
  dinero: '<circle cx="12" cy="12" r="9"/><path d="M15 9.5a3 3 0 0 0-3-1.5c-1.7 0-3 1-3 2.2 0 3 6 1.6 6 4.6 0 1.200-1.300 2.200-3 2.200a3.200 3.200 0 0 1-3-1.500M12 6v2M12 16v2"/>',
  vivienda: '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .71-1.53l7-6a2 2 0 0 1 2.58 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  salud: '<path d="M12 21s-8-5.500-8-11a4.500 4.500 0 0 1 8-2.800A4.500 4.500 0 0 1 20 10c0 5.500-8 11-8 11z"/>',
  movilidad: '<path d="M5 17h14M6 17l1.500-8h9L18 17"/><circle cx="8" cy="19" r="1.500"/><circle cx="16" cy="19" r="1.500"/><path d="M9 5h6"/>',
  derechos: '<path d="M12 3v18M7 21h10M5 7h14"/><path d="m5 7-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/>',
  educacion: '<path d="M22 10 12 5 2 10l10 5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
  instituciones: '<path d="M3 22h18"/><path d="M6 18v-7M10 18v-7M14 18v-7M18 18v-7"/><path d="M12 2 20.500 7H3.500z"/>',
};

// Iconos y colores de las tres tarjetas: colores propios (nivel-*), para no repetir los colores de los papeles de «¿Quién elige a quién?».
const DECIDE_NIVELES = [
  { clave: "estado", nombre: "El Estado", rol: "nivel-estado",
    icono: '<path d="M3 22h18"/><path d="M6 18v-7M10 18v-7M14 18v-7M18 18v-7"/><path d="M12 2 20.500 7H3.500z"/>' },
  { clave: "comunidades", nombre: "Las comunidades", rol: "nivel-comunidades",
    icono: '<path d="M14.100 5.550a2 2 0 0 0 1.790 0l3.660-1.830A1 1 0 0 1 21 4.620v12.760a1 1 0 0 1-.55.890l-4.550 2.280a2 2 0 0 1-1.790 0l-4.210-2.100a2 2 0 0 0-1.790 0l-3.660 1.830A1 1 0 0 1 3 19.380V6.620a1 1 0 0 1 .55-.9l4.550-2.270a2 2 0 0 1 1.790 0z"/><path d="M15 5.760v15M9 3.240v15"/>' },
  { clave: "ayuntamientos", nombre: "Los ayuntamientos", rol: "nivel-ayuntamientos",
    icono: '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .71-1.530l7-6a2 2 0 0 1 2.580 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>' },
];

const DECIDE_TEMAS = [
  { id: "trabajo", nombre: "Trabajo y empleo",
    estado: { et: ["Hace la ley"], frase: "Las leyes laborales, y la ley básica y el dinero de la Seguridad Social.", sale: "Constitución, 149.1.7.ª y 17.ª" },
    comunidades: { et: ["La aplica"], frase: "Ponen en práctica las leyes laborales y, según el caso, servicios de la Seguridad Social.", sale: "149.1.7.ª y 17.ª" },
    ayuntamientos: { et: ["No le toca"], frase: "No está entre sus materias propias.", sale: "LBRL, 25.2" } },
  { id: "dinero", nombre: "Impuestos y dinero",
    estado: { et: ["Hace la ley"], frase: "Es el único que crea impuestos por su propio poder, siempre con una ley. También la Hacienda general, la deuda del Estado y la moneda.", sale: "133.1; 149.1.11.ª y 14.ª" },
    comunidades: { et: ["Dentro de la ley"], frase: "Pueden crear impuestos propios según la Constitución y las leyes. La Constitución respeta los derechos históricos de los territorios forales.", sale: "133.2, 156.1 y disposición adicional primera" },
    ayuntamientos: { et: ["Dentro de la ley"], frase: "Deben cobrar el IBI, el de actividades económicas y el de vehículos; el de construcciones y la plusvalía, si lo deciden.", sale: "133.2; Ley de Haciendas Locales, 59" } },
  { id: "vivienda", nombre: "Vivienda y urbanismo",
    estado: { et: ["Por otras vías"], frase: "La vivienda no está en su lista. Cuando legisla sobre ella, usa otras reglas de la Constitución.", sale: "149.1.13.ª, 8.ª y 1.ª",
      vias: { titulo: "¿Qué vías?",
        lista: [["La economía general", "las bases y la coordinación de la planificación general de la actividad económica (149.1.13.ª)."],
                ["El derecho civil", "la legislación civil (149.1.8.ª)."],
                ["La igualdad en los derechos", "las condiciones básicas que garantizan que todos sean iguales en derechos y deberes (149.1.1.ª)."]],
        nota: "Son las que más usan las normas estatales sobre vivienda recogidas en esta web, según lo que dice cada una en su título competencial." } },
    comunidades: { et: ["Materia suya"], frase: "Ordenación del territorio, urbanismo y vivienda.", sale: "148.1.3.ª" },
    ayuntamientos: { et: ["Lo de cerca"], frase: "Planes urbanísticos y su control, vivienda protegida y rehabilitación de edificios.", sale: "LBRL, 25.2.a" } },
  { id: "salud", nombre: "Salud, consumo y animales",
    estado: { et: ["Pone las bases"], frase: "Lo común de la sanidad, la sanidad exterior y los medicamentos.", sale: "149.1.16.ª" },
    comunidades: { et: ["Desarrolla y gestiona", "Depende del estatuto"], frase: "La sanidad, dentro de esas bases. El consumo y los animales, según lo que asuma cada estatuto.", sale: "148.1.21.ª; 149.3" },
    ayuntamientos: { et: ["Lo de cerca"], frase: "Salubridad pública, mercados y cementerios.", sale: "LBRL, 25.2.i, j y k" } },
  { id: "movilidad", nombre: "Movilidad, energía y medio ambiente",
    estado: { et: ["Hace la ley", "Pone las bases"], frase: "Transporte, agua y electricidad que pasan por más de una comunidad, y el tráfico. Las bases del medio ambiente, la minería y la energía.", sale: "149.1.21.ª, 22.ª, 23.ª y 25.ª" },
    comunidades: { et: ["Materia suya", "Desarrolla y gestiona"], frase: "Trenes y carreteras dentro de la comunidad, y montes. Gestionan la protección del medio ambiente y pueden poner normas más protectoras.", sale: "148.1.5.ª, 8.ª y 9.ª; 149.1.23.ª" },
    ayuntamientos: { et: ["Lo de cerca"], frase: "Tráfico y transporte urbano, aparcamiento, parques, residuos, ruido, agua y energía local.", sale: "LBRL, 25.2.b, c, g y p" } },
  { id: "derechos", nombre: "Derechos e igualdad",
    estado: { et: ["Hace la ley"], frase: "La igualdad básica de todos en derechos y deberes, la nacionalidad, la extranjería y el asilo, y la ley penal. Los derechos fundamentales, por ley orgánica.", sale: "149.1.1.ª, 2.ª y 6.ª; 81" },
    comunidades: { et: ["Materia suya"], frase: "Asistencia social.", sale: "148.1.20.ª" },
    ayuntamientos: { et: ["Lo de cerca"], frase: "Atención inmediata a personas en riesgo de exclusión, igualdad entre mujeres y hombres, lucha contra la violencia de género y accesibilidad.", sale: "LBRL, 25.2.e, o y q" } },
  { id: "educacion", nombre: "Educación, cultura y ciencia",
    estado: { et: ["Pone las bases"], frase: "Los títulos y las normas básicas de la educación. Coordina la investigación y protege el patrimonio frente a la exportación y el expolio.", sale: "149.1.15.ª, 28.ª y 30.ª" },
    comunidades: { et: ["Depende del estatuto", "Materia suya"], frase: "La educación, si su estatuto la asume. Cultura, investigación, su lengua propia y su patrimonio.", sale: "149.3; 148.1.15.ª a 17.ª" },
    ayuntamientos: { et: ["Lo de cerca"], frase: "Vigilan la escolaridad obligatoria, ceden solares para colegios y conservan los colegios públicos. También cultura y deporte.", sale: "LBRL, 25.2.l, m y n" } },
  { id: "instituciones", nombre: "Instituciones, ayudas e internacional",
    estado: { et: ["Hace la ley"], frase: "Relaciones internacionales, defensa, Administración de Justicia y seguridad pública. Las bases de cómo funcionan todas las administraciones.", sale: "149.1.3.ª, 4.ª, 5.ª, 18.ª y 29.ª" },
    comunidades: { et: ["Materia suya"], frase: "Sus propias instituciones. Policía propia, si su estatuto la prevé, y coordinación de las policías locales.", sale: "148.1.1.ª y 22.ª; 149.1.29.ª" },
    ayuntamientos: { et: ["Lo de cerca"], frase: "Policía local, protección civil y prevención y extinción de incendios.", sale: "LBRL, 25.2.f" },
    nota: "Las ayudas no son una materia: cada norma de ayudas dice con qué competencia se dicta." },
];

const DECIDE_SVG = "http://www.w3.org/2000/svg";

function decideEl(etiqueta, clase, texto) {
  const e = document.createElement(etiqueta);
  if (clase) e.className = clase;
  if (texto !== undefined) e.textContent = texto;
  return e;
}

function decideIcono(trazos, clase) {
  const s = document.createElementNS(DECIDE_SVG, "svg");
  s.setAttribute("viewBox", "0 0 24 24");
  s.setAttribute("fill", "none");
  s.setAttribute("stroke", "currentColor");
  s.setAttribute("stroke-width", "1.75");
  s.setAttribute("stroke-linecap", "round");
  s.setAttribute("stroke-linejoin", "round");
  s.setAttribute("aria-hidden", "true");
  s.setAttribute("class", clase);
  // Los trazos son constantes de este archivo (no vienen de datos externos).
  const plantilla = document.createElementNS(DECIDE_SVG, "svg");
  plantilla.innerHTML = trazos;
  s.append(...Array.from(plantilla.childNodes));
  return s;
}

function decidePintar(caja) {
  const sinAviso = caja.hasAttribute("data-sin-aviso");
  const botones = decideEl("div", "decide-temas");
  botones.setAttribute("role", "group");
  botones.setAttribute("aria-label", "Tema");
  const tarjetas = decideEl("div", "decide-tarjetas");
  tarjetas.setAttribute("aria-live", "polite");
  const nota = decideEl("p", "nota decide-nota-tema");

  // En móvil los temas van en una tira deslizable: centra el elegido moviendo solo la tira, no la página.
  function centrar(b, behavior = "auto") {
    if (botones.scrollWidth > botones.clientWidth)
      botones.scrollTo({ left: botones.scrollLeft + b.getBoundingClientRect().left - botones.getBoundingClientRect().left
        - (botones.clientWidth - b.offsetWidth) / 2, behavior });
  }

  function mostrar(tema) {
    botones.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.tema === tema.id)));
    const cuerpo = [];
    DECIDE_NIVELES.forEach((nivel) => {
      const d = tema[nivel.clave];
      const t = decideEl("article", `vistazo-paso decide-tarjeta ${nivel.rol}`);
      t.append(decideIcono(nivel.icono, "vistazo-icono"), decideEl("h3", "vistazo-palabra", nivel.nombre));
      const chips = decideEl("p", "decide-chips");
      d.et.forEach((e) => chips.append(decideEl("span", "etiqueta decide-chip", e)));
      t.append(chips, decideEl("p", "vistazo-linea decide-frase", d.frase));
      if (d.vias) {
        const det = decideEl("details", "decide-vias");
        det.append(decideEl("summary", "", d.vias.titulo));
        const ul = decideEl("ul", "decide-vias-lista");
        d.vias.lista.forEach(([a, b]) => {
          const li = decideEl("li");
          li.append(decideEl("strong", "", `${a}: `), document.createTextNode(b));
          ul.append(li);
        });
        det.append(ul, decideEl("p", "nota", d.vias.nota));
        t.append(det);
      }
      t.append(decideEl("p", "nota decide-sale", `De dónde sale: ${d.sale}`));
      cuerpo.push(t);
    });
    tarjetas.replaceChildren(...cuerpo);
    nota.textContent = tema.nota || "";
    nota.hidden = !tema.nota;
    tarjetas.setAttribute("aria-label", `Quién decide qué: ${tema.nombre}`);
  }

  DECIDE_TEMAS.forEach((tema) => {
    const b = decideEl("button", "decide-tema", "");
    b.type = "button";
    b.dataset.tema = tema.id;
    b.setAttribute("aria-pressed", "false");
    b.append(decideIcono(DECIDE_ICONOS[tema.id], "decide-tema-icono"), decideEl("span", "", tema.nombre));
    b.addEventListener("click", () => {
      mostrar(tema);
      centrar(b, "smooth");
    });
    botones.append(b);
  });

  const leyenda = decideEl("details", "mas-detalle decide-leyenda");
  leyenda.append(decideEl("summary", "", "Qué quiere decir cada etiqueta"));
  const desplazable = decideEl("div", "desplazable");
  const tabla = decideEl("table", "tabla-legislatura decide-tabla-leyenda");
  tabla.append(decideEl("caption", "", "Vocabulario fijo de etiquetas"));
  const cab = decideEl("thead");
  const fc = decideEl("tr");
  ["Etiqueta", "Qué quiere decir"].forEach((t) => { const th = decideEl("th", "", t); th.scope = "col"; fc.append(th); });
  cab.append(fc);
  const cu = decideEl("tbody");
  DECIDE_LEYENDA.forEach(([a, b]) => {
    const f = decideEl("tr");
    const th = decideEl("th", "", a);
    th.scope = "row";
    f.append(th, decideEl("td", "", b));
    cu.append(f);
  });
  tabla.append(cab, cu);
  desplazable.append(tabla);
  leyenda.append(desplazable, decideEl("p", "nota", "Las etiquetas resumen artículos con matices; lo que vale es su texto."));

  const hijos = [botones, tarjetas, nota, leyenda,
    decideEl("p", "vistazo-nota decide-choque", "Si el Estado y una comunidad chocan, decide el Tribunal Constitucional.")];
  if (!sinAviso) hijos.push(decideEl("p", "aviso", "Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial."));
  caja.replaceChildren(...hijos);
  mostrar(DECIDE_TEMAS.find((t) => t.id === "salud"));
  requestAnimationFrame(() => centrar(botones.querySelector('[aria-pressed="true"]')));
}

document.querySelectorAll(".decide-selector").forEach(decidePintar);
