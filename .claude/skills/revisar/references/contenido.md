# Contenido, cifras y textos

La web explica lo que decide el Estado a personas que no leen el BOE. El daño más grave posible no es un
error de código: es afirmar algo falso con apariencia oficial. Estas reglas vienen de `CLAUDE.md` y son
obligatorias.

## Cifras y hechos

- Toda cifra, fecha o efecto publicado sale de una fuente oficial (BOE, Congreso, Senado, Tribunal Constitucional, CGPJ y CENDOJ, Junta Electoral Central, Hacienda/IGAE, Seguridad Social, Interior, Ayuntamiento de Madrid) y se puede
  rastrear hasta el código que la calcula o el texto que la copia. Una cifra escrita a mano en un HTML que no
  sale de los datos → hallazgo: se quedará desfasada (`tests/test_web.py`, «frases desfasadas», ya ha cazado
  varias).
- Comprueba las cifras nuevas del texto contra el JSON que las genera (`web/datos/informe.json`, `datos/…`). Si
  no cuadran → `bloquea`.
- Vocabulario exacto: «concedido», no «gastado»; «convalidado», «derogado», «caducado» según el BOE; «según la
  propia norma» cuando se copia. No interpretar el porqué de una cifra si los datos no lo dicen.
- Sin resumen fiable, «pendiente». Lo generado por IA va marcado como experimental.

## Contra las malinterpretaciones (lista fija, 29/11/2026)

Dos ideas que la web repite (portada y `guia.html`) y que ninguna cifra debe contradecir: **más normas no es
mejor gobierno** (se cuenta lo publicado, no su calidad) y **legislar no es aplicar** (una norma puede necesitar
desarrollo, dinero o que otra administración la ejecute). Cada cifra, gráfico o texto nuevo o cambiado pasa
esta lista; cada punto que falle es un hallazgo `importante` (o `bloquea` si afirma una causa o una valoración):

1. **Dice qué cuenta y qué no significa.** Todo bloque con datos lleva su línea «Lo que este dato no dice»
   (`p.no-dice`) y sus frases dicen la unidad («normas publicadas», «votaciones del Pleno», «correcciones por
   cada 100 normas»).
2. **Nada de «más = mejor» (ni «menos = peor»).** Ni en el texto ni por cómo se ordena o colorea un gráfico:
   orden por volumen o alfabético, no por «resultado»; sin verde/rojo de bueno/malo salvo el sí/no de una
   votación.
3. **Sin rankings ni causas no demostradas.** Nada de «el ministerio que peor…», «gracias a», «por culpa de»,
   «debido a» o juntar dos hechos para que se lean como causa (p. ej. «X, con las Cortes ya disueltas») si la
   fuente no lo dice. «Entrar en vigor» no es «aplicarse»; «convalidar» no es «aprobar una política».
4. **«Sin dato» siempre visible.** Lo que falta se dice («sin votación publicada», «sin dato», «el BOE no la
   consolida»), no se esconde ni se cuenta como cero, y los porcentajes dicen sobre qué total.
5. **La fuente, enlazada.** Cada bloque termina con `p.fuente` y un enlace directo al origen oficial (datos
   abiertos del BOE, del Congreso o del Senado, Hacienda…), con las URL que ya usa `como.html`.

Patrón HTML/CSS de los bloques (`web/estilos.css`, «Bloques en dos capas»): `.esencial` (2–3 frases y como
mucho un gráfico simple), `p.no-dice`, `details.mas-detalle` con todo lo demás y `p.fuente`.

## Avisos

- Cada ficha lleva: «Resumen orientativo, no es asesoramiento jurídico. Consulta el texto oficial.»
- Un gráfico o bloque con datos lleva su «Cómo se calcula» enlazado al apartado del método en `como.html`, y
  lo que no cubre («Limitaciones»).

## Neutralidad y privacidad

- Sin etiquetas políticas sobre normas ni grupos (ni «progresista», «polémica», «recorte»…) y sin adjetivos
  valorativos. Los grupos, por su nombre oficial.
- Votaciones: solo agregadas por grupo o lista; nada de votos individuales, voto telemático por persona ni
  rankings de absentismo.
- Personas concretas (nombramientos, BORME, indultos): solo cifras agregadas.
- Solo se enlaza a fuentes oficiales, no a otras webs.

## Transparencia

- Una novedad visible o una corrección de algo ya publicado se explica en «Cómo se ha hecho» (`como.html`):
  método nuevo, o entrada en «Correcciones» con qué decía y qué dice ahora. Un cambio que corrige un dato
  publicado sin entrada en «Correcciones» → hallazgo.
- `guia.html` al día si cambia qué hay en cada página.

## Lenguaje llano

- Frases cortas, sin jerga jurídica sin explicar; si un término es inevitable, con su ⓘ del glosario
  (`<span data-termino="…">`). Lo que el lector debe hacer o saber, primero.
- Español de España, con comillas «» y fechas «25 de noviembre de 2026».

## Docs del proyecto

- `docs/ESTADO.md` debe seguir corto (lo vivo); lo hecho va a `docs/HISTORIAL.md`. Si el cambio cierra un
  paso, que se refleje ahí y en `docs/BACKLOG.md`.
