# El BOE en llano — instrucciones del proyecto

Web que descarga lo publicado en el BOE, lo clasifica y lo explica en lenguaje
sencillo, para entender qué decide el Estado y por qué. **Al empezar, `docs/ESTADO.md` es lo único que hay que conocer** (corto: dónde
está todo, siguientes pasos, cuidado; en sesiones con los automatismos locales llega inyectado, sin leerlo otra vez). El resto, solo cuando la tarea lo pida y por secciones (buscar el encabezado,
no leer entero): `docs/REFERENCIA.md` (web, datos, cadena, decisiones, rarezas de las fuentes), `docs/HISTORIAL.md`
(lo hecho, correcciones) y `docs/BACKLOG.md` (propuestas; muy largo).

## Reglas de contenido (obligatorias)
- Basarse SOLO en fuentes oficiales (BOE, Congreso, Senado, Tribunal Constitucional en
  tribunalconstitucional.es, CGPJ y CENDOJ en poderjudicial.es, Junta Electoral Central en
  juntaelectoralcentral.es, Ministerio del Interior en infoelectoral.interior.gob.es, Ayuntamiento de Madrid en
  datos.madrid.es, Hacienda/IGAE, Seguridad Social). Nunca inventar cifras, fechas
  ni efectos. Sin resumen fiable, la ficha queda «pendiente».
- Cada ficha lleva el aviso: «Resumen orientativo, no es asesoramiento jurídico.
  Consulta el texto oficial.» Lo generado por IA va marcado como experimental.
- El modelo de IA es intercambiable (Ollama local o API por variable de entorno) y
  el proyecto funciona sin ninguno.
- Votaciones: solo cifras agregadas (grupo, lista electoral); nada de votos
  individuales ni rankings de absentismo. Neutralidad: sin etiquetas políticas.
- Transparencia: cada novedad o corrección se explica en «Cómo se ha hecho» /
  «Correcciones» de la web.

## Requisitos técnicos
- Open source y gratuito. Python para los datos; HTML/CSS/JS estático (Chart.js).
- `datos/crudo/` fuera de Git; se versionan los datos extraídos en `datos/`.
- No descargar dos veces lo guardado; pausas de 1 s entre peticiones.
- README en español. Al cambiar un `.js` de `web/` o `web/estilos.css`, pasar
  `python herramientas/versionar.py`: pone en los HTML el `?v=` según el contenido de cada archivo
  (caché del navegador). `tests/test_web.py` falla si se olvida.

## Forma de trabajar
- Antes de una funcionalidad nueva: investigar si existe algo parecido y explorar
  la fuente real (llamada de prueba) antes de programar.
- Pasos pequeños: ejecutar, enseñar el resultado real, pruebas (pytest) y commit claro.
- Salida corta: mientras se itera, solo el test afectado (`pytest -q --tb=short tests/test_x.py`); la suite
  entera (`pytest -q --tb=short`) antes del commit. Logs y descargas largas, resumidos o filtrados a los errores.
- Si los datos no son como se esperaba, avisar en lugar de suponer.
- No lanzar procesos pesados en el portátil (p. ej. IA local sobre muchas normas)
  sin avisar; con `.env` presente, usar `BOE_IA_PROVEEDOR=ninguno` si no se quiere IA.

## Comunicación
- Siempre en español. La usuaria programa: informes breves (qué se ha hecho,
  resultado real, sorpresas), sin modo aprendizaje ni huecos TODO.
- Autor de los commits: `JZR <jzr@example.com>`.
