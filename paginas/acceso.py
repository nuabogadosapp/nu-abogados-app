from pathlib import Path

import streamlit as st

from lib import db


# ============================================================
# ESTADO
# ============================================================
if "modo_acceso" not in st.session_state:
    st.session_state.modo_acceso = "login"

if "correo_recuperacion" not in st.session_state:
    st.session_state.correo_recuperacion = ""

if "mensaje_acceso" not in st.session_state:
    st.session_state.mensaje_acceso = ""


# ============================================================
# ESTILOS
# ============================================================
st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: #F5F7FA;
}

section[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1180px;
    padding-top: 70px;
    padding-bottom: 50px;
    padding-left: 30px;
    padding-right: 30px;
}


/* =========================================================
   COLUMNAS
   ========================================================= */

div[data-testid="stHorizontalBlock"] {
    gap: 70px;
}


/* =========================================================
   IZQUIERDA
   ========================================================= */

.st-key-login_left {
    padding-top: 30px;
}

.nu-eyebrow {
    color: #52677C;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin-top: 30px;
    margin-bottom: 13px;
}

.nu-main-title {
    color: #12263F;
    font-size: 38px;
    line-height: 1.2;
    font-weight: 800;
    letter-spacing: -0.8px;
    margin-bottom: 18px;
    max-width: 400px;
}

.nu-main-text {
    color: #667085;
    font-size: 16px;
    line-height: 1.8;
    max-width: 430px;
    margin-bottom: 30px;
}

.nu-security {
    display: inline-block;
    background: #EAF0F6;
    color: #12263F;
    border-radius: 12px;
    padding: 11px 15px;
    font-size: 13px;
    font-weight: 600;
}

.nu-footer-text {
    margin-top: 100px;
    color: #98A2B3;
    font-size: 12px;
    line-height: 1.6;
    max-width: 390px;
}


/* =========================================================
   TARJETA DERECHA
   ========================================================= */

.st-key-login_right {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 22px;
    padding: 38px 40px 32px 40px;
    box-shadow:
        0 18px 45px rgba(16, 24, 40, 0.07),
        0 2px 5px rgba(16, 24, 40, 0.03);
}

.nu-login-title {
    color: #101828;
    font-size: 30px;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 8px;
}

.nu-login-description {
    color: #667085;
    font-size: 14px;
    line-height: 1.6;
    margin-bottom: 24px;
}


/* =========================================================
   INPUTS
   ========================================================= */

.st-key-login_right div[data-testid="stForm"] {
    border: none;
    padding: 0;
    background: transparent;
}

.st-key-login_right div[data-testid="stTextInput"] label {
    color: #344054 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
}

.st-key-login_right div[data-testid="stTextInput"] input {
    background: #FFFFFF !important;
    color: #101828 !important;
    border: 1px solid #D0D5DD !important;
    border-radius: 10px !important;
    min-height: 48px !important;
}

.st-key-login_right div[data-testid="stTextInput"] input:focus {
    border-color: #12263F !important;
    box-shadow: 0 0 0 1px #12263F !important;
}


/* =========================================================
   BOTÓN PRINCIPAL
   ========================================================= */

.st-key-login_right div[data-testid="stFormSubmitButton"] button {
    width: 100%;
    min-height: 49px;

    background: #12263F !important;
    color: #FFFFFF !important;

    border: none !important;
    border-radius: 10px !important;

    font-size: 15px !important;
    font-weight: 700 !important;
}

.st-key-login_right div[data-testid="stFormSubmitButton"] button:hover {
    background: #1A385C !important;
}


/* =========================================================
   BOTONES SECUNDARIOS
   ========================================================= */

.st-key-login_right div[data-testid="stButton"] button {
    background: transparent !important;
    color: #12263F !important;
    border: none !important;
    box-shadow: none !important;

    padding-left: 0 !important;
    padding-right: 0 !important;

    font-size: 13px !important;
    font-weight: 600 !important;
}

.st-key-login_right div[data-testid="stButton"] button:hover {
    background: transparent !important;
    color: #365979 !important;
}


/* =========================================================
   MENSAJES
   ========================================================= */

.st-key-login_right div[data-testid="stAlert"] {
    border-radius: 10px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (max-width: 850px) {

    .block-container {
        padding-top: 25px;
        padding-left: 18px;
        padding-right: 18px;
    }

    div[data-testid="stHorizontalBlock"] {
        gap: 25px;
    }

    .nu-main-title {
        font-size: 30px;
    }

    .nu-footer-text {
        margin-top: 45px;
        margin-bottom: 30px;
    }

    .st-key-login_right {
        padding: 28px 24px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# LAYOUT GENERAL
# ============================================================

izquierda, derecha = st.columns(
    [0.9, 1.05],
    vertical_alignment="center"
)


# ============================================================
# IZQUIERDA
# ============================================================

with izquierda:

    with st.container(key="login_left"):

        logo = Path("assets/logo_estudio.jpg")

        if logo.exists():

            st.image(
                str(logo),
                width=155
            )

        else:

            st.markdown(
                "<h2 style='color:#12263F;'>NU Abogados</h2>",
                unsafe_allow_html=True
            )


        st.markdown(
            """
            <div class="nu-eyebrow">
                PLATAFORMA PRIVADA
            </div>

            <div class="nu-main-title">
                Gestión jurídica en un solo lugar
            </div>

            <div class="nu-main-text">
                Clientes, agenda, causas, audiencias y seguimiento
                del estudio organizados de forma clara y segura.
            </div>

            <div class="nu-security">
                🔒 Acceso exclusivo para usuarios autorizados
            </div>

            <div class="nu-footer-text">
                Plataforma de uso interno de NU Abogados.
                La información de clientes y causas es confidencial.
            </div>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# DERECHA
# ============================================================

with derecha:

    with st.container(key="login_right"):

        # ====================================================
        # LOGIN
        # ====================================================

        if st.session_state.modo_acceso == "login":

            st.markdown(
                """
                <div class="nu-login-title">
                    Acceso abogados
                </div>

                <div class="nu-login-description">
                    Ingrese sus credenciales para acceder al panel privado del estudio.
                </div>
                """,
                unsafe_allow_html=True
            )


            if st.session_state.mensaje_acceso:

                st.success(
                    st.session_state.mensaje_acceso
                )

                st.session_state.mensaje_acceso = ""


            with st.form("login_form"):

                email = st.text_input(
                    "Correo electrónico",
                    placeholder="nuabogados.app@gmail.com"
                )

                clave = st.text_input(
                    "Contraseña",
                    type="password",
                    placeholder="Ingrese su contraseña"
                )

                ingresar = st.form_submit_button(
                    "Ingresar al panel",
                    type="primary",
                    use_container_width=True
                )


            if ingresar:

                if not email.strip() or not clave:

                    st.error(
                        "Debe ingresar su correo y contraseña."
                    )

                else:

                    error = db.iniciar_sesion(
                        email,
                        clave
                    )

                    if error:

                        st.error(error)

                    else:

                        st.rerun()


            if st.button(
                "¿Olvidaste tu contraseña?",
                key="olvidaste_password"
            ):

                st.session_state.modo_acceso = "recuperar"

                st.rerun()


            st.markdown(
                "<hr style='border:none;border-top:1px solid #EAECF0;margin:12px 0 6px 0;'>",
                unsafe_allow_html=True
            )


            if st.button(
                "← Volver al sitio público",
                key="volver_publico"
            ):

                st.switch_page(
                    "paginas/publico_inicio.py"
                )


        # ====================================================
        # RECUPERAR CONTRASEÑA
        # ====================================================

        elif st.session_state.modo_acceso == "recuperar":

            st.markdown(
                """
                <div class="nu-login-title">
                    Recuperar contraseña
                </div>

                <div class="nu-login-description">
                    Ingrese el correo asociado a su cuenta.
                    Le enviaremos un código de recuperación.
                </div>
                """,
                unsafe_allow_html=True
            )


            with st.form("recuperar_form"):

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

                    st.error(
                        "Ingrese su correo electrónico."
                    )

                else:

                    error = db.enviar_codigo_recuperacion(
                        email
                    )

                    if error:

                        st.error(error)

                    else:

                        st.session_state.correo_recuperacion = (
                            email.strip()
                        )

                        st.session_state.modo_acceso = "codigo"

                        st.rerun()


            if st.button(
                "← Volver al inicio de sesión",
                key="volver_login"
            ):

                st.session_state.modo_acceso = "login"

                st.rerun()


        # ====================================================
        # VERIFICAR CÓDIGO
        # ====================================================

        elif st.session_state.modo_acceso == "codigo":

            st.markdown(
                """
                <div class="nu-login-title">
                    Verificar código
                </div>

                <div class="nu-login-description">
                    Ingrese el código que recibió en su correo.
                </div>
                """,
                unsafe_allow_html=True
            )


            st.info(
                "Código enviado a "
                + st.session_state.correo_recuperacion
            )


            with st.form("codigo_form"):

                codigo = st.text_input(
                    "Código de recuperación",
                    placeholder="Ingrese el código recibido"
                )

                verificar = st.form_submit_button(
                    "Verificar código",
                    type="primary",
                    use_container_width=True
                )


            if verificar:

                if not codigo.strip():

                    st.error(
                        "Ingrese el código recibido."
                    )

                else:

                    error = db.verificar_codigo_recuperacion(
                        st.session_state.correo_recuperacion,
                        codigo
                    )

                    if error:

                        st.error(error)

                    else:

                        st.session_state.modo_acceso = (
                            "nueva_clave"
                        )

                        st.rerun()


            if st.button(
                "← Volver",
                key="volver_codigo"
            ):

                st.session_state.modo_acceso = "recuperar"

                st.rerun()


        # ====================================================
        # NUEVA CONTRASEÑA
        # ====================================================

        elif st.session_state.modo_acceso == "nueva_clave":

            st.markdown(
                """
                <div class="nu-login-title">
                    Nueva contraseña
                </div>

                <div class="nu-login-description">
                    Defina una nueva contraseña segura para su cuenta.
                </div>
                """,
                unsafe_allow_html=True
            )


            with st.form("nueva_clave_form"):

                nueva = st.text_input(
                    "Nueva contraseña",
                    type="password",
                    placeholder="Mínimo 8 caracteres"
                )

                confirmar = st.text_input(
                    "Confirmar contraseña",
                    type="password",
                    placeholder="Repita su nueva contraseña"
                )

                guardar = st.form_submit_button(
                    "Guardar nueva contraseña",
                    type="primary",
                    use_container_width=True
                )


            if guardar:

                if len(nueva) < 8:

                    st.error(
                        "La contraseña debe tener al menos 8 caracteres."
                    )

                elif nueva != confirmar:

                    st.error(
                        "Las contraseñas no coinciden."
                    )

                else:

                    error = db.cambiar_contrasena(
                        nueva
                    )

                    if error:

                        st.error(error)

                    else:

                        st.session_state.modo_acceso = "login"

                        st.session_state.correo_recuperacion = ""

                        st.session_state.mensaje_acceso = (
                            "Contraseña actualizada correctamente."
                        )

                        st.rerun()
