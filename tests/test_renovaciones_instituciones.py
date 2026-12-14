"""Pruebas de boe.renovaciones_instituciones (datos curados, sin red)."""

import json
import re

from boe import renovaciones_instituciones as ri


def test_ids_fechas_y_sin_nombres():
    r = ri.construir()
    assert [i["clave"] for i in r["instituciones"]] == [
        "cgpj", "fiscal_general", "tribunal_cuentas_presidencia", "tribunal_cuentas_consejeros", "defensor_pueblo", "tc_presidencia"]
    for inst in r["instituciones"]:
        assert set(inst) == {"clave", "nombre", "mandato", "decide", "eventos"} | ({"nota_tramos"} & set(inst))
        fechas = [e["fecha"] for e in inst["eventos"]]
        assert fechas == sorted(fechas) and all(f >= "2012-01-01" for f in fechas)
        for e in inst["eventos"]:
            assert set(e) <= {"fecha", "tipo", "boe", "nota"} and e["boe"]
            for b in e["boe"]:
                assert re.fullmatch(r"BOE-A-\d{4}-\d+", b["id"])
                assert b["url"] == f"https://www.boe.es/diario_boe/txt.php?id={b['id']}"


def test_escribir(tmp_path):
    destino = ri.escribir(tmp_path)
    assert json.loads(destino.read_text(encoding="utf-8")) == ri.construir()
