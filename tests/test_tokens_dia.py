import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))
import tokens_dia  # noqa: E402


def _asistente(mid, ts, salida):
    return {"type": "assistant", "timestamp": ts, "message": {"id": mid, "model": "m", "usage": {
        "input_tokens": 1, "cache_creation_input_tokens": 10, "cache_read_input_tokens": 100,
        "output_tokens": salida}}}


def test_agregacion(tmp_path):
    lineas = [
        _asistente("a", "2026-12-13T23:30:00Z", 5),  # 14/12 en Madrid
        _asistente("a", "2026-12-13T23:30:00Z", 7),  # misma respuesta: cuenta una vez, la de más salida
        _asistente("b", "2026-12-13T12:00:00Z", 3),
        {"type": "user", "uuid": "u1", "timestamp": "2026-12-13T12:00:00Z", "message": {"content": "hola"}},
    ]
    (tmp_path / "s.jsonl").write_text("\n".join(json.dumps(x, separators=(",", ":")) for x in lineas), encoding="utf-8")
    (tmp_path / "subagents").mkdir()
    (tmp_path / "subagents" / "x.jsonl").write_text(
        json.dumps(_asistente("c", "2026-12-13T12:00:00Z", 2), separators=(",", ":")), encoding="utf-8")
    usos, usuaria, _, invalidas = tokens_dia.leer(tmp_path)
    tabla, msgs = tokens_dia.agregar(usos, usuaria, "2026-12-13")
    assert invalidas == 0
    assert tabla[("2026-12-14", "main", "m")] == [1, 1, 10, 100, 7]
    assert tabla[("2026-12-13", "main", "m")] == [1, 1, 10, 100, 3]
    assert tabla[("2026-12-13", "sub", "m")][0] == 1
    assert msgs == {"2026-12-13": 1}
