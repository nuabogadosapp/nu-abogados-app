"""Genera plantilla_ingresos.xlsx (vacía) y ejemplo_noviembre_con_errores.xlsx (para la demo).

Ejecutar desde la carpeta del proyecto:  python plantilla/generar_plantillas.py
"""
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.validaciones import (COLUMNAS_PLANILLA, CONCEPTOS, MATERIAS, MEDIOS_PAGO,  # noqa: E402
                              TIPOS_GESTION)

AQUI = Path(__file__).resolve().parent
AZUL = PatternFill("solid", fgColor="1F3A5F")
GRIS = PatternFill("solid", fgColor="E8EDF3")

REGLAS = [
    ("fecha_ingreso", "Sí", "INGRESO.fecha_ingreso", "Fecha válida, no futura", "fecha_ingreso no puede ser una fecha futura"),
    ("rut_cliente", "Sí", "CLIENTE.rut → INGRESO.id_cliente", "RUT válido y registrado en CLIENTE",
     "RUT no encontrado en CLIENTE: registre primero al cliente"),
    ("materia", "Sí", "INGRESO.materia", "Lista: " + ", ".join(MATERIAS), "materia debe ser una de: …"),
    ("tipo_gestion", "Sí", "INGRESO.tipo_gestion", "Lista: " + ", ".join(TIPOS_GESTION), "tipo_gestion debe ser una de: …"),
    ("tribunal", "No", "(referencia; el tribunal vive en CASO)", "Texto libre", "—"),
    ("rol_causa", "No", "CASO.rol_causa → INGRESO.id_caso", "Debe existir y ser del mismo cliente",
     "rol_causa no existe en CASO"),
    ("concepto", "Sí", "INGRESO.concepto", "Lista: " + ", ".join(CONCEPTOS), "concepto debe ser uno de: …"),
    ("monto", "Sí", "INGRESO.monto", "Entero mayor que 0, sin decimales", "monto debe ser mayor que 0"),
    ("id_acuerdo", "No*", "ACUERDO_PAGO.id_acuerdo", "Junto con numero_cuota", "id_acuerdo es obligatorio si se indica numero_cuota"),
    ("numero_cuota", "No*", "CUOTA.numero_cuota → INGRESO.id_cuota", "La cuota debe existir en ese acuerdo",
     "la cuota N no existe en el acuerdo AC_…"),
    ("medio_pago", "Sí", "INGRESO.medio_pago", "Lista: " + ", ".join(MEDIOS_PAGO), "medio_pago debe ser uno de: …"),
    ("observaciones", "No", "INGRESO.observaciones", "Texto libre", "—"),
]


def libro(filas: list[list]) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "ingresos"
    ws.append(COLUMNAS_PLANILLA)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), AZUL
    for f in filas:
        ws.append(f)
    anchos = [14, 14, 15, 24, 20, 14, 12, 11, 11, 13, 14, 34]
    for i, a in enumerate(anchos):
        ws.column_dimensions[chr(65 + i)].width = a
    for celda in ws["A"][1:]:
        celda.number_format = "DD-MM-YYYY"
    for celda in ws["H"][1:]:
        celda.number_format = "#,##0"
    ws.freeze_panes = "A2"

    li = wb.create_sheet("listas")
    for col, (titulo, valores) in enumerate([("materia", MATERIAS), ("tipo_gestion", TIPOS_GESTION),
                                             ("concepto", CONCEPTOS), ("medio_pago", MEDIOS_PAGO)], 1):
        li.cell(1, col, titulo).font = Font(bold=True)
        for r, v in enumerate(valores, 2):
            li.cell(r, col, v)
    for letra, col_lista, n in [("C", "A", len(MATERIAS)), ("D", "B", len(TIPOS_GESTION)),
                                ("G", "C", len(CONCEPTOS)), ("K", "D", len(MEDIOS_PAGO))]:
        dv = DataValidation(type="list", formula1=f"=listas!${col_lista}$2:${col_lista}${n + 1}", allow_blank=True,
                            showErrorMessage=True, errorTitle="Valor no permitido", error="Elija un valor de la lista.")
        dv.add(f"{letra}2:{letra}1000")
        ws.add_data_validation(dv)
    dv = DataValidation(type="whole", operator="greaterThan", formula1="0", showErrorMessage=True,
                        errorTitle="Monto inválido", error="monto debe ser un entero mayor que 0")
    dv.add("H2:H1000")
    ws.add_data_validation(dv)
    dv = DataValidation(type="date", operator="lessThanOrEqual", formula1="TODAY()", showErrorMessage=True,
                        errorTitle="Fecha inválida", error="fecha_ingreso debe ser una fecha no futura")
    dv.add("A2:A1000")
    ws.add_data_validation(dv)

    ins = wb.create_sheet("reglas")
    ins.append(["columna", "obligatoria", "destino en Supabase", "regla (capa 1 planilla / capa 2 app)",
                "mensaje de error en la app"])
    for c in ins[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), AZUL
    for r in REGLAS:
        ins.append(list(r))
    ins.append([])
    ins.append(["* id_acuerdo y numero_cuota van juntos o ambos vacíos. «No aplica» o «Vacio» se leen como vacío."])
    for i, a in enumerate([16, 12, 36, 60, 52]):
        ins.column_dimensions[chr(65 + i)].width = a
    for row in ins.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    return wb


libro([]).save(AQUI / "plantilla_ingresos.xlsx")

ejemplo = [
    # válida: cuota 3 de AC_001
    [date(2026, 11, 5), "11111111-1", "Familia", "Juicio", "Juzgado de Familia", "C-1234-2026", "honorarios", 100000,
     "AC_001", 3, "Transferencia", "Cuota 3 honorarios"],
    # válida: usa «No aplica» y «Vacio» como en la planilla original
    [date(2026, 11, 6), "15234876-2", "Civil", "Consulta jurídica", "No aplica", "No aplica", "consulta", 40000,
     "Vacio", "Vacio", "Efectivo", "Consulta civil"],
    # error: RUT no registrado
    [date(2026, 11, 9), "22333444-K", "Laboral", "Consulta jurídica", None, None, "consulta", 40000, None, None,
     "Efectivo", "Cliente sin registrar"],
    # error: monto con decimales
    [date(2026, 11, 10), "17654321-3", "Comercial", "Redacción de documentos", None, None, "Honorarios", 60000.5,
     None, None, "Efectivo", "Monto mal digitado"],
    # error: materia fuera de lista
    [date(2026, 11, 12), "9876543-3", "Tributario", "Audiencia", None, "C-2045-2026", "trámite", 85000, None, None,
     "Tarjeta", "Materia no válida"],
    # error: cuota que no existe
    [date(2026, 11, 13), "11111111-1", "Familia", "Juicio", None, "C-1234-2026", "honorarios", 100000, "AC_001", 15,
     "Transferencia", "Cuota inexistente"],
    # error: fecha futura
    [date(2027, 1, 10), "21543166-5", "Administrativo", "Trámite extrajudicial", None, None, "otro", 85000, None, None,
     "Otro", "Fecha futura"],
    # error: medio de pago fuera de lista
    [date(2026, 11, 16), "21543166-5", "Administrativo", "Trámite extrajudicial", None, None, "otro", 45000, None, None,
     "Cheque", "Medio no permitido"],
    # válida
    [date(2026, 11, 16), "9876543-3", "Otra", "Audiencia", "Por confirmar", "C-2045-2026", "trámite", 85000, None, None,
     "Tarjeta", "Gestión de audiencia"],
]
libro(ejemplo).save(AQUI / "ejemplo_noviembre_con_errores.xlsx")
print("Plantillas generadas en", AQUI)
