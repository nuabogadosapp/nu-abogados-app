"""Reportes (Pantalla 6 de 6): filtros → indicadores → descarga del reporte en Excel."""
from datetime import date

import streamlit as st

from lib import db, ui
from lib.reporte import detalle_mes, excel_reporte, rango_mes, resumen_por

ui.requiere_abogado()
hoy = date.today()
st.title("Reportes")

ingresos = db.leer("ingreso", "*,cliente(nombre_completo,rut),caso(rol_causa)")
cuotas = db.leer("v_control_cuotas", "*", orden="fecha_vencimiento")

meses = sorted({(int(i["fecha_ingreso"][:4]), int(i["fecha_ingreso"][5:7])) for i in ingresos} | {(hoy.year, hoy.month)},
               reverse=True)
c1, c2, c3 = st.columns(3)
anio, mes = c1.selectbox("Mes", meses, format_func=lambda am: f"{ui.MESES[am[1] - 1].capitalize()} {am[0]}")
desde, hasta = rango_mes(anio, mes)
d = detalle_mes(ingresos, desde, hasta)
materias = c2.multiselect("Materia", sorted(d["materia"].dropna().unique()))
conceptos = c3.multiselect("Concepto", sorted(d["concepto"].dropna().unique()))
if materias:
    d = d[d["materia"].isin(materias)]
if conceptos:
    d = d[d["concepto"].isin(conceptos)]

if d.empty:
    st.info("Sin ingresos registrados para este mes y filtros.")
    st.stop()

ant_desde, ant_hasta = rango_mes(anio - (mes == 1), 12 if mes == 1 else mes - 1)
total_ant = int(detalle_mes(ingresos, ant_desde, ant_hasta)["monto"].sum())
total = int(d["monto"].sum())
vencidas = [c for c in cuotas if c["estado_calculado"] == "vencida"]

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total del mes", ui.clp(total), border=True,
          delta=(ui.clp(total - total_ant) + " vs. mes anterior") if total_ant else None)
k2.metric("Cantidad de ingresos", len(d), border=True)
k3.metric("Ticket promedio", ui.clp(total / len(d)), border=True)
k4.metric("Saldo vencido en cuotas", ui.clp(sum(c["saldo_cuota"] for c in vencidas)), border=True)

g1, g2 = st.columns(2, gap="large")
with g1:
    st.markdown("**Ingresos por concepto**")
    st.bar_chart(resumen_por(d, "concepto"), x="concepto", y="monto", horizontal=True, x_label="Monto ($)", y_label="")
with g2:
    st.markdown("**Ingresos por materia**")
    st.bar_chart(resumen_por(d, "materia"), x="materia", y="monto", horizontal=True, x_label="Monto ($)", y_label="")

st.markdown("**Detalle del mes**")
vista = d.copy()
vista["fecha_ingreso"] = vista["fecha_ingreso"].map(ui.fecha_corta)
vista["monto"] = vista["monto"].map(ui.clp)
st.dataframe(vista.rename(columns={"fecha_ingreso": "Fecha", "nombre_completo": "Cliente", "rut_cliente": "RUT",
                                   "rol_causa": "Rol", "materia": "Materia", "tipo_gestion": "Gestión",
                                   "concepto": "Concepto", "medio_pago": "Medio de pago", "monto": "Monto",
                                   "origen": "Origen"}),
             hide_index=True, width="stretch")

st.download_button("Descargar reporte (.xlsx)", excel_reporte(d, cuotas, desde, hasta),
                   f"reporte_ingresos_{anio}-{mes:02d}.xlsx", type="primary", icon=":material/download:")
st.caption("El archivo trae tres hojas: resumen (indicadores y totales por concepto, materia y medio de pago), "
           "detalle (cada ingreso) y cuotas (estado de cada cuota).")
