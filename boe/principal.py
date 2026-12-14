"""Ejecuta toda la cadena: descargar → guardar → clasificar → resumir → exportar.

Uso:
    python -m boe.principal                     # últimos 7 días (incluido hoy)
    python -m boe.principal --dias 30
    python -m boe.principal --desde 2026-11-01 --hasta 2026-11-21

Es lo que ejecuta la GitHub Action cada mañana. Los días ya procesados y las
fichas ya verificadas no se repiten, así que se puede lanzar tantas veces como
se quiera.
"""

import argparse
from datetime import date, timedelta

from boe import citadas, clasificar, congreso, consolidada, decretos_ley, etiquetas, exportar, guardar, ia, legislatura, renovaciones_detectar, resumir, senado, sentencias_tc, tramitacion, versiones, votaciones_leyes


def ejecutar(desde, hasta):
    print(f"1/6 Descargando y guardando del {desde} al {hasta}…")
    estados = guardar.procesar_rango(desde, hasta)

    # La clasificación es siempre por reglas (transparente y probada); la IA, si
    # está configurada, solo se usa para las fichas. Para clasificar con IA:
    # python -m boe.clasificar --ia
    print("2/6 Clasificando… (reglas)")
    clasificar.clasificar_carpeta()
    etiquetas.etiquetar_carpeta()  # «De un vistazo»: etiquetas por reglas (necesita `competencias`, de boe.guardar)

    cliente = ia.cliente_desde_entorno()

    print("3/6 Generando fichas…" + ("" if cliente else " (sin IA: quedan pendientes)"))
    normas = resumir.resumir_carpeta(cliente_ia=cliente, texto_de=guardar.texto_de_norma)

    print("4/6 Buscando las votaciones del Congreso…")
    pasos_congreso = [
        ("congreso", lambda: congreso.procesar(desde=desde - timedelta(days=60))),
        ("tramitacion", tramitacion.procesar),
        ("legislatura", legislatura.procesar),  # índices ya guardados: solo consulta los días nuevos
        ("senado", senado.procesar),  # qué hizo el Senado con cada ley: la lista y las fichas sin terminar
        ("votaciones_leyes", votaciones_leyes.procesar),  # votación final de cada ley: solo las leyes nuevas
        ("decretos_ley", decretos_ley.procesar),  # tema y tamaño de cada decreto-ley: solo los que falten
    ]
    for nombre, paso in pasos_congreso:
        try:
            paso()
        except Exception as error:  # fuente aparte: si falla un módulo, los demás siguen y la web se publica igual
            print(f"  No se pudieron consultar las votaciones del Congreso, módulo {nombre} ({error.__class__.__name__}: {error}).")

    print("5/6 Actualizando la vida de las normas y sus cambios (legislación consolidada)…")
    try:
        # Las recientes y, por turnos, las antiguas que ya tienen vida (las demás, por tandas a mano: ver boe.consolidada).
        reciente = (hasta - timedelta(days=consolidada.DIAS_SEMANAL)).isoformat()
        consolidada.procesar(desde=reciente, con_vida=True)
        versiones.procesar(desde=reciente)  # el antes y el después, solo de lo reciente
        versiones.procesar_recibidos(desde=reciente)
        sentencias_tc.procesar()  # sentencias del Constitucional de los sumarios de la semana (sección T)
        citadas.procesar()  # título de las normas anteriores que más cambió la legislatura: solo las nuevas
    except Exception as error:  # fuente aparte: si falla, la web se publica igual
        print(f"  No se pudo consultar la legislación consolidada ({error.__class__.__name__}: {error}).")

    try:  # aviso interno (T10): títulos de los sumarios ya guardados, sin peticiones; no publica nada
        renovaciones_detectar.procesar(desde, hasta)
    except Exception as error:  # si falla, la web se publica igual
        print(f"  No se pudieron buscar renovaciones nuevas ({error.__class__.__name__}: {error}).")

    print("6/6 Exportando la web…")
    exportar.main()

    nuevos = sum(1 for e in estados.values() if e == "hecho")
    verificadas = sum(1 for n in normas if n["ficha"]["estado"] == "ok")
    print(f"\nHecho: {nuevos} días nuevos · {len(normas)} normas · {verificadas} fichas verificadas.")
    return estados


def main():
    parser = argparse.ArgumentParser(description="Actualiza todos los datos y la web.")
    parser.add_argument("--dias", type=int, default=7, help="cuántos días hacia atrás revisar (por defecto 7)")
    parser.add_argument("--desde", help="AAAA-MM-DD (sustituye a --dias)")
    parser.add_argument("--hasta", help="AAAA-MM-DD (por defecto, hoy)")
    args = parser.parse_args()

    hasta = date.fromisoformat(args.hasta) if args.hasta else date.today()
    desde = date.fromisoformat(args.desde) if args.desde else hasta - timedelta(days=args.dias - 1)
    if desde > hasta:
        parser.error("--desde no puede ser posterior a --hasta")
    ejecutar(desde, hasta)


if __name__ == "__main__":
    main()
