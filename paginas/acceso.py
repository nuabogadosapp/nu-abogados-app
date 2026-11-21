import streamlit as st

from lib import db


# ------------------------------------------------------------
# Estado de la pantalla
# ------------------------------------------------------------
if "modo_acceso" not in st.session_state:
    st.session_state.modo_acceso = "login"

if "correo_recuperacion" not in st.session_state:
    st.session_state.correo_recuperacion = ""

if "mensaje_acceso" not in st.session_state:
    st.session_state.mensaje_acceso = ""


# ------------------------------------------------------------
# LOGIN
# ------------------------------------------------------------
if st.session_state.modo_acceso == "login":

    st.title("Acceso abogados")
    st.caption(
        "Acceso exclusivo para abogados del estudio. "
        "La información de los clientes es confidencial."
    )

    if st.session_state.mensaje_acceso:
        st.success(st.session_state.mensaje_acceso)
        st.session_state.mensaje_acceso = ""

    with st.form("login"):
        email = st.text_input("Correo electrónico")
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

    if st.button("¿Olvidaste tu contraseña?"):
        st.session_state.modo_acceso = "recuperar"
        st.rerun()


# ------------------------------------------------------------
# SOLICITAR CÓDIGO
# ------------------------------------------------------------
elif st.session_state.modo_acceso == "recuperar":

    st.title("Recuperar contraseña")
    st.caption(
        "Ingresa el correo asociado a tu cuenta. "
        "Te enviaremos un código de recuperación."
    )

    with st.form("recuperar"):
        email = st.text_input(
            "Correo electrónico",
            value=st.session_state.correo_recuperacion,
        )

        enviar = st.form_submit_button(
            "Enviar código",
            type="primary"
        )

    if enviar:
        if not email.strip():
            st.error("Ingrese su correo electrónico.")
        else:
            error = db.enviar_codigo_recuperacion(email)

            if error:
                st.error(error)
            else:
                st.session_state.correo_recuperacion = email.strip()
                st.session_state.modo_acceso = "codigo"
                st.rerun()

    if st.button("← Volver al inicio de sesión"):
        st.session_state.modo_acceso = "login"
        st.rerun()


# ------------------------------------------------------------
# VERIFICAR CÓDIGO
# ------------------------------------------------------------
elif st.session_state.modo_acceso == "codigo":

    st.title("Verificar código")

    st.info(
        f"Enviamos un código de recuperación a "
        f"{st.session_state.correo_recuperacion}"
    )

    with st.form("verificar_codigo"):
        codigo = st.text_input(
            "Código de recuperación",
            placeholder="Ingresa el código recibido"
        )

        verificar = st.form_submit_button(
            "Verificar código",
            type="primary"
        )

    if verificar:
        if not codigo.strip():
            st.error("Ingrese el código recibido.")
        else:
            error = db.verificar_codigo_recuperacion(
                st.session_state.correo_recuperacion,
                codigo
            )

            if error:
                st.error(error)
            else:
                st.session_state.modo_acceso = "nueva_clave"
                st.rerun()

    if st.button("← Volver"):
        st.session_state.modo_acceso = "recuperar"
        st.rerun()


# ------------------------------------------------------------
# NUEVA CONTRASEÑA
# ------------------------------------------------------------
elif st.session_state.modo_acceso == "nueva_clave":

    st.title("Crear nueva contraseña")
    st.caption(
        "La nueva contraseña debe tener al menos 8 caracteres."
    )

    with st.form("nueva_clave"):
        nueva = st.text_input(
            "Nueva contraseña",
            type="password"
        )

        confirmar = st.text_input(
            "Confirmar nueva contraseña",
            type="password"
        )

        cambiar = st.form_submit_button(
            "Guardar nueva contraseña",
            type="primary"
        )

    if cambiar:

        if len(nueva) < 8:
            st.error(
                "La contraseña debe tener al menos 8 caracteres."
            )

        elif nueva != confirmar:
            st.error("Las contraseñas no coinciden.")

        else:
            error = db.cambiar_contrasena(nueva)

            if error:
                st.error(error)
            else:
                st.session_state.modo_acceso = "login"
                st.session_state.correo_recuperacion = ""
                st.session_state.mensaje_acceso = (
                    "Contraseña actualizada correctamente. "
                    "Ya puedes iniciar sesión."
                )
                st.rerun()
