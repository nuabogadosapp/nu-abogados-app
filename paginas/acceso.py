import streamlit as st

from lib import db


# ------------------------------------------------------------
# ESTILOS - BASADOS EN FIGMA NU ABOGADOS
# ------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: #F6F7F9;
}

/* Ocultar sidebar en acceso */
section[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    padding-top: 0rem;
    padding-bottom: 0rem;
    max-width: 1440px;
}

/* ---------------------------------------------------------
   COLUMNA IZQUIERDA
--------------------------------------------------------- */
.nu-left {
    background: #12263F;
    min-height: 800px;
    padding: 64px 56px;
    color: white;
    box-sizing: border-box;
}

.nu-brand {
    font-size: 30px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 18px;
}

.nu-description {
    font-size: 15px;
    line-height: 1.7;
    color: #D0D5DD;
    max-width: 360px;
}

.nu-confidencial {
    margin-top: 455px;
    font-size: 14px;
    line-height: 1.6;
    color: #D0D5DD;
    max-width: 360px;
}

/* ---------------------------------------------------------
   COLUMNA DERECHA
--------------------------------------------------------- */
.nu-form-title {
    color: #101828;
    font-size: 28px;
    line-height: 1.2;
    font-weight: 700;
    margin-bottom: 8px;
}

.nu-form-subtitle {
    color: #667085;
    font-size: 14px;
    line-height: 1.5;
    margin-bottom: 22px;
}

/* Formulario */
div[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 30px 40px 34px 40px;
    box-shadow:
        0 8px 24px rgba(16, 24, 40, 0.05),
        0 1px 2px rgba(16, 24, 40, 0.04);
}

/* Inputs */
div[data-testid="stTextInput"] input {
    border-radius: 10px;
    border: 1px solid #D0D5DD;
    min-height: 44px;
    background: #FFFFFF;
    color: #101828;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #12263F;
    box-shadow: 0 0 0 1px #12263F;
}

/* Labels */
div[data-testid="stTextInput"] label {
    color: #344054;
    font-weight: 500;
}

/* Botón principal */
div[data-testid="stFormSubmitButton"] button {
    background: #12263F !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 46px;
    font-weight: 600;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #1B3655 !important;
    color: #FFFFFF !important;
}

/* Botones tipo enlace */
div[data-testid="stButton"] button {
    border: none !important;
    background: transparent !important;
    color: #12263F !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
    font-size: 14px !important;
    box-shadow: none !important;
}

div[data-testid="stButton"] button:hover {
    color: #1B3655 !important;
    background: transparent !important;
}

/* Mensajes */
div[data-testid="stAlert"] {
    border-radius: 10px;
}

/* ---------------------------------------------------------
   RESPONSIVE
--------------------------------------------------------- */
@media (max-width: 800px) {

    .nu-left {
        min-height: auto;
        padding: 35px 30px;
    }

    .nu-confidencial {
        margin-top: 45px;
    }

    .block-container {
        padding-left: 15px;
        padding-right: 15px;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# ESTADO DE LA PANTALLA
# ------------------------------------------------------------
if "modo_acceso" not in st.session_state:
    st.session_state.modo_acceso = "login"

if "correo_recuperacion" not in st.session_state:
    st.session_state.correo_recuperacion = ""

if "mensaje_acceso" not in st.session_state:
    st.session_state.mensaje_acceso = ""


# ------------------------------------------------------------
# ESTRUCTURA PRINCIPAL
# ------------------------------------------------------------
izquierda, derecha = st.columns([520, 920], gap=None)


# ------------------------------------------------------------
# COLUMNA IZQUIERDA
# ------------------------------------------------------------
with izquierda:
    st.markdown(
        """<div class="nu-left">
<div class="nu-brand">NU Abogados</div>
<div class="nu-description">
Panel privado de administración para gestionar citas, clientes, expedientes, audiencias, tareas e información del estudio.
</div>
<div class="nu-confidencial">
🔒 Acceso exclusivo para usuarios autorizados del estudio.<br>
La información de los clientes es confidencial.
</div>
</div>""",
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# COLUMNA DERECHA
# ------------------------------------------------------------
with derecha:

    # --------------------------------------------------------
    # LOGIN
    # --------------------------------------------------------
    if st.session_state.modo_acceso == "login":

        st.write("")
        st.write("")
        st.write("")
        st.write("")

        st.markdown(
            """<div class="nu-form-title">Acceso abogados</div>
<div class="nu-form-subtitle">
Ingresa con tu correo autorizado del estudio.
</div>""",
            unsafe_allow_html=True,
        )

        if st.session_state.mensaje_acceso:
            st.success(st.session_state.mensaje_acceso)
            st.session_state.mensaje_acceso = ""

        with st.form("login"):

            email = st.text_input(
                "Correo electrónico",
                placeholder="nuabogados.app@gmail.com"
            )

            clave = st.text_input(
                "Contraseña",
                type="password",
                placeholder="••••••••"
            )

            entrar = st.form_submit_button(
                "Ingresar al panel",
                type="primary",
                use_container_width=True
            )

        if entrar:

            if not email.strip() or not clave:
                st.error("Ingrese su correo y su contraseña.")

            else:
                error = db.iniciar_sesion(email, clave)

                if error:
                    st.error(error)

                else:
                    st.rerun()

        c1, c2 = st.columns(2)

        with c1:
            if st.button(
                "¿Olvidaste tu contraseña?",
                key="btn_olvido"
            ):
                st.session_state.modo_acceso = "recuperar"
                st.rerun()

        with c2:
            if st.button(
                "← Volver al sitio público",
                key="btn_publico"
            ):
                st.switch_page("paginas/publico_inicio.py")


    # --------------------------------------------------------
    # RECUPERAR CONTRASEÑA
    # --------------------------------------------------------
    elif st.session_state.modo_acceso == "recuperar":

        st.write("")
        st.write("")
        st.write("")
        st.write("")

        st.markdown(
            """<div class="nu-form-title">Recuperar contraseña</div>
<div class="nu-form-subtitle">
Ingresa el correo asociado a tu cuenta. Te enviaremos un código de recuperación.
</div>""",
            unsafe_allow_html=True,
        )

        with st.form("recuperar"):

            email = st.text_input(
                "Correo electrónico",
                value=st.session_state.correo_recuperacion,
                placeholder="nuabogados.app@gmail.com"
            )

            enviar = st.form_submit_button(
                "Enviar código",
                type="primary",
                use_container_width=True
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

        if st.button(
            "← Volver al inicio de sesión",
            key="volver_login"
        ):
            st.session_state.modo_acceso = "login"
            st.rerun()


    # --------------------------------------------------------
    # VERIFICAR CÓDIGO
    # --------------------------------------------------------
    elif st.session_state.modo_acceso == "codigo":

        st.write("")
        st.write("")
        st.write("")
        st.write("")

        st.markdown(
            """<div class="nu-form-title">Verificar código</div>
<div class="nu-form-subtitle">
Ingresa el código que enviamos a tu correo.
</div>""",
            unsafe_allow_html=True,
        )

        st.info(
            f"Código enviado a "
            f"{st.session_state.correo_recuperacion}"
        )

        with st.form("verificar_codigo"):

            codigo = st.text_input(
                "Código de recuperación",
                placeholder="Ingresa el código recibido"
            )

            verificar = st.form_submit_button(
                "Verificar código",
                type="primary",
                use_container_width=True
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

        if st.button(
            "← Volver",
            key="volver_recuperar"
        ):
            st.session_state.modo_acceso = "recuperar"
            st.rerun()


    # --------------------------------------------------------
    # CREAR NUEVA CONTRASEÑA
    # --------------------------------------------------------
    elif st.session_state.modo_acceso == "nueva_clave":

        st.write("")
        st.write("")
        st.write("")
        st.write("")

        st.markdown(
            """<div class="nu-form-title">Crear nueva contraseña</div>
<div class="nu-form-subtitle">
La nueva contraseña debe tener al menos 8 caracteres.
</div>""",
            unsafe_allow_html=True,
        )

        with st.form("nueva_clave"):

            nueva = st.text_input(
                "Nueva contraseña",
                type="password",
                placeholder="••••••••"
            )

            confirmar = st.text_input(
                "Confirmar nueva contraseña",
                type="password",
                placeholder="••••••••"
            )

            cambiar = st.form_submit_button(
                "Guardar nueva contraseña",
                type="primary",
                use_container_width=True
            )

        if cambiar:

            if len(nueva) < 8:

                st.error(
                    "La contraseña debe tener al menos 8 caracteres."
                )

            elif nueva != confirmar:

                st.error(
                    "Las contraseñas no coinciden."
                )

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
