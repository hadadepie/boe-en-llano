"""Pruebas de boe.renovaciones_detectar (T10) con títulos reales de sumarios del BOE; sin red."""

import json
from datetime import date

import pytest

from alerta import indicadores
from boe import renovaciones_detectar as rd

# (id, título tal como sale en el sumario, (institución, tipo))
POSITIVOS = [
    ("BOE-A-2024-15351", "Real Decreto 755/2024, de 24 de julio, por el que se nombran Vocales del Consejo General del Poder Judicial a propuesta del Congreso de los Diputados.", ("cgpj", "vocales")),
    ("BOE-A-2024-15352", "Real Decreto 756/2024, de 24 de julio, por el que se nombran Vocales del Consejo General del Poder Judicial a propuesta del Senado.", ("cgpj", "vocales")),
    ("BOE-A-2013-12919", "Real Decreto 979/2013, de 10 de diciembre, por el que se nombra Presidente del Tribunal Supremo y del Consejo General del Poder Judicial a don Carlos Lesmes Serrano.", ("cgpj", "presidencia")),
    ("BOE-A-2024-17786", "Real Decreto 888/2024, de 3 de septiembre, por el que se nombra Presidenta del Tribunal Supremo y del Consejo General del Poder Judicial a doña María Isabel Perelló Doménech.", ("cgpj", "presidencia")),
    ("BOE-A-2023-26470", "Real Decreto 1182/2023, de 27 de diciembre, por el que se nombra Fiscal General del Estado a don Álvaro García Ortiz.", ("fiscal_general", "nombramiento")),
    ("BOE-A-2025-25144", "Real Decreto 1140/2025, de 9 de diciembre, por el que se nombra Fiscal General del Estado a doña Teresa Peramato Martín.", ("fiscal_general", "nombramiento")),
    ("BOE-A-2023-26469", "Real Decreto 1181/2023, de 27 de diciembre, por el que se declara el cese de don Álvaro García Ortiz como Fiscal General del Estado.", ("fiscal_general", "cese")),
    ("BOE-A-2025-25142", "Real Decreto 1138/2025, de 9 de diciembre, por el que se dispone el cese de don Álvaro García Ortiz como Fiscal General del Estado.", ("fiscal_general", "cese")),
    ("BOE-A-2021-19074", "Real Decreto 1037/2021, de 19 de noviembre, por el que se nombra Presidenta del Tribunal de Cuentas a doña Enriqueta Chicano Jávega.", ("tribunal_cuentas_presidencia", "presidencia")),
    ("BOE-A-2000-0001", "Real Decreto 1/2000, de 1 de enero, por el que se nombra Presidente del Tribunal de Cuentas a don Fulano de Tal.", ("tribunal_cuentas_presidencia", "presidencia")),
    ("BOE-A-2021-18906", "Acuerdo de 11 de noviembre de 2021, del Pleno del Congreso de los Diputados, por el que se designan Consejeros de Cuentas.", ("tribunal_cuentas_consejeros", "consejeros")),
    ("BOE-A-2021-18907", "Acuerdo de 16 de noviembre de 2021, del Pleno del Senado, por el que se designan Consejeros de Cuentas.", ("tribunal_cuentas_consejeros", "consejeros")),
    ("BOE-A-2021-18905", "Nombramiento por el Congreso de los Diputados y el Senado, acreditado por los Presidentes de ambas Cámaras, de don Ángel Gabilondo Pujol para el cargo de Defensor del Pueblo.", ("defensor_pueblo", "nombramiento")),
    ("BOE-A-2031-0001", "Nombramiento por el Congreso de los Diputados y el Senado, acreditado por los Presidentes de ambas Cámaras, de doña Fulana de Tal para el cargo de Defensora del Pueblo.", ("defensor_pueblo", "nombramiento")),
    ("BOE-A-2024-15661", "Real Decreto 757/2024, de 29 de julio, por el que se nombra Magistrado del Tribunal Constitucional a don José María Macías Castaño.", ("tc", "nombramiento")),
    ("BOE-A-2021-18903", "Real Decreto 1035/2021, de 17 de noviembre, por el que se nombra Magistrada del Tribunal Constitucional a doña Concepción Espejel Jorquera.", ("tc", "nombramiento")),
    ("BOE-A-2021-19202", "Real Decreto 1038/2021, de 22 de noviembre, por el que se nombra Presidente del Tribunal Constitucional a don Pedro José González-Trevijano Sánchez.", ("tc", "nombramiento")),
    ("BOE-A-2031-0002", "Real Decreto 1/2031, de 1 de enero, por el que se nombra Presidenta del Tribunal Constitucional a doña Fulana de Tal.", ("tc", "nombramiento")),
    ("BOE-A-2021-19203", "Real Decreto 1039/2021, de 22 de noviembre, por el que se nombra Vicepresidente del Tribunal Constitucional a don Juan Antonio Xiol Ríos.", ("tc", "nombramiento")),
    ("BOE-A-2021-18898", "Real Decreto 1030/2021, de 17 de noviembre, por el que se declara el cese de doña Encarnación Roca Trías como Magistrada del Tribunal Constitucional.", ("tc", "cese")),
    ("BOE-A-2021-18899", "Real Decreto 1031/2021, de 17 de noviembre, por el que se declara el cese de doña Encarnación Roca Trías como Vicepresidenta del Tribunal Constitucional.", ("tc", "cese")),
]

# Cosas parecidas que NO son una renovación (títulos reales del BOE)
NEGATIVOS = [
    "Real Decreto 20/2015, de 23 de enero, por el que se nombra Vocal del Consejo General del Poder Judicial a propuesta del Senado a don José María Macías Castaño.",  # sustitución de un solo vocal
    "Real Decreto 1052/2014, de 12 de diciembre, por el que se dispone el cese por renuncia al cargo de Vocal del Consejo General del Poder Judicial de doña Mercè Pigem i Palmés.",
    "Acuerdo de 17 de agosto de 2023, de la Comisión Permanente del Consejo General del Poder Judicial, por el que se adscribe al Magistrado don Gonzalo Sans Besada al Presidente del Tribunal Supremo.",
    "Acuerdo de 26 de octubre de 2023, del Pleno del Consejo General del Poder Judicial, por el que se nombra Secretario General del Consejo a don Manuel Luna Carbonell.",
    "Decreto de 13 de septiembre de 2023, del Fiscal General del Estado, por el que se nombra Fiscal Delegada de Delitos Económicos en la Fiscalía Provincial de Jaén a doña Juana Caballero.",
    "Decreto de 7 de septiembre de 2023, del Fiscal General del Estado, por el que se dispone el cese, por renuncia, de doña Carolina Barrio Peña como Fiscal Delegada de Trata de Personas.",
    "Real Decreto 370/2025, de 6 de mayo, por el que se nombra Fiscal de la Fiscalía del Tribunal de Cuentas a doña Gloria Alonso Ballesteros.",
    "Real Decreto 9/2026, de 7 de enero, por el que se adjudica plaza vacante de segunda categoría de la Fiscalía del Tribunal de Cuentas a don Luis Rueda García.",
    "Real Decreto 227/2026, de 17 de marzo, por el que se nombra Fiscal de la Fiscalía ante el Tribunal Constitucional a doña Raquel Muñoz Arnanz.",
    "Real Decreto 1091/2021, de 7 de diciembre, por el que se nombra Teniente Fiscal de la Fiscalía ante el Tribunal Constitucional a don Pablo Vicente Contreras Cerezo.",
    "Real Decreto 422/2026, de 27 de mayo, por el que se nombra Fiscal de Sala Jefe de la Fiscalía ante el Tribunal Constitucional a don Pedro José Crespo Barquero.",
    "Resolución de 23 de septiembre de 2026, de la Presidencia del Tribunal Constitucional, por la que se nombra Letrada de adscripción temporal al servicio del Tribunal Constitucional.",
    "Acuerdo de 14 de noviembre de 2024, del Pleno del Congreso de los Diputados, por el que se eligen miembros del Consejo de Administración de la Corporación RTVE.",
    "Acuerdo de 28 de noviembre de 2024, del Pleno del Congreso de los Diputados, por el que se designa como Presidente de la Corporación RTVE a don José Pablo López Sánchez.",
    "Resolución de 17 de noviembre de 2026, de la Presidencia del Congreso de los Diputados, por la que se declara la vacante del cargo de Defensor del Pueblo.",
    "Resolución de 30 de noviembre de 2021, del Defensor del Pueblo, por la que se nombra Adjunta Primera del Defensor del Pueblo a doña Teresa Jiménez-Becerril Barrio.",
    "Resolución de 24 de octubre de 2025, del Defensor del Pueblo, por la que se designan Vocales del Consejo Asesor del Mecanismo Nacional de Prevención de la Tortura.",
    "Resolución de 21 de septiembre de 2023, de las Presidencias del Congreso de los Diputados y del Senado, por la que se nombra personal funcionario del Cuerpo de Archiveros-Bibliotecarios de las Cortes Generales.",
    "Anuncio de licitación de: Junta de Coordinación del Defensor del Pueblo. Objeto: Suministro de energía eléctrica.",
    "Pleno. Sentencia 128/2023, de 2 de octubre de 2023. Recurso de inconstitucionalidad 2379-2021.",
    "Real Decreto 1/2030, de 1 de enero, por el que se nombra Presidenta del Consejo de Estado a doña Fulana de Tal.",
]


@pytest.mark.parametrize("ref,titulo,esperado", POSITIVOS)
def test_titulos_reales_que_se_detectan(ref, titulo, esperado):
    assert rd.clasificar_titulo(titulo) == esperado


@pytest.mark.parametrize("titulo", NEGATIVOS)
def test_titulos_parecidos_que_no_se_detectan(titulo):
    assert rd.clasificar_titulo(titulo) is None


def test_el_titulo_con_saltos_de_linea_se_normaliza():
    assert rd.clasificar_titulo("Real Decreto 1037/2021, de 19 de noviembre, por el que se nombra\n  Presidenta del Tribunal de Cuentas a doña X.") == (
        "tribunal_cuentas_presidencia", "presidencia")


def _sumario(fecha, *items):
    return {"data": {"sumario": {"metadatos": {"fecha_publicacion": fecha}, "diario": [{"seccion": [
        {"codigo": "2A", "departamento": [{"nombre": "X", "item": [
            {"identificador": i, "titulo": t} for i, t in items]}]}]}]}}}


def _guardar(carpeta, fecha, sumario):
    destino = carpeta / "crudo" / "sumarios"
    destino.mkdir(parents=True, exist_ok=True)
    (destino / f"{fecha}.json").write_text(json.dumps(sumario), encoding="utf-8")


def test_el_sumario_da_solo_lo_que_encaja_y_sin_titulo():
    s = _sumario("20211120", ("BOE-A-2021-19074", POSITIVOS[8][1]), ("BOE-A-2021-1", NEGATIVOS[6]))
    assert rd.detectar_en_sumario(s) == [
        {"id": "BOE-A-2021-19074", "fecha": "2021-11-20", "institucion": "tribunal_cuentas_presidencia", "tipo": "presidencia"}]


def test_procesar_anota_solo_la_semana_pedida_sin_nombres_y_sin_repetir(tmp_path):
    _guardar(tmp_path, "20311118", _sumario("20311118", ("BOE-A-2031-0002", POSITIVOS[17][1])))
    _guardar(tmp_path, "20311125", _sumario("20311125", ("BOE-A-2031-0001", POSITIVOS[13][1])))  # fuera del rango
    (tmp_path / "crudo" / "sumarios" / "20311119.json").write_text("{roto", encoding="utf-8")  # ilegible: se salta

    nuevos = rd.procesar(date(2031, 11, 17), date(2031, 11, 23), tmp_path, hoy=date(2031, 11, 24))
    assert [(p["id"], p["institucion"], p["tipo"]) for p in nuevos] == [("BOE-A-2031-0002", "tc", "nombramiento")]
    texto = (tmp_path / "alerta" / rd.NOMBRE_ARCHIVO).read_text(encoding="utf-8")
    assert "doña" not in texto and "Fulana" not in texto and "titulo" not in texto
    guardado = json.loads(texto)["posibles"]
    assert guardado == [{"id": "BOE-A-2031-0002", "fecha": "2031-11-18", "institucion": "tc", "tipo": "nombramiento",
                         "url": "https://www.boe.es/buscar/doc.php?id=BOE-A-2031-0002", "estado": "posible renovación nueva",
                         "detectado": "2031-11-24"}]

    assert rd.procesar(date(2031, 11, 17), date(2031, 11, 23), tmp_path, hoy=date(2031, 11, 25)) == []  # nada nuevo
    assert rd.procesar(date(2031, 11, 24), date(2031, 11, 30), tmp_path, hoy=date(2031, 11, 30))[0]["id"] == "BOE-A-2031-0001"
    assert [p["id"] for p in rd.leer(tmp_path)] == ["BOE-A-2031-0002", "BOE-A-2031-0001"]  # acumula


def test_sin_sumarios_guardados_no_crea_nada(tmp_path):
    assert rd.procesar(date(2031, 11, 17), date(2031, 11, 23), tmp_path) == []
    assert not (tmp_path / "alerta").exists()


def test_lo_que_ya_esta_en_las_tablas_no_se_enseña_como_pendiente(tmp_path):
    _guardar(tmp_path, "20211118", _sumario("20211118", ("BOE-A-2021-18906", POSITIVOS[10][1]), ("BOE-A-2031-0002", POSITIVOS[17][1])))
    rd.procesar(date(2021, 11, 18), date(2021, 11, 18), tmp_path)
    assert {p["id"] for p in rd.leer(tmp_path)} == {"BOE-A-2021-18906", "BOE-A-2031-0002"}
    assert [p["id"] for p in rd.pendientes(tmp_path)] == ["BOE-A-2031-0002"]  # el de 2021 está en renovaciones_instituciones
    (tmp_path / "tc_renovaciones.json").write_text('{"decretos": [{"boe_id": "BOE-A-2031-0002"}]}', encoding="utf-8")
    assert rd.pendientes(tmp_path) == []


def test_la_alerta_enseña_las_posibles_renovaciones_sin_cambiar_el_estado():
    posible = {"id": "BOE-A-2031-0002", "fecha": "2031-11-18", "institucion": "tc", "tipo": "nombramiento", "detectado": "2031-11-24"}
    datos = {"version": "0.2", "calculado": "2031-11-24", "estado": "sin alerta", "indicadores": [],
             "posibles_renovaciones": [posible]}
    pagina = indicadores.pagina(datos)
    assert "Posibles renovaciones nuevas" in pagina and "BOE-A-2031-0002" in pagina and "18/11/2031" in pagina
    assert "Posibles renovaciones nuevas" not in indicadores.pagina({**datos, "posibles_renovaciones": []})
    assert "Posibles renovaciones nuevas" not in indicadores.pagina({k: v for k, v in datos.items() if k != "posibles_renovaciones"})
