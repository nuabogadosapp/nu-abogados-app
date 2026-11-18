"""Carga de la planilla de ingresos (Pantalla 5 de 6): subir → vista previa → reporte de errores → guardar válidas."""
from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st

from lib import db, ui
from lib.validaciones import (COLUMNAS_PLANILLA, CONCEPTOS, MATERIAS, MEDIOS_PAGO, TIPOS_GESTION,
                              validar_planilla)

ui.requiere_abogado()
hoy = date.today()
st.title("Ingresos")

t_carga, t_manual, t_hist = st.tabs(["Cargar planilla", "Registro manual", "Historial"])


def leer_planilla(archivo) -> tuple[list[dict] | None, str | None]:
    try:
        libro = pd.ExcelFile(archivo, engine="openpyxl")
    except Exception:
        return None, "No se pudo abrir el archivo. Debe ser un Excel (.xlsx) descargado de la planilla de ingresos."
    hoja = "ingresos" if "ingresos" in libro.sheet_names else libro.sheet_names[0]
    datos = libro.parse(hoja, dtype={"rut_cliente": str, "rol_causa": str, "id_acuerdo": str})
    datos.columns = [str(c).strip().lower() for c in datos.columns]
    faltan = [c for c in COLUMNAS_PLANILLA if c not in datos.columns]
    if faltan:
        msg = f"A la hoja «{hoja}» le faltan columnas: {', '.join(faltan)}."
        if len(datos.columns) <= 6:
            msg += " Parece la versión antigua de 5 columnas; use la plantilla de 12 columnas."
        return None, msg
    datos = datos[COLUMNAS_PLANILLA].astype(object)
    datos = datos.where(pd.notna(datos), None)
    return datos.to_dict("records"), None


def a_excel(hojas: dict[str, pd.DataFrame]) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for nombre, d in hojas.items():
            d.to_excel(w, sheet_name=nombre, index=False)
    return buf.getvalue()


# ------------------------------------------------------------- carga
with t_carga:
    st.caption("Descargue la hoja «ingresos» como Excel (Archivo → Descargar → .xlsx) y súbala aquí. "
               "Nada se guarda hasta que confirme.")
    with open("plantilla/plantilla_ingresos.xlsx", "rb") as f:
        st.download_button("Descargar plantilla vacía (12 columnas)", f.read(), "plantilla_ingresos.xlsx",
                           icon=":material/download:")
    archivo = st.file_uploader("Planilla de ingresos (.xlsx)", type=["xlsx"])

    if archivo is not None:
        clave = f"{archivo.name}-{archivo.size}"
        if st.session_state.get("carga_clave") != clave:
            filas, problema = leer_planilla(archivo)
            st.session_state.carga_clave = clave
            st.session_state.carga_guardada = False
            if problema:
                st.session_state.carga = {"problema": problema}
            else:
                ref = db.referencias_planilla()
                validas, errores, resumen = validar_planilla(filas, ref, hoy)
                for r in resumen:
                    r["cliente"] = ref["nombres"].get(ref["clientes"].get(r["rut_cliente"]), "")
                st.session_state.carga = {"validas": validas, "errores": errores, "resumen": resumen}
        carga = st.session_state.carga

        if "problema" in carga:
            st.error(carga["problema"])
        elif not carga["resumen"]:
            st.warning("La planilla no tiene filas con datos.")
        else:
            validas, errores, resumen = carga["validas"], carga["errores"], carga["resumen"]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Filas leídas", len(resumen), border=True)
            c2.metric("Válidas", len(validas), border=True)
            c3.metric("Con error", len(resumen) - len(validas), border=True)
            c4.metric("Monto válido", ui.clp(sum(v["monto"] for v in validas)), border=True)

            st.subheader("Vista previa")
            vista = pd.DataFrame(resumen)
            vista["fecha_ingreso"] = vista["fecha_ingreso"].map(ui.fecha_corta)
            vista["monto"] = vista["monto"].map(lambda m: ui.clp(m) if m else "")
            st.dataframe(vista[["fila", "fecha_ingreso", "rut_cliente", "cliente", "monto", "estado", "detalle"]]
                         .rename(columns={"fila": "Fila", "fecha_ingreso": "Fecha", "rut_cliente": "RUT",
                                          "cliente": "Cliente", "monto": "Monto", "estado": "Estado", "detalle": "Detalle"}),
                         hide_index=True, width="stretch")

            if errores:
                st.subheader("Reporte de errores")
                rep = pd.DataFrame(errores).rename(columns={"fila": "Fila", "columna": "Columna", "valor": "Valor",
                                                            "mensaje": "Mensaje"})
                st.dataframe(rep, hide_index=True, width="stretch")
                st.download_button("Descargar reporte de errores", a_excel({"errores": rep}),
                                   f"reporte_errores_{hoy.isoformat()}.xlsx", icon=":material/download:")
                st.caption("Corrija esas filas en la planilla y vuelva a subirla. Las filas ya guardadas se "
                           "detectan como duplicadas y no se cargan dos veces.")

            if st.session_state.carga_guardada:
                st.success("Las filas válidas ya se guardaron. Suba otra planilla para continuar.")
            elif validas:
                if st.button(f"Guardar {len(validas)} filas válidas en Supabase", type="primary"):
                    try:
                        db.insertar("ingreso", validas)
                        db.sincronizar_estado_cuotas([v["id_cuota"] for v in validas if v["id_cuota"]])
                    except Exception as e:
                        st.error(db.mensaje_error(e) + " No se guardó ninguna fila.")
                    else:
                        st.session_state.carga_guardada = True
                        st.success(f"Se guardaron {len(validas)} ingresos por {ui.clp(sum(v['monto'] for v in validas))}."
                                   + (f" {len(resumen) - len(validas)} filas quedaron fuera por errores." if errores else ""))
            else:
                st.warning("No hay filas válidas para guardar.")

# ------------------------------------------------------------ manual
with t_manual:
    st.caption("Para un pago puntual sin pasar por la planilla. Se aplican las mismas reglas de la carga.")
    ref = db.referencias_planilla()
    ruts = {f"{ref['nombres'][idc]} · {rut}": rut for rut, idc in ref["clientes"].items()}
    with st.form("ingreso_manual", clear_on_submit=True):
        cliente = st.selectbox("Cliente *", sorted(ruts), index=None, placeholder="Seleccione un cliente")
        c1, c2, c3 = st.columns(3)
        fecha = c1.date_input("Fecha *", hoy, max_value=hoy, format="DD-MM-YYYY")
        monto = c2.number_input("Monto *", min_value=1, step=1000, value=None, placeholder="100000")
        medio = c3.selectbox("Medio de pago *", MEDIOS_PAGO, index=None, placeholder="Seleccione")
        materia = c1.selectbox("Materia *", MATERIAS, index=None, placeholder="Seleccione")
        gestion = c2.selectbox("Tipo de gestión *", TIPOS_GESTION, index=None, placeholder="Seleccione")
        concepto = c3.selectbox("Concepto *", CONCEPTOS, index=None, placeholder="Seleccione")
        rol = c1.text_input("Rol de la causa (opcional)")
        acuerdo = c2.text_input("Acuerdo de pago (opcional)", placeholder="AC_001")
        ncuota = c3.number_input("N° de cuota (opcional)", min_value=1, step=1, value=None)
        obs = st.text_input("Observaciones")
        if st.form_submit_button("Guardar ingreso", type="primary"):
            fila = {"fecha_ingreso": fecha, "rut_cliente": ruts.get(cliente), "materia": materia,
                    "tipo_gestion": gestion, "tribunal": None, "rol_causa": rol, "concepto": concepto,
                    "monto": monto, "id_acuerdo": acuerdo, "numero_cuota": ncuota, "medio_pago": medio,
                    "observaciones": obs}
            validas, errores, _ = validar_planilla([fila], ref, hoy)
            if errores:
                ui.errores([(e["columna"], e["mensaje"]) for e in errores])
            else:
                try:
                    db.insertar("ingreso", [{**validas[0], "origen": "manual"}])
                    db.sincronizar_estado_cuotas([validas[0]["id_cuota"]] if validas[0]["id_cuota"] else [])
                    st.success(f"Ingreso de {ui.clp(monto)} guardado.")
                except Exception as e:
                    st.error(db.mensaje_error(e))

# ----------------------------------------------------------- historial
with t_hist:
    ingresos = db.leer("ingreso", "*,cliente(nombre_completo,rut),caso(rol_causa)", orden="fecha_ingreso", desc=True)
    c1, c2 = st.columns(2)
    desde = c1.date_input("Desde", hoy.replace(day=1), format="DD-MM-YYYY", key="h_desde")
    hasta = c2.date_input("Hasta", hoy, format="DD-MM-YYYY", key="h_hasta")
    vis = [i for i in ingresos if desde <= ui.a_date(i["fecha_ingreso"]) <= hasta]
    st.metric("Total del período", ui.clp(sum(i["monto"] for i in vis)), f"{len(vis)} ingresos", delta_color="off")
    ui.tabla([{"fecha": ui.fecha_corta(i["fecha_ingreso"]), "cliente": i["cliente"]["nombre_completo"],
               "rol": (i.get("caso") or {}).get("rol_causa"), "materia": i["materia"], "gestion": i["tipo_gestion"],
               "concepto": i["concepto"], "monto": ui.clp(i["monto"]), "medio": i["medio_pago"], "origen": i["origen"]}
              for i in vis],
             {"fecha": "Fecha", "cliente": "Cliente", "rol": "Rol", "materia": "Materia", "gestion": "Gestión",
              "concepto": "Concepto", "monto": "Monto", "medio": "Medio de pago", "origen": "Origen"},
             vacio="Sin ingresos en el período.")
