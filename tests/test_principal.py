"""Pruebas del paso 6 (boe/principal.py): la cadena llama a cada paso en orden."""

from datetime import date
from pathlib import Path

from boe import clasificar, congreso, consolidada, decretos_ley, etiquetas, exportar, guardar, ia, legislatura, principal, renovaciones_detectar, resumir, senado, sentencias_tc, tramitacion, versiones, votaciones_leyes


def test_ejecutar_llama_a_los_pasos_en_orden(monkeypatch):
    orden = []
    monkeypatch.setattr(guardar, "procesar_rango", lambda d, h: orden.append(("guardar", d, h)) or {"2026-11-20": "hecho"})
    monkeypatch.setattr(ia, "cliente_desde_entorno", lambda: None)
    monkeypatch.setattr(etiquetas, "etiquetar_carpeta", lambda **k: [])  # si no, reescribe todos los JSON reales de datos/normas
    monkeypatch.setattr(clasificar, "clasificar_carpeta", lambda **k: orden.append(("clasificar", k.get("cliente_ia"))) or [])
    monkeypatch.setattr(resumir, "resumir_carpeta", lambda **k: orden.append(("resumir", k["cliente_ia"])) or [])
    monkeypatch.setattr(congreso, "procesar", lambda **k: orden.append(("congreso",)) or {})
    monkeypatch.setattr(tramitacion, "procesar", lambda: orden.append(("tramitacion",)) or 0)
    monkeypatch.setattr(legislatura, "procesar", lambda: orden.append(("legislatura",)) or {})
    monkeypatch.setattr(decretos_ley, "procesar", lambda: orden.append(("decretos_ley",)) or 0)
    monkeypatch.setattr(senado, "procesar", lambda: orden.append(("senado",)) or 0)
    monkeypatch.setattr(votaciones_leyes, "procesar", lambda: orden.append(("votaciones_leyes",)) or 0)
    monkeypatch.setattr(consolidada, "procesar", lambda **k: orden.append(("consolidada", k.get("desde"), k.get("con_vida"))) or 0)
    monkeypatch.setattr(versiones, "procesar", lambda **k: orden.append(("versiones", k.get("desde"))) or 0)
    monkeypatch.setattr(versiones, "procesar_recibidos", lambda **k: 0)
    monkeypatch.setattr(sentencias_tc, "procesar", lambda: orden.append(("sentencias_tc",)) or 0)
    monkeypatch.setattr(renovaciones_detectar, "procesar", lambda d, h: orden.append(("renovaciones", d, h)) or [])
    monkeypatch.setattr(exportar, "main", lambda: orden.append(("exportar",)))

    principal.ejecutar(date(2026, 11, 16), date(2026, 11, 22))

    assert orden == [
        ("guardar", date(2026, 11, 16), date(2026, 11, 22)),
        ("clasificar", None),
        ("resumir", None),
        ("congreso",),
        ("tramitacion",),
        ("legislatura",),
        ("senado",),
        ("votaciones_leyes",),
        ("decretos_ley",),
        ("consolidada", "2026-05-26", True),  # solo recientes y las que ya tienen vida
        ("versiones", "2026-05-26"),
        ("sentencias_tc",),
        ("renovaciones", date(2026, 11, 16), date(2026, 11, 22)),
        ("exportar",),
    ]


def test_el_workflow_ejecuta_la_cadena_y_publica_la_carpeta_web():
    workflow = (Path(__file__).parent.parent / ".github" / "workflows" / "diario.yml").read_text(encoding="utf-8")
    assert "python -m boe.principal" in workflow
    assert "python -m pytest" in workflow
    assert "path: web" in workflow
    assert "workflow_dispatch" in workflow
    # Ejecución semanal (domingo), sin ejecución en cada push, y Pages opcional:
    # se publica solo con las casillas «publicar» o «solo publicar», o con la variable PUBLICAR_WEB=true.
    activas = [l for l in workflow.splitlines() if not l.lstrip().startswith("#")]
    assert any('cron: "0 8 * * 0"' in l for l in activas)
    assert not any(l.strip().startswith("push:") for l in activas)
    condicion = "if: ${{ inputs.publicar || inputs.solo_publicar || vars.PUBLICAR_WEB == 'true' }}"
    assert workflow.count(condicion) == 3  # configure-pages, upload-pages-artifact y el job publicar
    # «Solo publicar» no descarga ni guarda datos: solo exporta la web con lo guardado.
    assert workflow.count("if: ${{ !inputs.solo_publicar }}") == 5  # «Con umbral fijo», cadena, avisos, recálculo de la alerta y guardar datos
    # «Con umbral fijo» se recalcula antes de exportar y, si falla una fuente, no para la cadena.
    assert workflow.index("python -m alerta.indicadores") < workflow.index("python -m boe.principal")
    assert "continue-on-error: true" in workflow
    assert "python -m boe.exportar" in workflow
    pasos_pages = [l for l in activas if "pages" in l and "uses:" in l]
    assert len(pasos_pages) == 3


def test_si_falla_el_congreso_la_web_se_exporta_igual(monkeypatch):
    orden = []
    monkeypatch.setattr(guardar, "procesar_rango", lambda d, h: {})
    monkeypatch.setattr(ia, "cliente_desde_entorno", lambda: None)
    monkeypatch.setattr(etiquetas, "etiquetar_carpeta", lambda **k: [])
    monkeypatch.setattr(clasificar, "clasificar_carpeta", lambda **k: [])
    monkeypatch.setattr(resumir, "resumir_carpeta", lambda **k: [])
    def falla(**k):
        raise ConnectionError("congreso.es no responde")
    monkeypatch.setattr(congreso, "procesar", falla)
    monkeypatch.setattr(consolidada, "procesar", lambda **k: (_ for _ in ()).throw(ConnectionError("boe.es no responde")))
    monkeypatch.setattr(renovaciones_detectar, "procesar", lambda d, h: [])
    monkeypatch.setattr(exportar, "main", lambda: orden.append("exportar"))
    principal.ejecutar(date(2026, 11, 16), date(2026, 11, 22))
    assert orden == ["exportar"]


def test_si_falla_la_deteccion_de_renovaciones_la_web_se_exporta_igual(monkeypatch, capsys):
    orden = []
    monkeypatch.setattr(guardar, "procesar_rango", lambda d, h: {})
    monkeypatch.setattr(ia, "cliente_desde_entorno", lambda: None)
    monkeypatch.setattr(etiquetas, "etiquetar_carpeta", lambda **k: [])
    monkeypatch.setattr(clasificar, "clasificar_carpeta", lambda **k: [])
    monkeypatch.setattr(resumir, "resumir_carpeta", lambda **k: [])
    for modulo in (congreso, consolidada, versiones):
        monkeypatch.setattr(modulo, "procesar", lambda **k: 0)
    for modulo in (tramitacion, legislatura, senado, votaciones_leyes, decretos_ley, sentencias_tc):
        monkeypatch.setattr(modulo, "procesar", lambda: 0)
    monkeypatch.setattr(versiones, "procesar_recibidos", lambda **k: 0)

    def falla(d, h):
        raise ValueError("sumario raro")
    monkeypatch.setattr(renovaciones_detectar, "procesar", falla)
    monkeypatch.setattr(exportar, "main", lambda: orden.append("exportar"))
    principal.ejecutar(date(2026, 11, 16), date(2026, 11, 22))
    assert orden == ["exportar"]
    assert "renovaciones nuevas" in capsys.readouterr().out


def test_si_falla_un_modulo_del_congreso_los_demas_siguen(monkeypatch, capsys):
    orden = []
    monkeypatch.setattr(guardar, "procesar_rango", lambda d, h: {})
    monkeypatch.setattr(ia, "cliente_desde_entorno", lambda: None)
    monkeypatch.setattr(etiquetas, "etiquetar_carpeta", lambda **k: [])
    monkeypatch.setattr(clasificar, "clasificar_carpeta", lambda **k: [])
    monkeypatch.setattr(resumir, "resumir_carpeta", lambda **k: [])
    monkeypatch.setattr(consolidada, "procesar", lambda **k: 0)
    monkeypatch.setattr(versiones, "procesar", lambda **k: 0)
    monkeypatch.setattr(versiones, "procesar_recibidos", lambda **k: 0)
    monkeypatch.setattr(sentencias_tc, "procesar", lambda: 0)
    monkeypatch.setattr(renovaciones_detectar, "procesar", lambda d, h: [])
    monkeypatch.setattr(exportar, "main", lambda: orden.append("exportar"))

    def falla():
        raise ConnectionError("congreso.es no responde")
    monkeypatch.setattr(congreso, "procesar", lambda **k: orden.append("congreso"))
    monkeypatch.setattr(tramitacion, "procesar", lambda: orden.append("tramitacion"))
    monkeypatch.setattr(legislatura, "procesar", falla)
    monkeypatch.setattr(senado, "procesar", lambda: orden.append("senado"))
    monkeypatch.setattr(votaciones_leyes, "procesar", lambda: orden.append("votaciones_leyes"))
    monkeypatch.setattr(decretos_ley, "procesar", lambda: orden.append("decretos_ley"))

    principal.ejecutar(date(2026, 11, 16), date(2026, 11, 22))

    assert orden == ["congreso", "tramitacion", "senado", "votaciones_leyes", "decretos_ley", "exportar"]
    salida = capsys.readouterr().out
    assert "legislatura" in salida and "ConnectionError" in salida
