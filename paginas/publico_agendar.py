"""Reserva pública: usa solo las funciones bloques_disponibles() y agendar_reunion(),
que Supabase permite a visitantes sin sesión. No lee ninguna tabla de clientes."""
from datetime import date, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import MODALIDADES, normalizar_rut, validar_reserva

st.title("Reservar una hora")

# Pantalla de confirmación
if st.session_state.get("reserva_ok"):
    r = st.session_state.reserva_ok
    st.success("Su reunión quedó agendada.")
    with st.container(border=True):
        st.markdown(f"### Código de reserva: `{r['codigo']}`")
        st.write(f"**{ui.fecha_larga(r['fecha'])}**, de {ui.hora(r['inicio'])} a {ui.hora(r['fin'])} · {r['modalidad']}")
        st.caption("Guarde este código. Si necesita cambiar o cancelar la hora, comuníquese con el estudio indicándolo.")
    if st.button("Hacer otra reserva"):
        del st.session_state.reserva_ok
        st.rerun()
    st.stop()

hoy = date.today()
try:
    bloques = db.rpc("bloques_disponibles", {"p_desde": hoy, "p_hasta": hoy + timedelta(days=30)})
except Exception as e:
    st.error("No se pudo cargar la disponibilidad. Intente nuevamente en unos minutos.")
    st.stop()

if not bloques:
    st.info("No hay horarios disponibles en los próximos 30 días. Comuníquese directamente con el estudio.")
    st.stop()

por_dia: dict[str, list[dict]] = {}
for b in bloques:
    por_dia.setdefault(b["fecha"], []).append(b)

st.markdown("#### 1. Elija día y hora")
dia = st.selectbox("Día", list(por_dia), format_func=ui.fecha_larga)
opciones = {f"{ui.hora(b['hora_inicio'])} – {ui.hora(b['hora_fin'])}": b for b in por_dia[dia]}
etiqueta = st.radio("Hora", list(opciones), horizontal=True)
bloque = opciones[etiqueta]

st.markdown("#### 2. Sus datos")
with st.form("reserva", clear_on_submit=False):
    c1, c2 = st.columns(2)
    rut = c1.text_input("RUT *", placeholder="12345678-9", help="Sin puntos y con guion")
    nombre = c2.text_input("Nombre completo *")
    telefono = c1.text_input("Teléfono *", placeholder="+56 9 1234 5678")
    email = c2.text_input("Correo *", placeholder="nombre@dominio.cl")
    modalidad = st.radio("Modalidad *", MODALIDADES, horizontal=True, format_func=str.capitalize)
    motivo = st.text_area("Motivo de la consulta *", max_chars=500)
    enviar = st.form_submit_button("Confirmar reserva", type="primary")

if enviar:
    datos = {"id_bloque": bloque["id_bloque"], "rut": normalizar_rut(rut), "nombre_completo": nombre.strip(),
             "telefono": telefono.strip(), "email": email.strip(), "modalidad": modalidad, "motivo": motivo.strip()}
    errs = validar_reserva(datos)
    if errs:
        ui.errores(errs)
    else:
        try:
            codigo = db.rpc("agendar_reunion", {
                "p_id_bloque": datos["id_bloque"], "p_rut": datos["rut"], "p_nombre": datos["nombre_completo"],
                "p_telefono": datos["telefono"], "p_email": datos["email"],
                "p_modalidad": datos["modalidad"], "p_motivo": datos["motivo"]})
        except Exception as e:
            st.error(db.mensaje_error(e))
        else:
            st.session_state.reserva_ok = {"codigo": codigo, "fecha": bloque["fecha"], "inicio": bloque["hora_inicio"],
                                           "fin": bloque["hora_fin"], "modalidad": modalidad}
            st.rerun()
