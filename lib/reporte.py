"""Arma el reporte mensual (planilla de salida). Sin Streamlit, para poder probarlo."""
from __future__ import annotations

import calendar
from datetime import date
from io import BytesIO

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


def rango_mes(anio: int, mes: int) -> tuple[date, date]:
    return date(anio, mes, 1), date(anio, mes, calendar.monthrange(anio, mes)[1])


def detalle_mes(ingresos: list[dict], desde: date, hasta: date) -> pd.DataFrame:
    filas = []
    for i in ingresos:
        f = date.fromisoformat(str(i["fecha_ingreso"])[:10])
        if desde <= f <= hasta:
            filas.append({
                "fecha_ingreso": f,
                "nombre_completo": (i.get("cliente") or {}).get("nombre_completo"),
                "rut_cliente": (i.get("cliente") or {}).get("rut"),
                "rol_causa": (i.get("caso") or {}).get("rol_causa"),
                "materia": i.get("materia"), "tipo_gestion": i.get("tipo_gestion"),
                "concepto": i.get("concepto"), "medio_pago": i.get("medio_pago"),
                "monto": int(i["monto"]), "origen": i.get("origen"),
            })
    d = pd.DataFrame(filas, columns=["fecha_ingreso", "nombre_completo", "rut_cliente", "rol_causa", "materia",
                                     "tipo_gestion", "concepto", "medio_pago", "monto", "origen"])
    return d.sort_values("fecha_ingreso").reset_index(drop=True)


def resumen_por(d: pd.DataFrame, campo: str) -> pd.DataFrame:
    if d.empty:
        return pd.DataFrame(columns=[campo, "monto", "cantidad", "porcentaje"])
    r = d.groupby(campo, as_index=False).agg(monto=("monto", "sum"), cantidad=("monto", "size"))
    r = r.sort_values("monto", ascending=False)
    r["porcentaje"] = (r["monto"] / r["monto"].sum() * 100).round(1)
    return r.reset_index(drop=True)


def excel_reporte(d: pd.DataFrame, cuotas: list[dict], desde: date, hasta: date) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        cab = pd.DataFrame({"Indicador": ["Período", "Total del mes", "Cantidad de ingresos", "Ticket promedio",
                                          "Cuotas vencidas", "Saldo vencido"],
                            "Valor": [f"{desde:%d-%m-%Y} a {hasta:%d-%m-%Y}", int(d["monto"].sum()), len(d),
                                      int(d["monto"].mean()) if len(d) else 0,
                                      sum(c["estado_calculado"] == "vencida" for c in cuotas),
                                      int(sum(c["saldo_cuota"] for c in cuotas if c["estado_calculado"] == "vencida"))]})
        cab.to_excel(w, sheet_name="resumen", index=False)
        fila = len(cab) + 3
        for campo in ("concepto", "materia", "medio_pago"):
            r = resumen_por(d, campo)
            r.to_excel(w, sheet_name="resumen", index=False, startrow=fila)
            fila += len(r) + 3
        d.to_excel(w, sheet_name="detalle", index=False)
        c = pd.DataFrame(cuotas)
        if not c.empty:
            c = c[["id_acuerdo", "nombre_completo", "numero_cuota", "fecha_vencimiento", "monto_cuota",
                   "monto_pagado", "saldo_cuota", "estado_calculado"]]
        c.to_excel(w, sheet_name="cuotas", index=False)
        cabecera = PatternFill("solid", fgColor="1F3A5F")
        for ws in w.book.worksheets:
            for row in ws.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value in (
                            "Indicador", "Valor", "concepto", "materia", "medio_pago", "monto", "cantidad",
                            "porcentaje") or cell.row == 1:
                        if cell.value is not None:
                            cell.font = Font(bold=True, color="FFFFFF")
                            cell.fill = cabecera
                    if isinstance(cell.value, int) and not isinstance(cell.value, bool) and cell.value >= 1000:
                        cell.number_format = '"$"#,##0'
            for i, col in enumerate(ws.columns, 1):
                ancho = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                ws.column_dimensions[get_column_letter(i)].width = min(max(ancho + 2, 10), 45)
    return buf.getvalue()
