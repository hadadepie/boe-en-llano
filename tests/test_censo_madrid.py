"""Pruebas del cruce censo electoral / padrón con datos sintéticos (no reales)."""
import zipfile

from censo_madrid import validar as v


def _linea_09(dist, secc, mesa, censo, votantes, mun="079", sufijo=" "):
    """Registro 09 (FICHEROS.rtf): sección = tres dígitos + espacio o letra. Los avances (52-65)
    llevan un valor distinto para comprobar que no se usan."""
    blancos, nulos = 10, 5
    s = "02202307" + "1" + "12" + "28" + mun + f"{dist:02d}{secc:03d}{sufijo}" + mesa
    s += f"{censo:07d}" + "0" * 21 + f"{votantes // 3:07d}" + f"{votantes // 2:07d}"
    s += f"{blancos:07d}{nulos:07d}{votantes - blancos - nulos:07d}"
    return s.ljust(101)


def _zip_mesas(tmp_path):
    lineas = [_linea_09(1, 1, "A", 600, 400), _linea_09(1, 1, "B", 600, 420),
              _linea_09(1, 2, "U", 1000, 700), _linea_09(2, 1, "U", 1400, 900),
              _linea_09(2, 1, "U", 100, 100, sufijo="A"),  # sección con letra: misma sección
              _linea_09(9, 0, "U", 0, 3000, mun="999"),  # CERA (municipio 999): fuera
              _linea_09(1, 1, "U", 999, 1, mun="005")]   # otro municipio: fuera
    p = tmp_path / "02202307_MESA.zip"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("09022307.DAT", "\n".join(lineas).encode("latin-1"))
    return p


def _padron_csv():
    filas = ["COD_DISTRITO;DESC_DISTRITO;COD_DIST_BARRIO;DESC_BARRIO;COD_BARRIO;COD_DIST_SECCION;"
             "COD_SECCION;COD_EDAD_INT;ESPAÑOLESHOMBRES;ESPAÑOLESMUJERES;EXTRANJEROSHOMBRES;EXTRANJEROSMUJERES"]
    for d, s, edad, h, m in [(1, 1, 17, 50, 50), (1, 1, 30, 600, 600), (1, 2, 40, 500, 500),
                             (2, 1, 50, 750, 740), (3, 1, 50, 4, 3)]:
        filas.append(f"{d};X;{d}1;Y;1;{d}{s:03d};{s};{edad};{h};{m};5;5")
    return "\n".join(filas).encode("latin-1")


def test_cruce_completo(tmp_path):
    electores = v.electores_madrid(v.leer_mesas(_zip_mesas(tmp_path)))
    assert sum(e["electores_cer"] for e in electores.values()) == 3700
    assert electores[(1, 1)]["votantes"] == 820  # votantes finales, no el avance de las 18:00
    padron = v.espanoles_adultos(v.leer_padron(_padron_csv()))
    assert padron[(1, 1)] == 1200  # los menores no cuentan
    dist, secc, sin_pareja = v.indicadores(electores, padron)
    assert sin_pareja == [(3, 1)]
    d1 = dist[0]
    assert (d1["nombre"], d1["electores_cer"], d1["espanoles_18_mas"], d1["ratio"]) == ("Centro", 2200, 2200, 1.0)
    assert "Lo que este dato no dice" in v.informe(dist, secc, sin_pareja,
                                                   {"eleccion": "generales", "anno": "2023", "mes": "07",
                                                    "padron": "prueba", "umbral_z": 3.5})


def test_suprime_celdas_pequenas():
    e = {(1, 1): {"electores_cer": 5, "votantes": 3, "mesas": 1},
         (1, 2): {"electores_cer": 900, "votantes": 600, "mesas": 1}}
    _, secc, _ = v.indicadores(e, {(1, 1): 6, (1, 2): 910})
    assert secc[0]["electores_cer"] is None and secc[0]["ratio"] is None
    assert secc[1]["electores_cer"] == 900


def test_informe_distrito_sin_electores():
    dist = [{"distrito": 1, "nombre": "Centro", "secciones": 1, "electores_cer": 0, "espanoles_18_mas": 0,
             "votantes": 0, "secciones_atipicas": 0, "ratio": None, "participacion": None}]
    texto = v.informe(dist, [], [], {"eleccion": "generales", "anno": "2023", "mes": "07",
                                     "padron": "prueba", "umbral_z": 3.5})
    assert "sin dato" in texto


def test_padron_utf8_y_columna_corta():
    csv = "COD_DISTRITO,COD_DIST_SECCI,COD_SECCION,COD_EDAD_INT,ESPAÑOLESHOMBRES,ESPAÑOLESMUJERES\n1,1001,1,40,3,4\n"
    assert v.espanoles_adultos(v.leer_padron(csv.encode("utf-8"))) == {(1, 1): 7}


def test_padron_edad_100_o_mas():
    """Formato real de datos.madrid.es: edad con espacios y tramo abierto «100 o +»."""
    csv = ('COD_DISTRITO;COD_SECCION;COD_EDAD_INT;ESPANOLESHOMBRES;ESPANOLESMUJERES\n'
           '1;46;"        33";16;6\n1;46;"100 o +";1;2\n1;46;"        17";5;5\n')
    assert v.espanoles_adultos(v.leer_padron(csv.encode("utf-8"))) == {(1, 46): 25}


def test_elegir_padron_por_anno():
    recursos = [{"name": "Padrón enero 2022", "format": "CSV", "url": "a.csv"},
                {"name": "Padrón enero 2023", "format": "CSV", "url": "b.csv"},
                {"name": "Padrón enero 2023", "format": "JSON", "url": "b.json"}]
    assert v.elegir_padron("2023", recursos)[1] == "b.csv"
