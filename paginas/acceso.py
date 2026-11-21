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
    background: #F4F6F9;
}

section[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1380px;
    padding-top: 35px;
    padding-bottom: 35px;
    padding-left: 35px;
    padding-right: 35px;
}


/* ============================================================
   CONTENEDOR AZUL REAL DE STREAMLIT
   ============================================================ */

.st-key-login_shell {
    background: linear-gradient(
        135deg,
        #102B4C 0%,
        #0E2745 100%
    );

    border-radius: 28px;

    padding: 42px 46px 46px 46px;

    box-shadow:
        0 24px 55px rgba(16, 24, 40, 0.14);
}


/* separación entre columnas */
.st-key-login_shell div[data-testid="stHorizontalBlock"] {
    gap: 55px;
}


/* ============================================================
   LADO IZQUIERDO
   ============================================================ */

.nu-private-label {
    color: #FFFFFF;

    font-size: 14px;

    font-weight: 700;

    letter-spacing: 0.5px;

    margin-top: 24px;

    margin-bottom: 12px;
}

.nu-left-title {
    color: #FFFFFF;

    font-size: 29px;

    line-height: 1.25;

    font-weight: 800;

    margin-bottom: 18px;
}

.nu-left-text {
    color: #D8E2EC;

    font-size: 16px;

    line-height: 1.8;

    max-width: 420px;

    margin-bottom: 28px;
}

.nu-security {
    color: #FFFFFF;

    font-size: 14px;

    font-weight: 600;

    line-height: 1.6;

    padding: 14px 16px;

    max-width: 390px;

    background: rgba(255,255,255,0.07);

    border: 1px solid rgba(255,255,255,0.15);

    border-radius: 12px;
}

.nu-footer {
    color: #BAC9D8;

    font-size: 13px;

    line-height: 1.7;

    max-width: 410px;

    margin-top: 150px;

    padding-top: 18px;

    border-top: 1px solid rgba(255,255,255,0.14);
}


/* ============================================================
   LADO DERECHO
   ============================================================ */

.nu-access-title {
    color: #FFFFFF;

    font-size: 38px;

    line-height: 1.15;

    font-weight: 800;

    margin-bottom: 10px;
}

.nu-access-description {
    color: #D8E2EC;

    font-size: 15px;

    line-height: 1.7;

    margin-bottom: 24px;

    max-width: 600px;
}


/* ============================================================
   FORMULARIO
   ============================================================ */

.st-key-login_shell div[data-testid="stForm"] {
    background: #FFFFFF;

    border: 1px solid #E4E7EC;

    border-radius: 18px;

    padding: 26px 28px 24px 28px;

    box-shadow:
        0 12px 30px rgba(0,0,0,0.10);
}

.st-key-login_shell div[data-testid="stTextInput"] label {
    color: #344054 !important;

    font-size: 14px !important;

    font-weight: 600 !important;
}

.st-key-login_shell div[data-testid="stTextInput"] input {
    min-height: 47px !important;

    border-radius: 10px !important;

    border: 1px solid #D0D5DD !important;

    background: #FFFFFF !important;

    color: #101828 !important;
}


/* botón principal */
.st-key-login_shell div[data-testid="stFormSubmitButton"] button {
    width: 100%;

    min-height: 49px;

    background: #102B4C !important;

    color: #FFFFFF !important;

    border: none !important;

    border-radius: 10px !important;

    font-size: 15px !important;

    font-weight: 700 !important;
}

.st-key-login_shell div[data-testid="stFormSubmitButton"] button:hover {
    background: #193B62 !important;

    color: #FFFFFF !important;
}


/* botones secundarios */
.st-key-login_shell div[data-testid="stButton"] button {
    background: transparent !important;

    color: #E3ECF5 !important;

    border: none !important;

    box-shadow: none !important;

    padding-left: 0 !important;

    padding-right: 0 !important;

    font-size: 14px !important;

    font-weight: 600 !important;
}

.st-key-login_shell div[data-testid="stButton"] button:hover {
    color: #FFFFFF !important;

    background: transparent !important;
}


/* mensajes */
.st-key-login_shell div[data-testid="stAlert"] {
    border-radius: 12px;
}


/* ============================================================
   RESPONSIVE
   ============================================================ */

@media (max-width: 900px) {

    .block-container {
        padding-left: 16px;
        padding-right: 16px;
        padding-top: 20px;
    }

    .st-key-login_shell {
        padding: 26px 24px 30px 24px;
    }

    .nu-access-title {
        font-size: 30px;
    }

    .nu-left-title {
        font-size: 25px;
    }

    .nu-footer {
        margin-top: 60px;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# CONTENEDOR PRINCIPAL
# ============================================================

with st.container(key="login_shell"):

    izquierda, derecha = st.columns(
        [0.85, 1.15],
        vertical_alignment="center"
    )


    # ========================================================
    # IZQUIERDA
    # ========================================================

    with izquierda:

        logo = Path("assets/logo_estudio.jpg")

        if logo.exists():

            st.image(
                str(logo),
                width=155
            )

        else:

            st.markdown(
                "<h2 style='color:white;'>NU Abogados</h2>",
                unsafe_allow_html=True
            )


        st.markdown(
            '<div class="nu-private-label">PLATAFORMA PRIVADA</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="nu-left-title">'
            'Gestión interna de NU Abogados'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="nu-left-text">'
            'Administra clientes, causas, agenda, audiencias, '
            'tareas y seguimiento del estudio desde un solo lugar, '
            'de manera clara, segura y ordenada.'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="nu-security">'
            '🔒 Acceso exclusivo para usuarios autorizados.'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="nu-footer">'
            'La información contenida en esta plataforma es '
            'confidencial y de uso interno del estudio.'
            '</div>',
            unsafe_allow_html=True
        )


    # ========================================================
    # DERECHA
    # ========================================================

    with derecha:

        # ====================================================
        # LOGIN
        # ====================================================

        if st.session_state.modo_acceso == "login":

            st.markdown(
                '<div class="nu-access-title">'
                'Acceso abogados'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="nu-access-description">'
                'Ingrese sus credenciales para acceder al panel '
                'privado del estudio.'
                '</div>',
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


            enlace1, enlace2 = st.columns(2)

            with enlace1:

                if st.button(
                    "¿Olvidaste tu contraseña?",
                    key="olvidaste"
                ):

                    st.session_state.modo_acceso = "recuperar"

                    st.rerun()


            with enlace2:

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
                '<div class="nu-access-title">'
                'Recuperar contraseña'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="nu-access-description">'
                'Ingrese el correo asociado a su cuenta. '
                'Le enviaremos un código de recuperación.'
                '</div>',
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

                    error = (
                        db.enviar_codigo_recuperacion(
                            email
                        )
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
                '<div class="nu-access-title">'
                'Verificar código'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="nu-access-description">'
                'Ingrese el código recibido por correo.'
                '</div>',
                unsafe_allow_html=True
            )


            st.info(
                "Código enviado a "
                + st.session_state.correo_recuperacion
            )


            with st.form("codigo_form"):

                codigo = st.text_input(
                    "Código de recuperación",
                    placeholder="Ingrese el código"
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

                    error = (
                        db.verificar_codigo_recuperacion(
                            st.session_state.correo_recuperacion,
                            codigo
                        )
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
                '<div class="nu-access-title">'
                'Nueva contraseña'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="nu-access-description">'
                'Defina una nueva contraseña segura.'
                '</div>',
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
                    placeholder="Repita la nueva contraseña"
                )

                guardar = st.form_submit_button(
                    "Guardar nueva contraseña",
                    type="primary",
                    use_container_width=True
                )


            if guardar:

                if len(nueva) < 8:

                    st.error(
                        "La contraseña debe tener "
                        "al menos 8 caracteres."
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

                        st.session_state.modo_acceso = (
                            "login"
                        )

                        st.session_state.correo_recuperacion = ""

                        st.session_state.mensaje_acceso = (
                            "Contraseña actualizada correctamente."
                        )

                        st.rerun()
