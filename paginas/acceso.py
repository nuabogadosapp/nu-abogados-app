import base64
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
# LOGO
# ============================================================
def logo_base64():
    rutas = [
        "assets/logo_estudio.jpg",
        "assets/logo_estudio.jpeg",
        "assets/logo_estudio.png",
    ]

    for ruta in rutas:
        archivo = Path(ruta)

        if archivo.exists():
            extension = archivo.suffix.lower()

            if extension == ".png":
                mime = "image/png"
            else:
                mime = "image/jpeg"

            contenido = base64.b64encode(
                archivo.read_bytes()
            ).decode("utf-8")

            return f"data:{mime};base64,{contenido}"

    return None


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

/* BAJA EL CUADRO Y LO DEJA CENTRADO */
.block-container {
    max-width: 820px;
    padding-top: 105px;
    padding-bottom: 40px;
    padding-left: 18px;
    padding-right: 18px;
}


/* =========================================================
   TARJETA PRINCIPAL
   ========================================================= */

.st-key-login_card {
    background: #FFFFFF;

    border: 1px solid #E4E7EC;

    border-radius: 22px;

    padding: 30px 38px 28px 38px;

    box-shadow:
        0 18px 45px rgba(16, 24, 40, 0.08);

    margin-left: auto;
    margin-right: auto;
}


/* =========================================================
   CABECERA
   ========================================================= */

.nu-header {
    display: flex;

    align-items: center;

    gap: 24px;

    padding-bottom: 22px;

    margin-bottom: 22px;

    border-bottom: 1px solid #EAECF0;
}

.nu-logo {
    width: 105px;
    height: 105px;

    object-fit: cover;

    border-radius: 14px;

    flex-shrink: 0;
}

.nu-header-text {
    flex: 1;
}

.nu-private {
    color: #667085;

    font-size: 12px;

    font-weight: 700;

    letter-spacing: 1px;

    margin-bottom: 6px;
}

.nu-title {
    color: #12263F;

    font-size: 30px;

    line-height: 1.2;

    font-weight: 800;

    margin-bottom: 7px;
}

.nu-subtitle {
    color: #667085;

    font-size: 14px;

    line-height: 1.6;

    max-width: 480px;
}


/* =========================================================
   TITULOS
   ========================================================= */

.nu-section-title {
    color: #101828;

    font-size: 24px;

    font-weight: 800;

    margin-bottom: 6px;
}

.nu-section-text {
    color: #667085;

    font-size: 14px;

    line-height: 1.6;

    margin-bottom: 18px;
}


/* =========================================================
   FORMULARIO
   ========================================================= */

.st-key-login_card div[data-testid="stForm"] {
    border: none;

    padding: 0;

    background: transparent;
}

.st-key-login_card div[data-testid="stTextInput"] label {
    color: #344054 !important;

    font-weight: 600 !important;

    font-size: 14px !important;
}

.st-key-login_card div[data-testid="stTextInput"] input {
    min-height: 47px !important;

    border-radius: 10px !important;

    border: 1px solid #D0D5DD !important;

    background: #FFFFFF !important;

    color: #101828 !important;
}

.st-key-login_card div[data-testid="stTextInput"] input:focus {
    border-color: #12263F !important;

    box-shadow: 0 0 0 1px #12263F !important;
}


/* =========================================================
   BOTÓN PRINCIPAL
   ========================================================= */

.st-key-login_card div[data-testid="stFormSubmitButton"] button {
    width: 100%;

    min-height: 48px;

    border: none !important;

    border-radius: 10px !important;

    background: #12263F !important;

    color: #FFFFFF !important;

    font-weight: 700 !important;

    font-size: 15px !important;
}

.st-key-login_card div[data-testid="stFormSubmitButton"] button:hover {
    background: #1A385C !important;

    color: #FFFFFF !important;
}


/* =========================================================
   BOTONES SECUNDARIOS
   ========================================================= */

.st-key-login_card div[data-testid="stButton"] button {
    background: transparent !important;

    color: #12263F !important;

    border: none !important;

    box-shadow: none !important;

    padding-left: 0 !important;

    padding-right: 0 !important;

    font-size: 13px !important;

    font-weight: 600 !important;
}

.st-key-login_card div[data-testid="stButton"] button:hover {
    color: #365979 !important;

    background: transparent !important;
}


/* =========================================================
   PIE
   ========================================================= */

.nu-security {
    margin-top: 18px;

    padding-top: 15px;

    border-top: 1px solid #EAECF0;

    color: #98A2B3;

    font-size: 12px;

    line-height: 1.6;
}


/* =========================================================
   ALERTAS
   ========================================================= */

.st-key-login_card div[data-testid="stAlert"] {
    border-radius: 10px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (max-width: 650px) {

    .block-container {
        padding-left: 14px;
        padding-right: 14px;
        padding-top: 25px;
        padding-bottom: 25px;
    }

    .st-key-login_card {
        padding: 22px 20px;
    }

    .nu-header {
        gap: 16px;
    }

    .nu-logo {
        width: 80px;
        height: 80px;
    }

    .nu-title {
        font-size: 23px;
    }

    .nu-section-title {
        font-size: 21px;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# TARJETA PRINCIPAL
# ============================================================
with st.container(key="login_card"):

    logo = logo_base64()

    if logo:
        encabezado = (
            '<div class="nu-header">'
            f'<img src="{logo}" class="nu-logo" alt="Logo NU Abogados">'
            '<div class="nu-header-text">'
            '<div class="nu-private">PLATAFORMA PRIVADA</div>'
            '<div class="nu-title">NU Abogados</div>'
            '<div class="nu-subtitle">'
            'Gestión segura de clientes, causas, agenda y seguimiento del estudio.'
            '</div>'
            '</div>'
            '</div>'
        )
    else:
        encabezado = (
            '<div class="nu-header">'
            '<div class="nu-header-text">'
            '<div class="nu-private">PLATAFORMA PRIVADA</div>'
            '<div class="nu-title">NU Abogados</div>'
            '<div class="nu-subtitle">'
            'Gestión segura de clientes, causas, agenda y seguimiento del estudio.'
            '</div>'
            '</div>'
            '</div>'
        )

    st.markdown(
        encabezado,
        unsafe_allow_html=True
    )


    # ========================================================
    # LOGIN
    # ========================================================
    if st.session_state.modo_acceso == "login":

        st.markdown(
            (
                '<div class="nu-section-title">'
                'Acceso abogados'
                '</div>'
                '<div class="nu-section-text">'
                'Ingrese sus credenciales para acceder al panel privado.'
                '</div>'
            ),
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


        c1, c2 = st.columns(2)

        with c1:

            if st.button(
                "¿Olvidaste tu contraseña?",
                key="recuperar_password"
            ):

                st.session_state.modo_acceso = "recuperar"

                st.rerun()


        with c2:

            if st.button(
                "← Volver al sitio público",
                key="volver_publico"
            ):

                st.switch_page(
                    "paginas/publico_inicio.py"
                )


    # ========================================================
    # RECUPERAR CONTRASEÑA
    # ========================================================
    elif st.session_state.modo_acceso == "recuperar":

        st.markdown(
            (
                '<div class="nu-section-title">'
                'Recuperar contraseña'
                '</div>'
                '<div class="nu-section-text">'
                'Ingrese el correo asociado a su cuenta. '
                'Le enviaremos un código de recuperación.'
                '</div>'
            ),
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


    # ========================================================
    # VERIFICAR CÓDIGO
    # ========================================================
    elif st.session_state.modo_acceso == "codigo":

        st.markdown(
            (
                '<div class="nu-section-title">'
                'Verificar código'
                '</div>'
                '<div class="nu-section-text">'
                'Ingrese el código recibido en su correo.'
                '</div>'
            ),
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


    # ========================================================
    # NUEVA CONTRASEÑA
    # ========================================================
    elif st.session_state.modo_acceso == "nueva_clave":

        st.markdown(
            (
                '<div class="nu-section-title">'
                'Nueva contraseña'
                '</div>'
                '<div class="nu-section-text">'
                'Defina una nueva contraseña segura para su cuenta.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        with st.form("nueva_password_form"):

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

                    st.session_state.modo_acceso = "login"

                    st.session_state.correo_recuperacion = ""

                    st.session_state.mensaje_acceso = (
                        "Contraseña actualizada correctamente."
                    )

                    st.rerun()


    # ========================================================
    # PIE
    # ========================================================
    st.markdown(
        (
            '<div class="nu-security">'
            '🔒 Acceso exclusivo para usuarios autorizados. '
            'La información de clientes y causas es confidencial.'
            '</div>'
        ),
        unsafe_allow_html=True
    )
