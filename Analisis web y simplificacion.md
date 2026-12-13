# Análisis de la web actual y cómo simplificarla (13/12/2026)

Basado en portada, Explorar y una ficha (BOE-A-2026-26111) en local, semana del 7 al 12 de dic, más `Analisis R1 y R2.md`.
Sin comprobar: móvil real, modo oscuro, lector de pantalla. Objetivo de la autora: navegar por las normas con poco esfuerzo cognitivo.

## Fortalezas
- Honestidad del método: «Cómo se calcula», «estimación», «clasificado por reglas, no por IA», aviso legal.
- El recorrido de la norma (aprueba → votación → BOE → vigor → después) es la mejor idea: responde a «¿quién decidió?» sin saber derecho.
- Ficha bien ordenada, de lo general a lo concreto.
- Unidad de lectura clara: una semana, un cuadrado por norma, un color por nivel de afectación.
- Cobertura y neutralidad (tema, ámbito, votación, sin etiquetas políticas); los enlaces antiguos siguen funcionando.

## Debilidades
1. Demasiadas puertas de entrada: portada con 3 destacadas, cuadrados por tema, «¿Quién decidió?», 4 cifras de legislatura y 4 enlaces; Explorar con 5 anclas, 3 vistas de la misma semana y 10 selectores.
2. El mismo dato sale 3-4 veces (982 publicaciones, 18 normas, temas) y con **recuentos distintos** (portada: Impuestos y dinero = 2; Explorar = 3).
3. Lenguaje de dentro: «Gestión interna», «¿Se votó?», tres ejes (Qué hace / Efecto / A quién llega), «Otro tipo».
4. La tira de 4 pasos es casi igual en todas las normas del Gobierno: deja de informar.
5. Titulares opacos («Modifica otra norma», «Se modifica el ámbito territorial de determinada…»).
6. «Después: sin dato» deja un hueco justo donde más interesa.
7. Navegación escondida en «Menú» en escritorio; todos los desplegables se llaman «Detalle y fuente».
8. Páginas largas: Cómo leer ~16 pantallas, Correcciones ~34, Explorar ~5,3 en móvil.
9. Explorar mezcla entender la semana y buscar; el buscador queda al final.
10. Selector de semana con más de 35 opciones sin agrupar; el enlace a una norma abre `datos.html#BOE-…`.

## Usabilidad
| Pregunta | ¿Se responde pronto? |
|---|---|
| ¿Qué ha pasado esta semana que me importe? | Parcial: 3 destacadas, sin motivo |
| ¿Hay algo de mi tema? | Solo con cuadrados o filtros |
| ¿Me afecta a mí? | Estimación general, no por perfil |
| ¿Qué cambia exactamente? | Solo en la ficha, a veces ni ahí |
| ¿Quién lo decidió y por qué? | Muy bien, en la ficha |
| ¿Cómo busco una norma? | Mal: buscador al final |

## Cómo hacerla más sencilla
- **A. Un camino principal: tema → norma → ficha.** Portada con lo destacado, los temas y una caja de búsqueda; la legislatura, en una sola tarjeta.
- **B. Una vista de la semana y una sola cuenta.** Fusionar «Por tema» y «La semana en datos» en una lista agrupada por tema; el resto a una página «La semana en datos».
- **C. Menos filtros visibles:** buscar, tema y «a quién afecta»; el resto en «Más filtros». Una sola etiqueta visible por norma.
- **D. Lenguaje de la persona:** «Gestión interna» → «Trámites de la Administración / No te afecta directamente»; «¿Se votó?» → «¿Quién lo decidió?».
- **E. Fila de una línea:** a quién afecta · qué cambia · cuándo. La tira de 4 pasos solo cuando hay algo fuera de lo normal.
- **F. Ficha en dos niveles:** una frase arriba; el resto en acordeones; ocultar «Después» si no hay dato.
- **G. Barra inferior en móvil:** Esta semana · Temas · Buscar · Legislatura; el resto en «Más».
- **H. Selector de semana agrupado por mes**, con «Hoy».

## Orden propuesto
1. Unificar recuentos (es un fallo). 2. Buscador arriba y filtros plegados (C). 3. Fila de una línea (E) y ficha en dos niveles (F). 4. Navegación (A, G).
Los textos publicados nuevos van con visto bueno de la autora; hay que tocar «Cómo se ha hecho»/«Correcciones» y pasar `versionar.py`.
