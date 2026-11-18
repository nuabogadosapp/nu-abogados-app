from datetime import date, time, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import ESTADOS_REUNION, validar_bloqueo

u = ui.requiere_abogado()
hoy = date.today()
st.title("Citas y disponibilidad")

t_citas, t_bloqueos, t_bloques = st.tabs(["Citas", "Bloquear horario", "Generar bloques"])

# --------------------------------------------------------------- citas
with t_citas:
    reuniones = db.leer("reunion", "id_reunion,estado,modalidad,motivo,codigo_reserva,"
                                   "cliente(nombre_completo,rut,telefono,email),bloque_horario(fecha,hora_inicio)")
    reuniones.sort(key=lambda r: (r["bloque_horario"]["fecha"], r["bloque_horario"]["hora_inicio"]))
    c1, c2 = st.columns(2)
    estados = c1.multiselect("Estado", ESTADOS_REUNION, default=["agendada"])
    desde = c2.date_input("Desde", hoy - timedelta(days=7), format="DD-MM-YYYY")
    visibles = [r for r in reuniones if r["estado"] in estados and ui.a_date(r["bloque_horario"]["fecha"]) >= desde]
    ui.tabla([{"fecha": ui.fecha_corta(r["bloque_horario"]["fecha"]), "hora": ui.hora(r["bloque_horario"]["hora_inicio"]),
               "cliente": r["cliente"]["nombre_completo"], "telefono": r["cliente"]["telefono"],
               "modalidad": r["modalidad"], "motivo": r["motivo"], "codigo": r["codigo_reserva"], "estado": r["estado"]}
              for r in visibles],
             {"fecha": "Fecha", "hora": "Hora", "cliente": "Cliente", "telefono": "Teléfono", "modalidad": "Modalidad",
              "motivo": "Motivo", "codigo": "Código", "estado": "Estado"},
             vacio="No hay citas con esos filtros.")

    if visibles:
        st.markdown("**Actualizar estado de una cita**")
        etiquetas = {f"{ui.fecha_corta(r['bloque_horario']['fecha'])} {ui.hora(r['bloque_horario']['hora_inicio'])} · "
                     f"{r['cliente']['nombre_completo']} · {r['codigo_reserva']}": r for r in visibles}
        with st.form("estado_cita"):
            c1, c2 = st.columns([3, 1])
            elegida = c1.selectbox("Cita", list(etiquetas))
            nuevo = c2.selectbox("Nuevo estado", ESTADOS_REUNION)
            if st.form_submit_button("Guardar estado"):
                r = etiquetas[elegida]
                try:
                    db.actualizar("reunion", "id_reunion", r["id_reunion"], {"estado": nuevo})
                    st.success("Estado actualizado." + (" El bloque quedó disponible nuevamente." if nuevo == "cancelada" else ""))
                    st.rerun()
                except Exception as e:
                    st.error(db.mensaje_error(e))

# ------------------------------------------------------------ bloqueos
with t_bloqueos:
    st.caption("Bloquee una hora, un día completo o un rango de días (vacaciones, audiencias, trámites). "
               "Los bloques bloqueados no se muestran en el sitio público.")
    with st.form("bloqueo", clear_on_submit=True):
        c1, c2 = st.columns(2)
        fi = c1.date_input("Desde *", hoy, min_value=hoy, format="DD-MM-YYYY")
        ff = c2.date_input("Hasta *", hoy, min_value=hoy, format="DD-MM-YYYY")
        dia_completo = st.checkbox("Día completo", value=True)
        horas = [time(h) for h in range(9, 17)]
        c3, c4 = st.columns(2)
        hi = c3.selectbox("Hora inicio", horas, format_func=lambda t: t.strftime("%H:%M"))
        hf = c4.selectbox("Hora término", horas, index=1, format_func=lambda t: t.strftime("%H:%M"))
        motivo = st.text_input("Motivo (opcional)", max_chars=200)
        if st.form_submit_button("Bloquear", type="primary"):
            datos = {"id_usuario": u["id"], "fecha_inicio": fi, "fecha_fin": ff,
                     "hora_inicio": None if dia_completo else hi, "hora_fin": None if dia_completo else hf,
                     "motivo": motivo.strip() or None}
            errs = validar_bloqueo(datos)
            if errs:
                ui.errores(errs)
            else:
                try:
                    db.insertar("bloqueo_agenda", datos)
                    st.success("Horario bloqueado.")
                except Exception as e:
                    st.error(db.mensaje_error(e))

    bloqueos = [b for b in db.leer("bloqueo_agenda", orden="fecha_inicio") if ui.a_date(b["fecha_fin"]) >= hoy]
    st.markdown("**Bloqueos vigentes**")
    ui.tabla([{"desde": ui.fecha_corta(b["fecha_inicio"]), "hasta": ui.fecha_corta(b["fecha_fin"]),
               "horario": f"{ui.hora(b['hora_inicio'])}–{ui.hora(b['hora_fin'])}" if b["hora_inicio"] else "Día completo",
               "motivo": b["motivo"]} for b in bloqueos],
             {"desde": "Desde", "hasta": "Hasta", "horario": "Horario", "motivo": "Motivo"}, vacio="Sin bloqueos vigentes.")
    if bloqueos:
        etiquetas = {f"{ui.fecha_corta(b['fecha_inicio'])} a {ui.fecha_corta(b['fecha_fin'])} · {b['motivo'] or ''}": b
                     for b in bloqueos}
        quitar = st.selectbox("Quitar bloqueo", list(etiquetas), index=None, placeholder="Seleccione un bloqueo")
        if quitar and st.button("Quitar bloqueo seleccionado"):
            try:
                db.sb().table("bloqueo_agenda").delete().eq("id_bloqueo", etiquetas[quitar]["id_bloqueo"]).execute()
                st.success("Bloqueo eliminado. Esos horarios vuelven a estar disponibles.")
                st.rerun()
            except Exception as e:
                st.error(db.mensaje_error(e))

# ------------------------------------------------------- generar bloques
with t_bloques:
    st.caption("Crea los bloques de 1 hora (lunes a viernes, 9:00 a 16:00) que el sitio público ofrece. "
               "Los que ya existen no se duplican.")
    with st.form("generar"):
        c1, c2 = st.columns(2)
        desde = c1.date_input("Desde", hoy, min_value=hoy, format="DD-MM-YYYY")
        hasta = c2.date_input("Hasta", hoy + timedelta(days=60), min_value=hoy, format="DD-MM-YYYY")
        if st.form_submit_button("Generar bloques", type="primary"):
            if hasta < desde:
                st.error("La fecha «Hasta» no puede ser anterior a «Desde».")
            else:
                try:
                    n = db.rpc("generar_bloques", {"p_id_usuario": u["id"], "p_desde": desde, "p_hasta": hasta})
                    st.success(f"Se crearon {n} bloques nuevos.")
                except Exception as e:
                    st.error(db.mensaje_error(e))
