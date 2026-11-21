import base64
from pathlib import Path

import streamlit as st
from lib import db


# ------------------------------------------------------------
# CONFIGURACIÓN DE ESTADO
# ------------------------------------------------------------
if "modo_acceso" not in st.session_state:
    st.session_state.modo_acceso = "login"

if "correo_recuperacion" not in st.session_state:
    st.session_state.correo_recuperacion = ""

if "mensaje_acceso" not in st.session_state:
    st.session_state.mensaje_acceso = ""


# ------------------------------------------------------------
# UTILIDADES
# ------------------------------------------------------------
def imagen_a_base64(ruta: str) -> str | None:
    p = Path(ruta)
    if not p.exists():
        return None
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    data = base64.b64encode(p.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{data}"


def render_panel_izquierdo():
    logo_data = None

    for ruta in [
        "assets/logo_estudio.png",
        "assets/logo_estudio.jpeg",
        "assets/logo_estudio.jpg",
    ]:
        logo_data = imagen_a_base64(ruta)
        if logo_data:
            break

    if logo_data:
        logo_html = f"""
        <div class="nu-logo-wrap">
            <img src="{logo_data}" class="nu-logo" alt="Logo estudio">
        </div>
        """
    else:
        logo_html = """
        <div class="nu-wordmark">NU Abogados</div>
        """

    html = f"""
    <div class="nu-left-card">
        {logo_html}

        <div class="nu-left-title">
            Plataforma interna del estudio
        </div>

        <div class="nu-left-text">
            Administra citas, clientes, expedientes, audiencias, tareas y seguimiento de casos
            desde un solo lugar, de forma clara, segura y ordenada.
        </div>

        <div class="nu-left-highlight">
            Acceso exclusivo para usuarios autorizados.
        </div>

        <div class="nu-left-footer">
            La información contenida en esta plataforma es confidencial y de uso interno del estudio.
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


# ------------------------------------------------------------
# ESTILOS
# ------------------------------------------------------------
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
        max-width: 1400px;
        padding-top: 38px;
        padding-bottom: 32px;
        padding-left: 42px;
        padding-right: 42px;
    }

    /* columnas más separadas */
    div[data-testid="stHorizontalBlock"] {
        gap: 42px;
    }

    /* ---------------- LEFT PANEL ---------------- */
    .nu-left-card {
        background: linear-gradient(180deg, #102B4C 0%, #0E2440 100%);
        border-radius: 24px;
        min-height: 760px;
        padding: 42px 40px;
        color: white;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        box-shadow: 0 20px 40px rgba(16, 24, 40, 0.10);
    }

    .nu-logo-wrap {
        margin-bottom: 26px;
    }

    .nu-logo {
        width: 230px;
        max-width: 100%;
        border-radius: 12px;
        display: block;
    }

    .nu-wordmark {
        font-size: 34px;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: #FFFFFF;
        margin-bottom: 26px;
    }

    .nu-left-title {
        font-size: 26px;
        line-height: 1.25;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 18px;
        max-width: 360px;
    }

    .nu-left-text {
        font-size: 17px;
        line-height: 1.8;
        color: #D7E0EA;
        max-width: 390px;
        margin-bottom: 28px;
    }

    .nu-left-highlight {
        font-size: 15px;
        line-height: 1.6;
        font-weight: 600;
        color: #FFFFFF;
        padding: 14px 16px;
        border: 1px solid rgba(255,255,255,0.16);
        background: rgba(255,255,255,0.06);
        border-radius: 14px;
        max-width: 390px;
        margin-top: 8px;
    }

    .nu-left-footer {
        margin-top: auto;
        font-size: 14px;
        line-height: 1.7;
        color: #C9D4DF;
        max-width: 390px;
        padding-top: 28px;
    }

    /* ---------------- RIGHT PANEL ---------------- */
    .nu-right-top {
        padding-top: 32px;
        padding-bottom: 24px;
    }

    .nu-form-title {
        font-size: 40px;
        line-height: 1.1;
        font-weight: 800;
        color: #101828;
        margin-bottom: 12px;
        letter-spacing: -0.8px;
    }

    .nu-form-subtitle {
        font-size: 16px;
        line-height: 1.7;
        color: #667085;
        max-width: 620px;
        margin-bottom: 28px;
    }

    div[data-testid="stForm"] {
        background: #FFFFFF;
        border: 1px solid #E4E7EC;
        border-radius: 20px;
        padding: 28px 30px 26px 30px;
        box-shadow: 0 10px 30px rgba(16, 24, 40, 0.06);
    }

    div[data-testid="stTextInput"] label {
        color: #344054 !important;
        font-weight: 600 !important;
        margin-bottom: 6px !important;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 12px !important;
        border: 1px solid #D0D5DD !important;
        min-height: 48px !important;
        background: #FFFFFF !important;
        color: #101828 !important;
    }

    div[data-testid="stTextInput"] input:focus {
        border-color: #102B4C !important;
        box-shadow: 0 0 0 1px #102B4C !important;
    }

    div[data-testid="stFormSubmitButton"] button {
        background: #102B4C !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        min-height: 50px !important;
        font-weight: 700 !important;
        font-size: 15px !important;
    }

    div[data-testid="stFormSubmitButton"] button:hover {
        background: #15375F !important;
        color: #FFFFFF !important;
    }

    div[data-testid="stButton"] button {
        background: transparent !important;
        border: none !important;
        color: #102B4C !important;
        font-weight: 600 !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
        box-shadow: none !important;
    }

    div[data-testid="stButton"] button:hover {
        background: transparent !important;
        color: #15375F !important;
    }

    div[data-testid="stAlert"] {
        border-radius: 14px;
    }

    .nu-bottom-links {
        margin-top: 18px;
    }

    /* responsive */
    @media (max-width: 900px) {
        .block-container {
            padding-left: 20px;
            padding-right: 20px;
        }

        .nu-left-card {
            min-height: auto;
        }

        .nu-form-title {
            font-size: 30px;
        }

        .nu-right-top {
            padding-top: 8px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# LAYOUT
# ------------------------------------------------------------
col_izq, col_der = st.columns([0.9, 1.35])

with col_izq:
    render_panel_izquierdo()

with col_der:
    st.markdown('<div class="nu-right-top">', unsafe_allow_html=True)

    # =========================================================
    # LOGIN
    # =========================================================
    if st.session_state.modo_acceso == "login":

        st.markdown(
            """
            <div class="nu-form-title">Acceso abogados</div>
            <div class="nu-form-subtitle">
                Ingrese con su correo autorizado para acceder al panel interno del estudio
                y gestionar la información de clientes, agenda y expedientes.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.mensaje_acceso:
            st.success(st.session_state.mensaje_acceso)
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
                use_container_width=True,
                type="primary"
            )

        if ingresar:
            if not email.strip() or not clave:
                st.error("Debe ingresar su correo y contraseña.")
            else:
                error = db.iniciar_sesion(email, clave)
                if error:
                    st.error(error)
                else:
                    st.rerun()

        st.markdown('<div class="nu-bottom-links">', unsafe_allow_html=True)
        c1, c2 = st.columns(2)

        with c1:
            if st.button("¿Olvidaste tu contraseña?"):
                st.session_state.modo_acceso = "recuperar"
                st.rerun()

        with c2:
            if st.button("← Volver al sitio público"):
                st.switch_page("paginas/publico_inicio.py")

        st.markdown("</div>", unsafe_allow_html=True)

    # =========================================================
    # RECUPERAR
    # =========================================================
    elif st.session_state.modo_acceso == "recuperar":

        st.markdown(
            """
            <div class="nu-form-title">Recuperar contraseña</div>
            <div class="nu-form-subtitle">
                Ingrese el correo asociado a su cuenta. Le enviaremos un código de verificación
                para continuar con el cambio de contraseña.
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("recuperar_form"):
            email = st.text_input(
                "Correo electrónico",
                value=st.session_state.correo_recuperacion,
                placeholder="nuabogados.app@gmail.com"
            )

            enviar = st.form_submit_button(
                "Enviar código",
                use_container_width=True,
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
                    st.success("Se envió el código de recuperación.")
                    st.rerun()

        if st.button("← Volver al inicio de sesión"):
            st.session_state.modo_acceso = "login"
            st.rerun()

    # =========================================================
    # VERIFICAR CÓDIGO
    # =========================================================
    elif st.session_state.modo_acceso == "codigo":

        st.markdown(
            """
            <div class="nu-form-title">Verificar código</div>
            <div class="nu-form-subtitle">
                Ingrese el código recibido en su correo para validar la recuperación de la cuenta.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.info(f"Código enviado a: {st.session_state.correo_recuperacion}")

        with st.form("codigo_form"):
            codigo = st.text_input(
                "Código de recuperación",
                placeholder="Ingrese el código"
            )

            verificar = st.form_submit_button(
                "Verificar código",
                use_container_width=True,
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

    # =========================================================
    # NUEVA CONTRASEÑA
    # =========================================================
    elif st.session_state.modo_acceso == "nueva_clave":

        st.markdown(
            """
            <div class="nu-form-title">Nueva contraseña</div>
            <div class="nu-form-subtitle">
                Defina una nueva contraseña segura para su cuenta.
            </div>
            """,
            unsafe_allow_html=True,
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
                use_container_width=True,
                type="primary"
            )

        if guardar:
            if len(nueva) < 8:
                st.error("La contraseña debe tener al menos 8 caracteres.")
            elif nueva != confirmar:
                st.error("Las contraseñas no coinciden.")
            else:
                error = db.cambiar_contrasena(nueva)
                if error:
                    st.error(error)
                else:
                    st.session_state.modo_acceso = "login"
                    st.session_state.correo_recuperacion = ""
                    st.session_state.mensaje_acceso = "Contraseña actualizada correctamente."
                    st.rerun()

        if st.button("← Volver al inicio"):
            st.session_state.modo_acceso = "login"
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
