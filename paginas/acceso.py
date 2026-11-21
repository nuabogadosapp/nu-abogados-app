import base64
from pathlib import Path

import streamlit as st

from lib import db


# ============================================================
# ESTADO DE LA PANTALLA
# ============================================================
if "modo_acceso" not in st.session_state:
    st.session_state.modo_acceso = "login"

if "correo_recuperacion" not in st.session_state:
    st.session_state.correo_recuperacion = ""

if "mensaje_acceso" not in st.session_state:
    st.session_state.mensaje_acceso = ""


# ============================================================
# UTILIDADES
# ============================================================
def imagen_a_base64(ruta: str) -> str | None:
    archivo = Path(ruta)

    if not archivo.exists():
        return None

    extension = archivo.suffix.lower()

    if extension == ".png":
        mime = "image/png"
    else:
        mime = "image/jpeg"

    contenido = base64.b64encode(
        archivo.read_bytes()
    ).decode("utf-8")

    return f"data:{mime};base64,{contenido}"


def render_panel_izquierdo():
    logo_data = None

    rutas_logo = [
        "assets/logo_estudio.jpg",
        "assets/logo_estudio.jpeg",
        "assets/logo_estudio.png",
    ]

    for ruta in rutas_logo:
        logo_data = imagen_a_base64(ruta)

        if logo_data:
            break

    if logo_data:
        logo_html = (
            '<div class="nu-logo-wrap">'
            f'<img src="{logo_data}" class="nu-logo" alt="Logo NU Abogados">'
            "</div>"
        )
    else:
        logo_html = (
            '<div class="nu-wordmark">'
            "NU Abogados"
            "</div>"
        )

    html = (
        '<div class="nu-left-card">'
        + logo_html
        + '<div class="nu-left-title">'
        + "Acceso privado NU Abogados"
        + "</div>"
        + '<div class="nu-left-text">'
        + "Gestión centralizada de clientes, causas, agenda, "
        + "audiencias, tareas y seguimiento del estudio."
        + "</div>"
        + '<div class="nu-left-highlight">'
        + "Acceso exclusivo para usuarios autorizados."
        + "</div>"
        + '<div class="nu-left-footer">'
        + "La información contenida en esta plataforma es "
        + "confidencial y de uso interno del estudio."
        + "</div>"
        + "</div>"
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )


# ============================================================
# ESTILOS
# ============================================================
st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html,
body,
[class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: #F5F7FA;
}

/* Ocultar menú lateral en la pantalla de acceso */
section[data-testid="stSidebar"] {
    display: none;
}

/* Contenedor general */
.block-container {
    max-width: 1380px;
    padding-top: 42px;
    padding-bottom: 42px;
    padding-left: 42px;
    padding-right: 42px;
}

/* Separación entre las dos columnas */
div[data-testid="stHorizontalBlock"] {
    gap: 52px;
}


/* =========================================================
   PANEL IZQUIERDO
   ========================================================= */

.nu-left-card {
    background: linear-gradient(
        180deg,
        #102B4C 0%,
        #0E2440 100%
    );

    min-height: 735px;

    border-radius: 24px;

    padding: 42px 42px;

    box-sizing: border-box;

    box-shadow:
        0 20px 45px rgba(16, 24, 40, 0.12);

    display: flex;
    flex-direction: column;

    color: #FFFFFF;
}

.nu-logo-wrap {
    width: 100%;
    margin-bottom: 38px;
}

.nu-logo {
    display: block;

    width: 190px;
    max-width: 100%;

    margin-left: auto;
    margin-right: auto;

    border-radius: 14px;
}

.nu-wordmark {
    font-size: 34px;

    font-weight: 800;

    color: #FFFFFF;

    margin-bottom: 40px;
}

.nu-left-title {
    font-size: 27px;

    font-weight: 700;

    line-height: 1.3;

    color: #FFFFFF;

    margin-bottom: 18px;

    max-width: 350px;
}

.nu-left-text {
    font-size: 16px;

    line-height: 1.8;

    color: #D8E2EC;

    max-width: 380px;

    margin-bottom: 30px;
}

.nu-left-highlight {
    display: inline-block;

    max-width: 350px;

    padding: 14px 17px;

    border-radius: 12px;

    background:
        rgba(255, 255, 255, 0.07);

    border:
        1px solid rgba(255, 255, 255, 0.15);

    color: #FFFFFF;

    font-size: 14px;

    font-weight: 600;

    line-height: 1.6;
}

.nu-left-footer {
    margin-top: 250px;

    padding-top: 22px;

    border-top:
        1px solid rgba(255, 255, 255, 0.12);

    color: #C8D4DF;

    font-size: 13px;

    line-height: 1.7;

    max-width: 380px;
}


/* =========================================================
   PARTE DERECHA
   ========================================================= */

.nu-right-space {
    height: 95px;
}

.nu-form-title {
    color: #101828;

    font-size: 38px;

    font-weight: 800;

    line-height: 1.15;

    letter-spacing: -0.7px;

    margin-bottom: 12px;
}

.nu-form-subtitle {
    color: #667085;

    font-size: 16px;

    line-height: 1.7;

    max-width: 650px;

    margin-bottom: 28px;
}


/* =========================================================
   FORMULARIO
   ========================================================= */

div[data-testid="stForm"] {
    background: #FFFFFF;

    border:
        1px solid #E4E7EC;

    border-radius: 20px;

    padding:
        30px 32px 30px 32px;

    box-shadow:
        0 10px 30px rgba(16, 24, 40, 0.06),
        0 1px 2px rgba(16, 24, 40, 0.04);
}


/* Etiquetas */
div[data-testid="stTextInput"] label {
    color: #344054 !important;

    font-weight: 600 !important;

    font-size: 14px !important;
}


/* Inputs */
div[data-testid="stTextInput"] input {
    min-height: 48px !important;

    border-radius: 11px !important;

    border:
        1px solid #D0D5DD !important;

    background:
        #FFFFFF !important;

    color:
        #101828 !important;

    padding-left:
        14px !important;
}

div[data-testid="stTextInput"] input:focus {
    border-color:
        #102B4C !important;

    box-shadow:
        0 0 0 1px #102B4C !important;
}


/* =========================================================
   BOTÓN PRINCIPAL
   ========================================================= */

div[data-testid="stFormSubmitButton"] button {
    width: 100%;

    min-height: 50px;

    background:
        #102B4C !important;

    color:
        #FFFFFF !important;

    border:
        none !important;

    border-radius:
        11px !important;

    font-size:
        15px !important;

    font-weight:
        700 !important;

    transition:
        0.2s ease;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background:
        #173A63 !important;

    color:
        #FFFFFF !important;
}


/* =========================================================
   BOTONES TIPO ENLACE
   ========================================================= */

div[data-testid="stButton"] button {
    background:
        transparent !important;

    color:
        #102B4C !important;

    border:
        none !important;

    box-shadow:
        none !important;

    padding-left:
        0 !important;

    padding-right:
        0 !important;

    font-size:
        14px !important;

    font-weight:
        600 !important;
}

div[data-testid="stButton"] button:hover {
    background:
        transparent !important;

    color:
        #24527D !important;
}


/* Alertas */
div[data-testid="stAlert"] {
    border-radius: 12px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (max-width: 900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
        padding-top: 20px;
    }

    div[data-testid="stHorizontalBlock"] {
        gap: 24px;
    }

    .nu-left-card {
        min-height: auto;
    }

    .nu-left-footer {
        margin-top: 70px;
    }

    .nu-right-space {
        height: 20px;
    }

    .nu-form-title {
        font-size: 30px;
    }
}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# ESTRUCTURA DE LA PÁGINA
# ============================================================
columna_izquierda, columna_derecha = st.columns(
    [0.90, 1.30]
)


# ============================================================
# PANEL IZQUIERDO
# ============================================================
with columna_izquierda:
    render_panel_izquierdo()


# ============================================================
# PANEL DERECHO
# ============================================================
with columna_derecha:

    st.markdown(
        '<div class="nu-right-space"></div>',
        unsafe_allow_html=True
    )

    # ========================================================
    # LOGIN
    # ========================================================
    if st.session_state.modo_acceso == "login":

        st.markdown(
            '<div class="nu-form-title">'
            "Acceso abogados"
            "</div>"
            '<div class="nu-form-subtitle">'
            "Ingrese con sus credenciales para acceder al "
            "panel interno y gestionar la información del estudio."
            "</div>",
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

        enlace_1, enlace_2 = st.columns(2)

        with enlace_1:

            if st.button(
                "¿Olvidaste tu contraseña?",
                key="recuperar_password"
            ):

                st.session_state.modo_acceso = "recuperar"

                st.rerun()

        with enlace_2:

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
            '<div class="nu-form-title">'
            "Recuperar contraseña"
            "</div>"
            '<div class="nu-form-subtitle">'
            "Ingrese el correo asociado a su cuenta. "
            "Le enviaremos un código para verificar su identidad."
            "</div>",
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

                    st.session_state.modo_acceso = (
                        "codigo"
                    )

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
            '<div class="nu-form-title">'
            "Verificar código"
            "</div>"
            '<div class="nu-form-subtitle">'
            "Ingrese el código enviado a su correo "
            "para continuar con la recuperación."
            "</div>",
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
            key="volver_recuperar"
        ):

            st.session_state.modo_acceso = "recuperar"

            st.rerun()


    # ========================================================
    # NUEVA CONTRASEÑA
    # ========================================================
    elif st.session_state.modo_acceso == "nueva_clave":

        st.markdown(
            '<div class="nu-form-title">'
            "Nueva contraseña"
            "</div>"
            '<div class="nu-form-subtitle">'
            "Defina una nueva contraseña segura para "
            "su cuenta de acceso."
            "</div>",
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
                        "Contraseña actualizada "
                        "correctamente."
                    )

                    st.rerun()
