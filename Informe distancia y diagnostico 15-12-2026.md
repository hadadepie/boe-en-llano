# Informe de distancia del proyecto — 15/12/2026

Revisión pedida por la autora: ¿el proyecto es demasiado grande?, ¿hay demasiados cabos sueltos?, ¿se ha salido de la
neutralidad o de los orígenes? Hecha con lectura y búsqueda de texto (agentes `explorador` e `investigador-fuentes`),
la portada comprobada en el navegador y la síntesis contrastada con el asesor. No es una auditoría completa.

## Conclusión

El proyecto es grande y se ha ensanchado; no hay señales de pérdida de neutralidad; **la promesa original está a medias**.

## 1. Origen frente a alcance actual

- Idea inicial (primer commit 22/11/2026): descargar el BOE, clasificarlo y explicar cada norma en llano
  (`descargar → guardar → clasificar → resumir → exportar`). README: «lo explica en lenguaje sencillo».
- Hoy: 39 módulos en `boe/` (9.928 líneas), 10 páginas HTML, ~5.400 líneas de JS/CSS, 6.850 de pruebas, 498 tests.
  Del núcleo original son 8 módulos y las páginas de portada, vistazo y datos; el resto son ampliaciones (Congreso, Senado,
  votaciones, tribunales y TC, CGPJ y renovaciones, dinero, glosario, grafo). Casi todo en unas 3 semanas.
- Con la 2.8 («el enjambre de actores», 14/12) el proyecto pasa de «qué decide el Estado» a «cómo funcionan las
  instituciones». Decisión de la autora, pero conviene que sea consciente.

### Hallazgo principal: lo entregado frente a lo prometido
- Las 3.892 fichas están en «pendiente»: ninguna tiene resumen (ni IA ni reglas). `web/como.html:211` lo reconoce; el README
  y la portada no.
- 3.307 de 3.892 (85 %) sí tienen `titulo_llano` reescrito por reglas (distinto del título oficial), además de la clasificación
  por tema y por a quién afecta.
- Lo que se entrega hoy es **clasificación y titular en llano, sin resumen**.

## 2. Cabos sueltos

- 20 entradas sin versionar en la raíz (~72 MB, casi todo `exploracion_tribunales/`, 64 MB).
- 8–10 ítems «sin comprobar / sin confirmar» en ESTADO (móvil real de T9 y glosario; quién formaliza al Defensor y al
  presidente del Tribunal de Cuentas; etc.).
- `docs/BACKLOG.md`: 1.320 líneas, ~45 propuestas; recuentos por palabras clave, solo orden de magnitud.
- `congreso.es` en 403 desde el 26/11 (cuelgan 5–6 módulos); infoelectoral tras Cloudflare.
- Nada de lo nuevo se ha enseñado a nadie (ESTADO: «no hay evidencia de que estos diagramas ayuden»).

## 3. Neutralidad

Bien: sin votos individuales ni rankings (`guia.html:398` lo dice), sin etiquetas políticas, «Quién elige» descriptivo
(3/5, mandatos, artículos), sin lenguaje de bloqueo o renovación atrasada.

A revisar:
- `web/dinero.js:18` «lo que considera un incumplimiento del deber de presentar los Presupuestos…»: está atribuido al Senado;
  citar la fuente en la misma frase.
- Cifras sin enlace en la misma línea: `como.html:130`, `guia.html:225`, `guia.html:419` (puede haber enlace en otra parte).
- Alertas de renovaciones (T10): el riesgo es de enfoque (selección editorial), no de redacción.
- `como.html:151`: tabla hecha a mano, verificada por una sola persona.

## 4. La web

- Portada (comprobada en ejecución): el titular es «18 normas esta semana, de ellas 2 solo de una comunidad…». El fallo que
  dijo el agente (h1 solo «El BOE en llano») era falso; lo que sí se mantiene es que nada explica para qué sirve el sitio.
- Jerga sin explicar: «convalidación» (`como.html:95`, `legislatura.html:202`), «derogado» (`index.html:150`), «3/5»
  (`tribunales.html:110`). Solo 7 marcas `data-termino`, ninguna en portada ni guía.
- Duplicidades: guía (30 secciones) y «Cómo se ha hecho» repiten método; la portada enlaza 3 veces a «Cómo se calcula»;
  «Con umbral fijo» es un título opaco.
- Contexto: desde las fichas hay 1 enlace a la guía y 2 desde la portada. Faltan `sitemap.xml`, `robots.txt` y `canonical`
  (según el diagnóstico interno).
- Peso: `datos.json` 1,9 MB; `web/datos/` 37 MB. Sin comprobar qué carga la portada en el móvil.
- Accesibilidad: `lang` y `viewport` en las 10 páginas; las 48 imágenes (solo en tribunales) con `alt`. Contraste sin comprobar.
- Aviso y «experimental»: aparecen en la ficha (`app.js:1878`, `:992`, `:1012`) y en «Los tribunales». Que falten en
  `dinero` o `legislatura` no incumple la regla (es por ficha); queda por comprobar que no falten en el buscador ni en la tira de pasos.
- Dominios: casi todo oficial; `hadadepie.github.io` es el propio repositorio de la autora. Analítica: GoatCounter.
  Sin CDN cargado; Chart.js local con `integrity`.
- Correcciones al día (14 y 15/12).

## 5. Recomendaciones del estado del arte

1. Pocas funciones; cada una con quién la mantenga («each additional project and feature adds long term maintenance
   costs», mySociety). VERIFICADA: https://www.mysociety.org/2023/07/04/learning-from-the-way-people-use-theyworkforyou/
2. Contexto en la propia página, no en una guía aparte (misma fuente). VERIFICADA.
3. Alertas/avisos antes que explicaciones (TheyWorkForYou: ~400.000 correos de alerta al mes; misma fuente, VERIFICADA).
   Mi BOE ~560.000 suscriptores: cifra de la Carta de Servicios 2024-2027, no reabierta.
4. Preparar el relevo: README de la cadena de datos y CSV. NosDéputés.fr avisó en 2022 de que no podía seguir.
   VERIFICADA: https://next.ink/brief-article/xvi%e1%b5%89-legislature-sur-nosdeputes-fr-regards-citoyens-lance-un-appel-pour-reprendre-la-plateforme/
5. Fuentes que cambian sin avisar (guardar lo crudo, pruebas de formato, versión mínima). SOLO RESUMEN DE BUSCADOR:
   https://discontinued-civictech.github.io/files/abstracts/10_RainerRehak_DiscontinuedCivicTech.pdf
- Sin críticas de neutralidad encontradas a TheyWorkForYou, GovTrack ni Abgeordnetenwatch (no prueba que no existan).
  Sin comprobar: Civio, Newtral, Maldita, informe NDI, Civic Tech Graveyard.

## 6. Qué haría

1. **Decidir la promesa antes que la 2.8**: (a) ajustar README y portada a «clasificación y titular en llano», o (b) invertir
   en resúmenes con IA marcada como experimental (caro: no lanzar Ollama sobre miles de normas sin avisar).
2. Congelar alcance unas semanas: nada nuevo de 2.8, T2 ni maquetas.
3. Decidir por área (núcleo BOE, legislatura, tribunales, dinero, renovaciones, grafo): mantener, pausar o recortar.
4. Enseñar lo que ya existe a 2–3 personas antes de construir más.
5. Cerrar los cuatro puntos de neutralidad y comprobar el móvil real y el aviso en el buscador/tira de pasos.

## Límites de este análisis

Lectura con búsqueda de texto; el JS genera buena parte de lo visible (el caso de la portada lo demuestra), así que un análisis
más hondo exige leer las páginas renderizadas, una por llamada. No se miró qué páginas usa la gente.
