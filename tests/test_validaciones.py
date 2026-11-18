"""Pruebas de la capa 2 (sin Supabase). Ejecutar: python -m pytest tests  (o python tests/test_validaciones.py)"""
import sys
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from lib.reporte import detalle_mes, excel_reporte, resumen_por  # noqa: E402
from lib.validaciones import (COLUMNAS_PLANILLA, a_entero, a_fecha, cuotas_de_acuerdo, rut_valido,  # noqa: E402
                              validar_bloqueo, validar_cliente, validar_evento, validar_planilla)

HOY = date(2026, 11, 17)
REF = {  # igual a los datos de ejemplo de octubre
    "clientes": {"11111111-1": "ana", "15234876-2": "luis", "17654321-3": "carla", "9876543-3": "jorge",
                 "21543166-5": "millaray"},
    "casos": {"C-1234-2026": ("caso1", "ana"), "C-2045-2026": ("caso2", "jorge")},
    "cuotas": {("AC_001", n): (f"cuota{n}", "ana") for n in range(1, 11)},
    "existentes": {("ana", "2026-10-02", 100000)},
}


def filas_xlsx(nombre):
    d = pd.read_excel(RAIZ / "plantilla" / nombre, sheet_name="ingresos", dtype={"rut_cliente": str}).astype(object)
    return d.where(pd.notna(d), None)[COLUMNAS_PLANILLA].to_dict("records")


def test_rut():
    assert rut_valido("11.111.111-1") and rut_valido("9876543-3") and rut_valido("22333444-k")
    assert not rut_valido("22333444-1") and not rut_valido("abc")


def test_conversiones():
    assert a_entero("$100.000") == 100000 and a_entero(100000.0) == 100000 and a_entero(60000.5) is None
    assert a_fecha("05-11-2026") == date(2026, 11, 5) and a_fecha(46297) == date(2026, 10, 2)


def test_ejemplo_noviembre():
    validas, errores, resumen = validar_planilla(filas_xlsx("ejemplo_noviembre_con_errores.xlsx"), REF, HOY)
    assert len(resumen) == 9 and len(validas) == 3
    assert sum(v["monto"] for v in validas) == 225000
    por_fila = {e["fila"]: (e["columna"], e["mensaje"]) for e in errores}
    assert por_fila[4][0] == "rut_cliente" and "no encontrado" in por_fila[4][1]
    assert por_fila[5][0] == "monto"
    assert por_fila[6][0] == "materia"
    assert por_fila[7][0] == "numero_cuota"
    assert por_fila[8][0] == "fecha_ingreso"
    assert por_fila[9][0] == "medio_pago"
    assert validas[0]["id_cuota"] == "cuota3" and validas[1]["id_caso"] is None


def test_duplicado_y_otro_cliente():
    base = dict(zip(COLUMNAS_PLANILLA, [date(2026, 10, 2), "11111111-1", "Familia", "Juicio", None, None,
                                        "honorarios", 100000, None, None, "Transferencia", None]))
    _, e, _ = validar_planilla([base], REF, HOY)
    assert "duplicado" in e[0]["mensaje"]
    otro = {**base, "fecha_ingreso": date(2026, 11, 1), "rol_causa": "C-2045-2026"}
    _, e, _ = validar_planilla([otro], REF, HOY)
    assert e[0]["mensaje"] == "rol_causa pertenece a otro cliente"


def test_formularios():
    assert validar_cliente({"rut": "11111111-1", "nombre_completo": "Ana Pérez", "telefono": "+56 9 0000 0001",
                            "email": "ana@ejemplo.cl"}) == []
    assert len(validar_cliente({"rut": "1-1", "nombre_completo": "A", "telefono": "123", "email": "x"})) == 4
    e = validar_evento({"id_caso": "c", "tipo_evento": "audiencia", "fecha": HOY, "hora": None,
                        "modalidad": "online", "enlace": "http://x"})
    assert {c for c, _ in e} == {"Hora", "Enlace"}
    from datetime import time
    assert validar_bloqueo({"fecha_inicio": HOY, "fecha_fin": HOY, "hora_inicio": time(8), "hora_fin": time(10)})


def test_cuotas_y_reporte():
    c = cuotas_de_acuerdo(1000000, 3, date(2026, 1, 31))
    assert [x["monto_cuota"] for x in c] == [333333, 333333, 333334]
    assert [x["fecha_vencimiento"] for x in c] == ["2026-01-31", "2026-02-28", "2026-03-31"]
    ing = [{"fecha_ingreso": "2026-10-02", "monto": 100000, "concepto": "honorarios", "materia": "Familia",
            "cliente": {"nombre_completo": "Ana", "rut": "11111111-1"}},
           {"fecha_ingreso": "2026-10-12", "monto": 350000, "concepto": "consulta", "materia": "Penal",
            "cliente": {"nombre_completo": "Ana", "rut": "11111111-1"}},
           {"fecha_ingreso": "2026-11-01", "monto": 1, "concepto": "otro", "materia": "Otra", "cliente": {}}]
    d = detalle_mes(ing, date(2026, 10, 1), date(2026, 10, 31))
    assert len(d) == 2 and resumen_por(d, "concepto").iloc[0]["concepto"] == "consulta"
    assert excel_reporte(d, [], date(2026, 10, 1), date(2026, 10, 31))[:2] == b"PK"


if __name__ == "__main__":
    for nombre, f in list(globals().items()):
        if nombre.startswith("test_"):
            f()
            print("ok", nombre)
