from datetime import date

import streamlit as st

from lib import db, ui
from lib.validaciones import ESTADOS_EVENTO, MODALIDADES, TIPOS_EVENTO, validar_evento

ui.requiere_abogado()
hoy = date.today()
st.title("Audiencias y fechas")

t_nuevo, t_lista = st.tabs(["Registrar", "Calendario"])

with t_nuevo:
    casos = ui.opciones_casos(solo_activos=True)
    if not casos:
        st.info("Primero cree un caso activo en «Casos».")
    else:
        # Fuera del formulario para que los campos cambien según tipo y modalidad
        c1, c2 = st.columns(2)
        tipo = c1.selectbox("Tipo *", TIPOS_EVENTO, format_func=lambda t: t.replace("_", " ").capitalize())
        modalidad = c2.selectbox("Modalidad", [None] + MODALIDADES,
                                 format_func=lambda m: "No aplica" if m is None else m.capitalize())
        with st.form("evento", clear_on_submit=True):
            caso = st.selectbox("Caso *", list(casos), index=None, placeholder="Seleccione el caso")
            c1, c2 = st.columns(2)
            fecha = c1.date_input("Fecha *", hoy, format="DD-MM-YYYY")
            hora = c2.time_input("Hora" + (" *" if tipo == "audiencia" else ""), value=None, step=900)
            lugar = st.text_input("Lugar (tribunal y sala)" + (" *" if modalidad == "presencial" else ""),
                                  disabled=modalidad == "online")
            enlace = st.text_input("Enlace" + (" *" if modalidad == "online" else ""), placeholder="https://",
                                   disabled=modalidad != "online")
            desc = st.text_area("Descripción")
            if st.form_submit_button("Guardar", type="primary"):
                d = {"id_caso": casos.get(caso), "tipo_evento": tipo, "fecha": fecha, "hora": hora,
                     "modalidad": modalidad, "lugar": lugar.strip() or None if modalidad != "online" else None,
                     "enlace": enlace.strip() or None if modalidad == "online" else None,
                     "descripcion": desc.strip() or None}
                errs = validar_evento(d)
                if fecha < hoy:
                    errs.append(("Fecha", "La fecha no puede ser anterior a hoy"))
                if errs:
                    ui.errores(errs)
                else:
                    try:
                        db.insertar("evento_legal", d)
                        st.success(f"{tipo.replace('_', ' ').capitalize()} registrada para el {ui.fecha_larga(fecha)}.")
                    except Exception as e:
                        st.error(db.mensaje_error(e))

with t_lista:
    eventos = db.leer("evento_legal", "*,caso(rol_causa,cliente(nombre_completo))", orden="fecha")
    c1, c2 = st.columns(2)
    solo_futuros = c1.toggle("Solo desde hoy", value=True)
    estados = c2.multiselect("Estado", ESTADOS_EVENTO, default=["pendiente"])
    vis = [e for e in eventos if e["estado"] in estados and (not solo_futuros or ui.a_date(e["fecha"]) >= hoy)]
    ui.tabla([{"fecha": ui.fecha_larga(e["fecha"]), "hora": ui.hora(e["hora"]), "tipo": e["tipo_evento"].replace("_", " "),
               "rol": e["caso"]["rol_causa"], "cliente": e["caso"]["cliente"]["nombre_completo"],
               "lugar": e["lugar"] or e["enlace"] or "", "estado": e["estado"]} for e in vis],
             {"fecha": "Fecha", "hora": "Hora", "tipo": "Tipo", "rol": "Rol", "cliente": "Cliente",
              "lugar": "Lugar / enlace", "estado": "Estado"}, vacio="Sin eventos con esos filtros.")
    if vis:
        etiquetas = {f"{ui.fecha_corta(e['fecha'])} {ui.hora(e['hora'])} · {e['tipo_evento']} · {e['caso']['rol_causa']}": e
                     for e in vis}
        with st.form("estado_evento"):
            c1, c2 = st.columns([3, 1])
            sel = c1.selectbox("Evento", list(etiquetas))
            nuevo = c2.selectbox("Nuevo estado", ESTADOS_EVENTO)
            if st.form_submit_button("Cambiar estado"):
                try:
                    db.actualizar("evento_legal", "id_evento", etiquetas[sel]["id_evento"], {"estado": nuevo})
                    st.success("Estado actualizado.")
                    st.rerun()
                except Exception as e:
                    st.error(db.mensaje_error(e))
