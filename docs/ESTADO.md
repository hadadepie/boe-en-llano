# Estado del proyecto — El BOE en llano

Última actualización: 07/12/2026. Resumen corto para retomar el trabajo (personas o sesiones nuevas de Claude). Llega
entero al arrancar solo si no pasa de ~6.000 caracteres: aquí, solo lo vivo. El resto, buscando por encabezado
(`grep -n '^#' docs/…`): `docs/REFERENCIA.md` (web, seguridad, datos, repositorio, cadena de datos, decisiones,
rarezas de las fuentes), `docs/HISTORIAL.md` (lo hecho y las correcciones) y `docs/BACKLOG.md` (propuestas; largo).

## Cuidado

- Con `.env` presente, `boe.resumir` usa Ollama: lanzar con `BOE_IA_PROVEEDOR=ninguno`.
- Tras una descarga grande, además de `guardar --textos`, `clasificar`, `resumir` y `exportar`, pasar
  `boe.congreso --desde …`, `boe.tramitacion` y `boe.legislatura --rehacer`.
- La vista previa local escucha en el puerto 8000 aunque la herramienta diga otro.
- **Dos sesiones en la misma carpeta**: al commit, solo los archivos propios por ruta (nunca `git add -A` ni carpetas
  que toque la otra); un archivo que editan las dos no se puede repartir. Nada de commits con pruebas fallando. Antes
  de cada commit, `git diff --cached --stat`; antes de cada subida, `git log origin/main..main` (incidente del
  29/11/2026 en HISTORIAL).
- Cada subida a GitHub, con el visto bueno de la autora. La Action guarda datos en `main` cada domingo: antes de subir,
  `git fetch` y, si hay commits suyos, `git pull --rebase`.
- No saltarse bloqueos: congreso.es (403) e infoelectoral (Cloudflare); ver REFERENCIA, «Rarezas».
- Al acabar una tarea, actualizar aquí solo lo vivo y llevar lo hecho a HISTORIAL.

## Dónde está todo

- `main` con el paso 4 en local (cc55b2c9), sin subir. Pages va por los pasos 1 a 3. El push no publica: hay que lanzar la Action.
- 436 pruebas (419 pasan; 17 se saltan sin Node y corren en la Action).
- La web tiene 8 páginas: Portada, Explorar, La legislatura, El dinero público, Los tribunales, Con umbral fijo, Cómo
  leer el BOE en llano y Cómo se ha hecho (en el pie). Detalle en REFERENCIA, «Qué hay en la web».
- Aparte, en local y sin publicar: `censo_madrid/` (censo electoral frente a padrón; primer cruce, generales 2023) y
  `alerta/` (prueba de concepto; lo publicable ya está en «Con umbral fijo»). Pendiente: qué hacer con la propuesta
  externa (`CONTEXTO.md`, opciones 1 a 3).

## Siguientes pasos (en este orden)

1. **Web más sencilla sin perder el detalle** (4 fases; ideas fijas: «Más normas no es mejor gobierno» y «Legislar no
   es aplicar»).
   - Fase 1 hecha (29/11/2026). Falta: que la autora revise las frases de «lo esencial» y «lo que no dice» de `legislatura.html` y `dinero.html` (las de `tribunales.html`, aprobadas el 06/12/2026).
   - Fase 2 hecha (05/12/2026): «¿A quién obliga y quién la aplica?» en la ficha y el explicador «¿Quién decide qué?»
     (`guia.html#g-decide`, backlog 2.5). **Falta que la autora revise el explicador** (escrito a mano desde la
     Constitución, la Ley de Bases del Régimen Local y la de Haciendas Locales).
   - Infografías: maqueta `vistazo.html` con 6 tarjetas y selector por temas de «¿Quién decide qué?» (06/12/2026). Textos de las tarjetas aprobados por la autora (06/12/2026). Falta decidir si «En un vistazo» entra en el menú y si se quita el `noindex` de `vistazo.html` (ahora la enlaza la portada). Guía reordenada con «Cómo funciona» arriba. dinero.html y tribunales.html con «lo esencial» (06/12/2026). Miniaturas en la portada hechas (07/12/2026). Pruebas: 362 pasan, 17 se saltan.
   - Fase 3 «Lo que la norma encarga» (antes «¿Se ha desarrollado?»): pasos 1 a 3 publicados (07/12/2026). Paso 4 hecho
     en local (cc55b2c9), **sin subir**: apartado en `legislatura.html`, textos aprobados por la autora. Cifras de
     `boe/exportar.py` (normas hasta 25/11/2026): 110 analizadas; 24 con plazo; 66 encargos; 39 con fecha de plazo máximo;
     20 pasados, en 9 normas; 49 habilitaciones. Sin veredictos de cumplido/incumplido.
     Corrección (07/12): de los 74 aceptados, 41 tienen fecha y 20 plazos máximos han pasado (no «40 de 79» ni «21»).
     Método en `como.html#encargos-metodo` (texto aprobado el 07/12).
     **Pendiente de la autora** (opcional a-c): (a) aclarar «sin contar los derogados» (hay 14 entre las 110); (b)
     renombrar «Con fecha calculada» (solo cuenta plazos máximos); (c) marcar los RDL pendientes de votación; (d) subir y
     lanzar la Action. Al repasar encargos nuevos, actualizar a mano «analizadas» en `datos/encargos_revisados.json`.
   - Fase 4: la aplicación real (paso 3 y Comunidad de Madrid, backlog 3.1).
2. **Aparcado (26/11/2026): todo lo que necesita congreso.es** (backlog 2.7). Cuando responda: votaciones de las 2
   reformas de la Constitución (`boe.votaciones_leyes`, `exportar`, y `git revert 33ec6a8` para recuperar los textos)
   y regenerar `boe.legislatura` (faltan los RDL 42–45/2026).
3. **Presupuestado frente a gastado** (backlog 3.9, va en `dinero.html`): `boe/ejecucion.py` con los cierres de la
   IGAE (hoja `GTOS 008`) y los PDF de la Seguridad Social; antes, aclarar por qué el inicial de 2023 de la Seguridad
   Social no cuadra con Hacienda (~4.960 M€, parecen transferencias internas).
4. **Comparar con la XIV legislatura**: el mismo `boe.informe` sobre 2019–2023. Sin empezar; antes, llamada de prueba
   a los sumarios de 2020 y medir cuánto ocupa la descarga.
5. Después: «leyes escoba» (backlog 2.6), iniciativas que nacen en el Senado (2.7) y acortar la ventana de las no
   consolidadas en la Action.

## Pendientes del backlog (índice)

| Prioridad | Qué | Sección |
|---|---|---|
| 5 🔄 | Dinero público: subvenciones, presupuestado frente a gastado | 3.2, 3.9 |
| 6 / 8 | Explicador «¿Quién decide qué?»; competencias y conflictos | 2.5, 3.4 |
| 9 | Qué hace el Congreso, fase B (de dónde vienen las leyes) | 2.2 |
| 10–14 | Promesas frente a hechos, empleo público, convenios, directivas y consultas, Comunidad de Madrid | 3.1, 3.3, 3.5–3.8 |
| 15 🔄 | El Senado: iniciativas que nacen allí y reformas de la Constitución | 2.7 |
| — | Mejoras cortas de la web y revisión externa | 1, 1c |
