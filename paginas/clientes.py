from datetime import date

import pandas as pd
import streamlit as st

from lib import db, ui
from lib.validaciones import TIPOS_SEGUIMIENTO, normalizar_rut, validar_cliente

u = ui.requiere_abogado()
st.title("Clientes y expedientes")

t_lista, t_nuevo = st.tabs(["Clientes", "Registrar cliente"])

with t_nuevo:
    st.caption("Para clientes que llegan sin reservar por el sitio. Los que reservan en línea se crean solos.")
    with st.form("nuevo_cliente", clear_on_submit=True):
        c1, c2 = st.columns(2)
        rut = c1.text_input("RUT *", placeholder="12345678-9")
        nombre = c2.text_input("Nombre completo *")
        tel = c1.text_input("Teléfono *", placeholder="+56 9 1234 5678")
        email = c2.text_input("Correo *")
        direccion = st.text_input("Dirección (opcional)")
        motivo = st.text_input("Motivo inicial (opcional)")
        if st.form_submit_button("Guardar cliente", type="primary"):
            d = {"rut": normalizar_rut(rut), "nombre_completo": nombre.strip(), "telefono": tel.strip(),
                 "email": email.strip(), "direccion": direccion.strip() or None, "motivo_inicial": motivo.strip() or None}
            errs = validar_cliente(d)
            if errs:
                ui.errores(errs)
            else:
                try:
                    db.insertar("cliente", d)
                    st.success(f"Cliente {d['nombre_completo']} registrado.")
                except Exception as e:
                    st.error(db.mensaje_error(e))

with t_lista:
    clientes = db.leer("cliente", orden="nombre_completo")
    buscar = st.text_input("Buscar por nombre o RUT", placeholder="Ej.: Ana o 11111111")
    if buscar:
        b = buscar.strip().lower().replace(".", "")
        clientes = [c for c in clientes if b in c["nombre_completo"].lower() or b in c["rut"].lower()]
    ui.tabla(clientes, {"nombre_completo": "Nombre", "rut": "RUT", "telefono": "Teléfono", "email": "Correo",
                        "motivo_inicial": "Motivo inicial"}, vacio="No se encontraron clientes.")
    if not clientes:
        st.stop()

    por_etiqueta = {f"{c['nombre_completo']} · {c['rut']}": c for c in clientes}
    elegido = st.selectbox("Abrir ficha de", list(por_etiqueta))
    c = por_etiqueta[elegido]
    idc = c["id_cliente"]

    st.divider()
    st.header(c["nombre_completo"])
    f_datos, f_casos, f_seg, f_tareas, f_pagos = st.tabs(["Datos", "Casos", "Seguimiento", "Tareas", "Pagos"])

    with f_datos:
        with st.form("editar_cliente"):
            c1, c2 = st.columns(2)
            c1.text_input("RUT", c["rut"], disabled=True, help="El RUT no se modifica")
            nombre = c2.text_input("Nombre completo *", c["nombre_completo"])
            tel = c1.text_input("Teléfono *", c["telefono"])
            email = c2.text_input("Correo *", c["email"])
            direccion = st.text_input("Dirección", c.get("direccion") or "")
            if st.form_submit_button("Guardar cambios"):
                d = {"rut": c["rut"], "nombre_completo": nombre.strip(), "telefono": tel.strip(), "email": email.strip()}
                errs = validar_cliente(d)
                if errs:
                    ui.errores(errs)
                else:
                    try:
                        db.actualizar("cliente", "id_cliente", idc, {**d, "direccion": direccion.strip() or None})
                        st.success("Datos actualizados.")
                    except Exception as e:
                        st.error(db.mensaje_error(e))

    casos = db.leer("caso", orden="fecha_inicio", id_cliente=idc)
    with f_casos:
        ui.tabla([{**k, "fecha_inicio": ui.fecha_corta(k["fecha_inicio"])} for k in casos],
                 {"rol_causa": "Rol", "materia": "Materia", "tribunal": "Tribunal", "fecha_inicio": "Inicio",
                  "estado": "Estado", "descripcion": "Descripción"}, vacio="Este cliente no tiene casos. Créelo en «Casos».")

    with f_seg:
        with st.form("nuevo_seg", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            tipo = c1.selectbox("Tipo *", TIPOS_SEGUIMIENTO, format_func=lambda t: t.replace("_", " ").capitalize())
            fecha = c2.date_input("Fecha *", date.today(), format="DD-MM-YYYY")
            casos_op = {"(sin caso)": None} | {k["rol_causa"]: k["id_caso"] for k in casos}
            caso = c3.selectbox("Caso", list(casos_op))
            detalle = st.text_area("Detalle *")
            if st.form_submit_button("Agregar al expediente", type="primary"):
                if not detalle.strip():
                    ui.errores([("Detalle", "El detalle no puede quedar vacío")])
                else:
                    try:
                        db.insertar("seguimiento", {"id_cliente": idc, "id_caso": casos_op[caso], "id_usuario": u["id"],
                                                    "tipo": tipo, "fecha": fecha, "detalle": detalle.strip()})
                        st.success("Registro agregado.")
                    except Exception as e:
                        st.error(db.mensaje_error(e))
        seg = db.leer("seguimiento", "tipo,fecha,detalle,caso(rol_causa)", orden="fecha", desc=True, id_cliente=idc)
        ui.tabla([{"fecha": ui.fecha_corta(s["fecha"]), "tipo": s["tipo"].replace("_", " "),
                   "caso": (s.get("caso") or {}).get("rol_causa"), "detalle": s["detalle"]} for s in seg],
                 {"fecha": "Fecha", "tipo": "Tipo", "caso": "Caso", "detalle": "Detalle"}, vacio="Sin registros aún.")

    with f_tareas:
        with st.form("nueva_tarea", clear_on_submit=True):
            c1, c2 = st.columns([3, 1])
            desc = c1.text_input("Tarea *")
            limite = c2.date_input("Fecha límite", None, format="DD-MM-YYYY")
            if st.form_submit_button("Agregar tarea"):
                if not desc.strip():
                    ui.errores([("Tarea", "Describa la tarea")])
                else:
                    try:
                        db.insertar("tarea", {"id_cliente": idc, "descripcion": desc.strip(), "fecha_limite": limite})
                        st.success("Tarea agregada.")
                    except Exception as e:
                        st.error(db.mensaje_error(e))
        tareas = db.leer("tarea", orden="fecha_limite", id_cliente=idc)
        if tareas:
            editado = st.data_editor(
                pd.DataFrame([{"Hecha": t["estado"] == "hecha", "Tarea": t["descripcion"],
                               "Límite": ui.fecha_corta(t["fecha_limite"])} for t in tareas]),
                disabled=["Tarea", "Límite"], hide_index=True, key="ed_tareas")
            if st.button("Guardar tareas"):
                for orig, hecha in zip(tareas, editado["Hecha"].tolist()):
                    estado = "hecha" if hecha else "pendiente"
                    if estado != orig["estado"]:
                        db.actualizar("tarea", "id_tarea", orig["id_tarea"], {"estado": estado})
                st.success("Tareas actualizadas.")
        else:
            st.info("Sin tareas.")

    with f_pagos:
        pagos = db.leer("ingreso", "fecha_ingreso,concepto,materia,monto,medio_pago,observaciones",
                        orden="fecha_ingreso", desc=True, id_cliente=idc)
        st.metric("Total pagado", ui.clp(sum(p["monto"] for p in pagos)))
        ui.tabla([{**p, "fecha_ingreso": ui.fecha_corta(p["fecha_ingreso"]), "monto": ui.clp(p["monto"])} for p in pagos],
                 {"fecha_ingreso": "Fecha", "concepto": "Concepto", "materia": "Materia", "monto": "Monto",
                  "medio_pago": "Medio de pago", "observaciones": "Observaciones"}, vacio="Sin pagos registrados.")
