import base64
from pathlib import Path

import streamlit as st

from lib import db


# =========================================================
# ESTADO
# =========================================================
if "modo_acceso" not in st.session_state:
    st.session_state.modo_acceso = "login"

if "correo_recuperacion" not in st.session_state:
    st.session_state.correo_recuperacion = ""

if "mensaje_acceso" not in st.session_state:
    st.session_state.mensaje_acceso = ""


# =========================================================
# UTILIDADES
# =========================================================
def imagen_a_base64(ruta: str) -> str | None:
    archivo = Path(ruta)

    if not archivo.exists():
        return None

    extension = archivo.suffix.lower()

    if extension == ".png":
        mime = "image/png"
    else:
        mime = "image/jpeg"

    contenido = base64.b64encode(archivo.read_bytes()).decode("utf-8")
    return f"data:{mime};base64,{contenido}"


def obtener_logo_html() -> str:
    rutas_logo = [
        "assets/logo_estudio.jpg",
        "assets/logo_estudio.jpeg",
        "assets/logo_estudio.png",
    ]

    for ruta in rutas_logo:
        logo = imagen_a_base64(ruta)
        if logo:
            return f'<img src="{logo}" class="nu-logo" alt="Logo NU Abogados">'

    return '<div class="nu-wordmark">NU Abogados</div>'


# =========================================================
# ESTILOS
# =========================================================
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

/* ocultar sidebar */
section[data-testid="stSidebar"] {
    display: none;
}

.block-container {
    max-width: 1420px;
    padding-top: 26px;
    padding-bottom: 36px;
    padding-left: 28px;
    padding-right: 28px;
}

/* tarjeta principal azul */
.nu-hero {
    background: linear-gradient(180deg, #102B4C 0%, #0D2643 100%);
    border-radius: 28px;
    padding: 34px;
    box-shadow: 0 24px 60px rgba(16, 24, 40, 0.12);
    margin-bottom: 24px;
}

/* espacio entre columnas */
div[data-testid="stHorizontalBlock"] {
    gap: 32px;
}

/* columnas internas */
.nu-left-card,
.nu-right-card {
    min-height: 690px;
}

/* izquierda */
.nu-left-card {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    color: #FFFFFF;
}

.nu-left-top {
    max-width: 420px;
}

.nu-logo {
    width: 140px;
    max-width: 100%;
    border-radius: 16px;
    display: block;
    margin-bottom: 28px;
}

.nu-wordmark {
    color: #FFFFFF;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 26px;
}

.nu-left-title {
    color: #FFFFFF;
    font-size: 20px;
    line-height: 1.35;
    font-weight: 800;
    margin-bottom: 14px;
}

.nu-left-text {
    color: #D9E3EC;
    font-size: 15px;
    line-height: 1.85;
    margin-bottom: 22px;
}

.nu-left-badge {
    display: inline-block;
    padding: 14px 18px;
    border-radius: 12px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.16);
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 600;
    line-height: 1.5;
}

.nu-left-footer {
    border-top: 1px solid rgba(255,255,255,0.15);
    padding-top: 18px;
    color: #C9D5E0;
    font-size: 13px;
    line-height: 1.7;
    max-width: 420px;
}

/* derecha */
.nu-right-card {
    color: #FFFFFF;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.nu-form-title {
    color: #FFFFFF;
    font-size: 40px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 10px;
}

.nu-form-subtitle {
    color: #D9E3EC;
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 22px;
    max-width: 700px;
}

/* card blanca del formulario */
div[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid rgba(228, 231, 236, 0.75);
    border-radius: 20px;
    padding: 24px 24px 20px 24px;
    box-shadow: 0 12px 30px rgba(16, 24, 40, 0.08);
}

/* labels */
div[data-testid="stTextInput"] label {
    color: #344054 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
}

/* inputs */
div[data-testid="stTextInput"] input {
    min-height: 48px !important;
    border-radius: 10px !important;
    border: 1px solid #D0D5DD !important;
    background: #FFFFFF !important;
    color: #101828 !important;
    padding-left: 14px !important;
}

/* botón principal */
div[data-testid="stFormSubmitButton"] button {
    width: 100%;
    min-height: 50px;
    border-radius: 11px !important;
    border: none !important;
    background: #102B4C !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 15px !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #173A63 !important;
    color: #FFFFFF !important;
}

/* botones tipo enlace */
div[data-testid="stButton"] button {
    background: transparent !important;
    color: #EAF2FA !important;
    border: none !important;
    box-shadow: none !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    justify-content: flex-start !important;
}

div[data-testid="stButton"] button:hover {
    background: transparent !important;
    color: #FFFFFF !important;
}

/* alertas */
div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* responsive */
@media (max-width: 900px) {
    .block-container {
        padding-left: 14px;
        padding-right: 14px;
        padding-top: 18px;
    }

    .nu-hero {
        padding: 20px;
    }

    .nu-left-card,
    .nu-right-card {
        min-height: auto;
    }

    .nu-form-title {
        font-size: 30px;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# =========================================================
# ESTRUCTURA PRINCIPAL
# =========================================================
st.markdown('<div class="nu-hero">', unsafe_allow_html=True)

col_izq, col_der = st.columns([0.9, 1.15])

with col_izq:
    logo_html = obtener_logo_html()

    st.markdown(
        f"""
        <div class="nu-left-card">
            <div class="nu-left-top">
                {logo_html}
                <div class="nu-left-title">Acceso privado NU Abogados</div>
                <div class="nu-left-text">
                    Plataforma interna para administrar citas, clientes,
                    causas, audiencias, tareas y seguimiento del estudio
                    en un entorno claro, seguro y profesional.
                </div>
                <div class="nu-left-badge">
                    Acceso exclusivo para usuarios autorizados.
                </div>
            </div>

            <div class="nu-left-footer">
                La información contenida en esta plataforma es confidencial
                y de uso interno del estudio.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_der:
    st.markdown('<div class="nu-right-card">', unsafe_allow_html=True)

    # =====================================================
    # LOGIN
    # =====================================================
    if st.session_state.modo_acceso == "login":
        st.markdown(
            """
            <div class="nu-form-title">Acceso abogados</div>
            <div class="nu-form-subtitle">
                Ingrese con sus credenciales para acceder al panel interno
                y gestionar la información del estudio.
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
                placeholder="nuabogados.app@gmail.com",
            )
            clave = st.text_input(
                "Contraseña",
                type="password",
                placeholder="Ingrese su contraseña",
            )

            ingresar = st.form_submit_button(
                "Ingresar al panel",
                type="primary",
                use_container_width=True,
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

        c1, c2 = st.columns(2)

        with c1:
            if st.button("¿Olvidaste tu contraseña?", key="btn_olvide"):
                st.session_state.modo_acceso = "recuperar"
                st.rerun()

        with c2:
            if st.button("← Volver al sitio público", key="btn_volver_publico"):
                st.switch_page("paginas/publico_inicio.py")

    # =====================================================
    # RECUPERAR
    # =====================================================
    elif st.session_state.modo_acceso == "recuperar":
        st.markdown(
            """
            <div class="nu-form-title">Recuperar contraseña</div>
            <div class="nu-form-subtitle">
                Ingrese el correo asociado a su cuenta y le enviaremos
                un código de recuperación.
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("recuperar_form"):
            email = st.text_input(
                "Correo electrónico",
                value=st.session_state.correo_recuperacion,
                placeholder="nuabogados.app@gmail.com",
            )

            enviar = st.form_submit_button(
                "Enviar código",
                type="primary",
                use_container_width=True,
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
                    st.success("Se envió el código de recuperación al correo.")
                    st.rerun()

        if st.button("← Volver al inicio de sesión", key="btn_volver_login"):
            st.session_state.modo_acceso = "login"
            st.rerun()

    # =====================================================
    # CÓDIGO
    # =====================================================
    elif st.session_state.modo_acceso == "codigo":
        st.markdown(
            """
            <div class="nu-form-title">Verificar código</div>
            <div class="nu-form-subtitle">
                Ingrese el código recibido por correo para continuar con la recuperación.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.info(f"Código enviado a {st.session_state.correo_recuperacion}")

        with st.form("codigo_form"):
            codigo = st.text_input(
                "Código de recuperación",
                placeholder="Ingrese el código recibido",
            )

            verificar = st.form_submit_button(
                "Verificar código",
                type="primary",
                use_container_width=True,
            )

        if verificar:
            if not codigo.strip():
                st.error("Ingrese el código recibido.")
            else:
                error = db.verificar_codigo_recuperacion(
                    st.session_state.correo_recuperacion,
                    codigo,
                )
                if error:
                    st.error(error)
                else:
                    st.session_state.modo_acceso = "nueva_clave"
                    st.rerun()

        if st.button("← Volver", key="btn_volver_recuperacion"):
            st.session_state.modo_acceso = "recuperar"
            st.rerun()

    # =====================================================
    # NUEVA CLAVE
    # =====================================================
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

        with st.form("nueva_password_form"):
            nueva = st.text_input(
                "Nueva contraseña",
                type="password",
                placeholder="Mínimo 8 caracteres",
            )
            confirmar = st.text_input(
                "Confirmar contraseña",
                type="password",
                placeholder="Repita la nueva contraseña",
            )

            guardar = st.form_submit_button(
                "Guardar nueva contraseña",
                type="primary",
                use_container_width=True,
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

    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)
