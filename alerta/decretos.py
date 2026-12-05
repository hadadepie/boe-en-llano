"""Reales decretos-ley por año desde 1977, contados en el BOE (buscador de boe.es).

Uso: python -m alerta.decretos            (≈1 min la primera vez; después lee lo guardado)

Cómo es la fuente (llamadas de prueba del 05/12/2026):
- Las páginas ELI (`/eli/es/rdl/AAAA`) no sirven para contar: en 1977 solo llegan a junio y faltan los
  decretos-ley 34 a 44/1977.
- El buscador (`/buscar/boe.php`, sección I, título con «Real Decreto-ley», hasta 2.000 resultados por página)
  devuelve cada publicación con su título y su referencia BOE-A-…. Se cuenta una por cada título que EMPIEZA por
  «Real Decreto-ley N/AAAA» (las correcciones de errores, órdenes y resoluciones que lo citan no cuentan).
- La fecha que importa es la del número (AAAA), no la de publicación: un decreto-ley del 30 de diciembre puede
  salir en enero. Por eso se busca desde el 1 de enero hasta el 31 de marzo del año siguiente.
- Comprobación: la numeración es correlativa dentro de cada año, así que el número más alto debe coincidir con
  los encontrados. Si no, se avisa con los que faltan (no se supone nada).

Lo crudo se guarda en `datos/crudo/alerta/buscador/` y no se vuelve a pedir (salvo los dos últimos años).
"""

import html
import json
import re
from datetime import date
from pathlib import Path

from boe.descargar import CABECERAS, PAUSA_SEGUNDOS, pedir

URL_BUSCADOR = "https://www.boe.es/buscar/boe.php"
URL_DOC = "https://www.boe.es/buscar/doc.php?id={id}"
CARPETA_DATOS = Path("datos")
PRIMER_ANIO = 1977
RESULTADO = re.compile(r'<li class="resultado-busqueda">(.*?)</li>', re.S)
TITULO = re.compile(r"<p>(.*?)</p>", re.S)
REFERENCIA = re.compile(r"doc\.php\?id=(BOE-[A-Z]-\d{4}-\d+)")
NUMERO = re.compile(r"^Real Decreto-ley (\d+)/(\d{4})\b")
TOTAL = re.compile(r"Resultados \d+ a (\d+) de (\d+)")


def parametros(desde, hasta, texto):
    return {
        "campo[0]": "ORIS", "dato[0][1]": "1", "operador[0]": "and",
        "campo[1]": "TITULOS", "dato[1]": texto, "operador[1]": "and",
        "campo[6]": "FPU", "dato[6][0]": desde, "dato[6][1]": hasta, "operador[6]": "and",
        "page_hits": "2000", "sort_field[0]": "FPU", "sort_order[0]": "asc", "accion": "Buscar",
    }


def buscar(nombre, params, carpeta_datos=CARPETA_DATOS, refrescar=False, pausa=PAUSA_SEGUNDOS):
    """HTML de una búsqueda, guardado en datos/crudo/alerta/buscador/<nombre>.html."""
    archivo = Path(carpeta_datos) / "crudo" / "alerta" / "buscador" / f"{nombre}.html"
    if archivo.exists() and not refrescar:
        return archivo.read_text(encoding="utf-8")
    respuesta = pedir(URL_BUSCADOR + "?" + _query(params), {"User-Agent": CABECERAS["User-Agent"]}, pausa)
    respuesta.raise_for_status()
    respuesta.encoding = "utf-8"
    texto = respuesta.text
    total = TOTAL.search(texto)
    if total and total.group(1) != total.group(2):
        raise ValueError(f"{nombre}: la búsqueda tiene más de una página ({total.group(0)})")
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(texto, encoding="utf-8")
    return texto


def _query(params):
    from urllib.parse import urlencode
    return urlencode(params)


def resultados(texto):
    """[(titulo, referencia)] de una página de resultados del buscador."""
    salida = []
    for bloque in RESULTADO.findall(texto):
        t, r = TITULO.search(bloque), REFERENCIA.search(bloque)
        if t and r:
            titulo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t.group(1)))).strip()
            salida.append((titulo, r.group(1)))
    return salida


def decretos_del_anio(texto, anio):
    """{numero: referencia} de los decretos-ley de `anio` (la primera publicación de cada número)."""
    salida = {}
    for titulo, ref in resultados(texto):
        m = NUMERO.match(titulo)
        if m and int(m.group(2)) == anio:
            salida.setdefault(int(m.group(1)), ref)
    return salida


def contar_anio(anio, carpeta_datos=CARPETA_DATOS, hoy=None, pausa=PAUSA_SEGUNDOS):
    hoy = hoy or date.today()
    hasta = min(date(anio + 1, 3, 31), hoy).isoformat()
    texto = buscar(f"rdl_{anio}", parametros(f"{anio}-01-01", hasta, '"Real Decreto-ley"'),
                   carpeta_datos, refrescar=anio >= hoy.year - 1, pausa=pausa)
    encontrados = decretos_del_anio(texto, anio)
    maximo = max(encontrados, default=0)
    faltan = sorted(set(range(1, maximo + 1)) - set(encontrados))
    return {"anio": anio, "n": len(encontrados), "maximo": maximo, "faltan": faltan,
            "ids": [encontrados[k] for k in sorted(encontrados)]}


def contrastar_xv(serie, carpeta_datos=CARPETA_DATOS):
    """Para los años enteros de la XV (2024 y 2025), el BOE y nuestros datos deben dar el mismo número."""
    xv = json.loads((Path(carpeta_datos) / "congreso" / "decretos_ley_xv.json").read_text(encoding="utf-8"))
    nuestros = {}
    for clave in xv["decretos"]:
        n, a = clave.split("/")
        nuestros[int(a)] = max(nuestros.get(int(a), 0), int(n))
    por_anio = {f["anio"]: f["maximo"] for f in serie}
    return {a: (por_anio.get(a), nuestros[a]) for a in (2024, 2025) if a in nuestros}


def calcular(carpeta_datos=CARPETA_DATOS, hoy=None, pausa=PAUSA_SEGUNDOS):
    hoy = hoy or date.today()
    serie = [contar_anio(a, carpeta_datos, hoy, pausa) for a in range(PRIMER_ANIO, hoy.year + 1)]
    contraste = contrastar_xv(serie, carpeta_datos)
    distintos = {a: v for a, v in contraste.items() if v[0] != v[1]}
    if distintos:
        raise ValueError(f"El buscador del BOE y decretos_ley_xv.json no coinciden: {distintos}")
    return {"consultado": hoy.isoformat(), "fuente": "BOE, buscador de la sección I (títulos «Real Decreto-ley N/AAAA»)",
            "url": URL_BUSCADOR, "url_documento": URL_DOC, "contraste_xv": {str(a): v[0] for a, v in contraste.items()},
            "por_anio": serie}


def main():
    datos = calcular()
    salida = CARPETA_DATOS / "alerta" / "decretos_ley_por_anio.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(" ".join(f"{f['anio']}:{f['n']}" for f in datos["por_anio"]))
    huecos = {f["anio"]: f["faltan"] for f in datos["por_anio"] if f["faltan"]}
    print(f"Años con números sin encontrar: {huecos or 'ninguno'}")
    print(f"Guardado en {salida}; contraste con la XV: {datos['contraste_xv']}")


if __name__ == "__main__":
    main()
