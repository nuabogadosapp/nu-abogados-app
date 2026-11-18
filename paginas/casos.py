from datetime import date

import streamlit as st

from lib import db, ui
from lib.validaciones import ESTADOS_CASO, MATERIAS, validar_caso

ui.requiere_abogado()
st.title("Casos")

casos = db.leer("caso", "*,cliente(nombre_completo,rut)", orden="fecha_inicio", desc=True)
t_lista, t_nuevo = st.tabs(["Listado", "Nuevo caso"])

with t_nuevo:
    clientes = ui.opciones_clientes()
    with st.form("nuevo_caso", clear_on_submit=True):
        cliente = st.selectbox("Cliente *", list(clientes), index=None, placeholder="Seleccione un cliente")
        c1, c2 = st.columns(2)
        rol = c1.text_input("Rol de la causa *", placeholder="C-1234-2026")
        materia = c2.selectbox("Materia *", MATERIAS, index=None, placeholder="Seleccione")
        tribunal = c1.text_input("Tribunal", placeholder="Juzgado de Familia")
        inicio = c2.date_input("Fecha de inicio *", date.today(), format="DD-MM-YYYY")
        desc = st.text_area("Descripción")
        if st.form_submit_button("Crear caso", type="primary"):
            d = {"id_cliente": clientes.get(cliente), "rol_causa": rol.strip().upper(), "materia": materia,
                 "tribunal": tribunal.strip() or None, "fecha_inicio": inicio, "descripcion": desc.strip() or None}
            errs = validar_caso(d, {k["rol_causa"].upper() for k in casos})
            if errs:
                ui.errores(errs)
            else:
                try:
                    db.insertar("caso", d)
                    st.success(f"Caso {d['rol_causa']} creado.")
                except Exception as e:
                    st.error(db.mensaje_error(e))

with t_lista:
    c1, c2 = st.columns(2)
    estados = c1.multiselect("Estado", ESTADOS_CASO, default=["activo", "suspendido"])
    materias = c2.multiselect("Materia", MATERIAS)
    vis = [k for k in casos if k["estado"] in estados and (not materias or k["materia"] in materias)]
    ui.tabla([{**k, "cliente": k["cliente"]["nombre_completo"], "fecha_inicio": ui.fecha_corta(k["fecha_inicio"])} for k in vis],
             {"rol_causa": "Rol", "cliente": "Cliente", "materia": "Materia", "tribunal": "Tribunal",
              "fecha_inicio": "Inicio", "estado": "Estado"}, vacio="No hay casos con esos filtros.")
    if vis:
        etiquetas = {f"{k['rol_causa']} · {k['cliente']['nombre_completo']}": k for k in vis}
        with st.form("estado_caso"):
            c1, c2 = st.columns([3, 1])
            sel = c1.selectbox("Caso", list(etiquetas))
            nuevo = c2.selectbox("Nuevo estado", ESTADOS_CASO)
            if st.form_submit_button("Cambiar estado"):
                try:
                    db.actualizar("caso", "id_caso", etiquetas[sel]["id_caso"], {"estado": nuevo})
                    st.success("Estado del caso actualizado.")
                    st.rerun()
                except Exception as e:
                    st.error(db.mensaje_error(e))
