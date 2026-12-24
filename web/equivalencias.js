/* El BOE en llano — equivalencias del buscador de la portada: palabras corrientes → cómo lo escribe el BOE.
   Lista escrita y revisada a mano, sin IA. Para cambiarla:
   - `dice`: palabras o frases completas que escribe la gente, SIN «de, la, por…» (se ignoran al comparar). Basta una de las dos
     formas, singular o plural: portada.js las iguala.
   - `boe`: expresiones que salen de verdad en los titulares. Se buscan seguidas y desde el inicio de palabra
     («arrendamiento» encuentra «arrendamientos»; «desempleo» no encuentra nada dentro de otra palabra).
   - Van en un solo sentido y no se encadenan. Si coinciden una frase y una palabra suya, vale solo la frase.
   - Antes de añadir una, leer los titulares que trae: si alguno no viene a cuento, afinar la frase o no ponerla.
   Descartadas por traer ruido: luz → energía eléctrica (retribución a productores), gasolina → carburantes
   (biocarburantes), lanzamiento (relanzamiento), retribución (gas y electricidad), festivos → días inhábiles
   (no es lo mismo), ayudas → subvenciones (casi todas a entidades), colegios → centros docentes (militares y de la
   policía), oposiciones → oferta de empleo público (sentencias), incremento (de plazas, de oferta de vivienda),
   fp → «formación profesional» a secas (nombre del Ministerio). */

"use strict";

const EQUIVALENCIAS = [
  // Trabajo y pensiones
  { dice: ["subida"], boe: ["revalorización"] },
  { dice: ["subida sueldo", "subida sueldo funcionarios", "subida salario funcionarios", "subida salarial funcionarios"],
    boe: ["incremento retributivo", "retribuciones del personal al servicio del sector público", "medidas urgentes en materia de retribuciones"] },
  { dice: ["subida salario", "subida salarial"],
    boe: ["salario mínimo interprofesional", "incremento retributivo", "retribuciones del personal al servicio del sector público", "medidas urgentes en materia de retribuciones"] },
  { dice: ["smi", "sueldo mínimo", "subida smi", "subida sueldo mínimo", "subida salario mínimo"], boe: ["salario mínimo interprofesional"] },
  { dice: ["sueldo", "sueldo funcionarios", "salario funcionarios"],
    boe: ["retribuciones del personal", "retribuciones en el ámbito del sector público"] },
  { dice: ["paro"], boe: ["desempleo"] },
  { dice: ["subsidio paro", "subsidio desempleo"], boe: ["nivel asistencial de la protección por desempleo"] },
  { dice: ["paternidad", "maternidad", "baja paternidad", "baja maternidad"], boe: ["nacimiento y cuidado"] },
  { dice: ["baja médica", "baja laboral"], boe: ["incapacidad temporal"] },
  { dice: ["festivos", "días festivos"], boe: ["fiestas laborales"] },
  { dice: ["oposiciones"], boe: ["procesos selectivos"] },
  // Vivienda
  { dice: ["alquiler"],
    boe: ["arrendamiento de vivienda", "arrendamiento de habitaciones", "fianzas de arrendamiento", "arrendamientos"] },
  { dice: ["desahucio"], boe: ["suspensión de lanzamientos"] },
  { dice: ["piso turístico"], boe: ["viviendas de uso turístico", "uso turístico de viviendas"] },
  // Impuestos
  { dice: ["iva"], boe: ["impuesto sobre el valor añadido"] },
  { dice: ["irpf"], boe: ["impuesto sobre la renta de las personas físicas"] },
  { dice: ["herencia"], boe: ["impuesto sobre sucesiones"] },
  // Sanidad, educación, tráfico y extranjería
  { dice: ["medicinas"], boe: ["medicamentos"] },
  { dice: ["selectividad"], boe: ["acceso a la universidad"] },
  { dice: ["fp"], boe: ["sistema de formación profesional", "formación profesional de grado"] },
  { dice: ["coche eléctrico"], boe: ["vehículos eléctricos", "movilidad eléctrica"] },
  { dice: ["carnet conducir", "carné conducir", "carnés conducir", "permiso conducir"], boe: ["permiso de conducción", "permisos de conducción", "permiso o licencia de conducción"] },
  { dice: ["inmigrantes"], boe: ["inmigración", "extranjería"] },
];
