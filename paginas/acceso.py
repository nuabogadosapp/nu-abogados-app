import streamlit as st

from lib import db

st.title("Acceso abogados")
st.caption("Solo para abogados del estudio. Los clientes reservan su hora en «Reservar hora», sin crear cuenta.")

with st.form("login"):
    email = st.text_input("Correo")
    clave = st.text_input("Contraseña", type="password")
    entrar = st.form_submit_button("Ingresar", type="primary")

if entrar:
    if not email.strip() or not clave:
        st.error("Ingrese su correo y su contraseña.")
    else:
        error = db.iniciar_sesion(email, clave)
        if error:
            st.error(error)
        else:
            st.rerun()
