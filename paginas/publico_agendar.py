"""
Reserva pública NU Abogados.

Usa únicamente las funciones públicas:
- bloques_disponibles()
- agendar_reunion()

No consulta directamente tablas de clientes.
"""

from datetime import date, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import MODALIDADES, normalizar_rut, validar_reserva


# =========================================================
# CONFIGURACIÓN
# =========================================================

VALOR_CONSULTA = "$30.000"


# =========================================================
# ESTILOS
# =========================================================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* CABECERA */

    .nu-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 18px;
        border-bottom: 1px solid #e6e6e6;
        margin-bottom: 32px;
    }

    .nu-brand {
        font-size: 22px;
        font-weight: 700;
        color: #17233c;
        letter-spacing: -0.3px;
    }

    .nu-step {
        font-size: 13px;
        color: #777;
        text-align: right;
    }

    /* TÍTULOS */

    .section-title {
        font-size: 22px;
        font-weight: 700;
        color: #17233c;
        margin-bottom: 4px;
    }

    .section-subtitle {
        font-size: 14px;
        color: #727272;
        margin-bottom: 24px;
    }

    /* TARJETAS */

    .nu-card {
        background: #ffffff;
        border: 1px solid #e4e7eb;
        border-radius: 14px;
        padding: 22px 24px;
        margin-bottom: 20px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.025);
    }

    .selected-box {
        background: #f7f8fa;
        border: 1px solid #e1e5ea;
        border-radius: 10px;
        padding: 15px 17px;
        margin-bottom: 20px;
    }

    .selected-label {
        color: #777;
        font-size: 12px;
        margin-bottom: 3px;
    }

    .selected-value {
        color: #17233c;
        font-size: 15px;
        font-weight: 600;
    }

    /* CONFIRMACIÓN */

    .success-icon {
        width: 58px;
        height: 58px;
        border-radius: 50%;
        background: #edf7f1;
        color: #27794b;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 29px;
        font-weight: 600;
        margin: 5px auto 18px auto;
    }

    .success-title {
        text-align: center;
        font-size: 30px;
        font-weight: 700;
        color: #17233c;
        margin-bottom: 6px;
    }

    .success-subtitle {
        text-align: center;
        color: #747474;
        font-size: 15px;
        margin-bottom: 30px;
    }

    .reservation-code {
        text-align: center;
        background: #f6f7f9;
        border: 1px solid #e1e4e8;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 25px;
    }

    .reservation-code-label {
        color: #737373;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }

    .reservation-code-value {
        color: #17233c;
        font-size: 25px;
        font-weight: 700;
        margin-top: 5px;
    }

    .summary-row {
        display: flex;
        justify-content: space-between;
        gap: 20px;
        padding: 13px 0;
        border-bottom: 1px solid #eeeeee;
    }

    .summary-label {
        color: #777;
        font-size: 14px;
    }

    .summary-value {
        color: #20242c;
        font-size: 14px;
        font-weight: 600;
        text-align: right;
    }

    .price-box {
        background: #f8f8f8;
        border-radius: 10px;
        padding: 16px;
        margin-top: 18px;
        margin-bottom: 18px;
    }

    .price-title {
        font-weight: 600;
        color: #17233c;
        margin-bottom: 5px;
    }

    .price-text {
        font-size: 13px;
        color: #686868;
    }

    /* WIDGETS STREAMLIT */

    div[data-testid="stForm"] {
        border: none;
        padding: 0;
    }

    div[data-baseweb="select"] > div {
        border-radius: 8px;
    }

    div[data-baseweb="input"] > div {
        border-radius: 8px;
    }

    textarea {
        border-radius: 8px !important;
    }

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] button {
        border-radius: 8px;
        min-height: 42px;
        font-weight: 600;
    }

    div[data-testid="stFormSubmitButton"] button[kind="primary"] {
        background: #17233c;
        border-color: #17233c;
    }

    div[data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
        background: #223252;
        border-color: #223252;
    }

    /* MOBILE */

    @media (max-width: 700px) {

        .block-container {
            padding-top: 1rem;
        }

        .nu-header {
            align-items: flex-start;
        }

        .nu-step {
            font-size: 11px;
        }

        .success-title {
            font-size: 25px;
        }

        .summary-row {
            flex-direction: column;
            gap: 3px;
        }

        .summary-value {
            text-align: left;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# PANTALLA DE CONFIRMACIÓN
# =========================================================

if st.session_state.get("reserva_ok"):

    r = st.session_state.reserva_ok

    st.markdown(
        """
        <div class="nu-header">
            <div class="nu-brand">NU Abogados</div>
            <div class="nu-step">
                Paso 3 de 3 · Confirmación
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="success-icon">✓</div>

        <div class="success-title">
            Tu reunión está agendada
        </div>

        <div class="success-subtitle">
            Tu hora quedó reservada. Guarda este resumen de tu reserva.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="reservation-code">

            <div class="reservation-code-label">
                N° de reserva
            </div>

            <div class="reservation-code-value">
                {r["codigo"]}
            </div>

        </div>

        <div class="nu-card">

            <div class="summary-row">
                <div class="summary-label">
                    Fecha
                </div>

                <div class="summary-value">
                    {ui.fecha_larga(r["fecha"])}
                </div>
            </div>

            <div class="summary-row">
                <div class="summary-label">
                    Horario
                </div>

                <div class="summary-value">
                    {ui.hora(r["inicio"])} a {ui.hora(r["fin"])}
                </div>
            </div>

            <div class="summary-row">
                <div class="summary-label">
                    Modalidad
                </div>

                <div class="summary-value">
                    {str(r["modalidad"]).capitalize()}
                </div>
            </div>

            <div class="summary-row">
                <div class="summary-label">
                    A nombre de
                </div>

                <div class="summary-value">
                    {r["nombre"]}
                </div>
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="price-box">

            <div class="price-title">
                Valor de la consulta: {VALOR_CONSULTA}
            </div>

            <div class="price-text">
                Si corresponde realizar el pago mediante transferencia,
                el estudio le indicará los datos necesarios para completar
                la confirmación.
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "Si necesita cambiar o cancelar su hora, comuníquese directamente "
        "con el estudio e indique su número de reserva."
    )

    c1, c2 = st.columns(2)

    with c1:

        if st.button(
            "← Volver al inicio",
            use_container_width=True,
        ):

            del st.session_state.reserva_ok

            st.switch_page(
                "pages/publico_inicio.py"
            )

    with c2:

        if st.button(
            "Agendar otra reunión",
            type="primary",
            use_container_width=True,
        ):

            del st.session_state.reserva_ok

            st.rerun()

    st.stop()


# =========================================================
# CABECERA RESERVA
# =========================================================

st.markdown(
    """
    <div class="nu-header">

        <div class="nu-brand">
            NU Abogados
        </div>

        <div class="nu-step">
            Paso 1 y 2 de 3 · Reuniones de 1 hora<br>
            Lunes a viernes · 9:00 a 16:00
        </div>

    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# CARGAR DISPONIBILIDAD
# =========================================================

hoy = date.today()

try:

    bloques = db.rpc(
        "bloques_disponibles",
        {
            "p_desde": hoy,
            "p_hasta": hoy + timedelta(days=30),
        },
    )

except Exception:

    st.error(
        "No se pudo cargar la disponibilidad. "
        "Intente nuevamente en unos minutos."
    )

    st.stop()


if not bloques:

    st.info(
        "No hay horarios disponibles en los próximos 30 días. "
        "Comuníquese directamente con el estudio."
    )

    st.stop()


# =========================================================
# AGRUPAR BLOQUES POR DÍA
# =========================================================

por_dia: dict[str, list[dict]] = {}

for bloque_db in bloques:

    por_dia.setdefault(
        bloque_db["fecha"],
        [],
    ).append(bloque_db)


# =========================================================
# CONTENIDO PRINCIPAL
# =========================================================

col_horario, col_datos = st.columns(
    [1.05, 0.95],
    gap="large",
)


# =========================================================
# PASO 1 — HORARIO
# =========================================================

with col_horario:

    st.markdown(
        """
        <div class="section-title">
            1. Elige un horario
        </div>

        <div class="section-subtitle">
            Selecciona el día y una hora disponible para tu reunión.
        </div>
        """,
        unsafe_allow_html=True,
    )

    dia = st.selectbox(
        "Día",
        list(por_dia.keys()),
        format_func=ui.fecha_larga,
    )

    opciones = {
        f"{ui.hora(b['hora_inicio'])} – {ui.hora(b['hora_fin'])}": b
        for b in por_dia[dia]
    }

    etiqueta = st.radio(
        "Hora disponible",
        list(opciones.keys()),
    )

    bloque = opciones[etiqueta]

    st.caption(
        "Solo se muestran horarios disponibles. "
        "Las reuniones tienen una duración de 1 hora."
    )


# =========================================================
# PASO 2 — DATOS PERSONALES
# =========================================================

with col_datos:

    st.markdown(
        """
        <div class="section-title">
            2. Tus datos
        </div>

        <div class="section-subtitle">
            Completa la información para reservar tu reunión.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="selected-box">

            <div class="selected-label">
                Horario seleccionado
            </div>

            <div class="selected-value">
                {ui.fecha_larga(bloque["fecha"])}
                ·
                {ui.hora(bloque["hora_inicio"])}
                a
                {ui.hora(bloque["hora_fin"])}
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form(
        "reserva",
        clear_on_submit=False,
    ):

        rut = st.text_input(
            "RUT *",
            placeholder="12345678-9",
            help="Ingrese su RUT sin puntos y con guion.",
        )

        nombre = st.text_input(
            "Nombre completo *",
            placeholder="Nombre y apellido",
        )

        c1, c2 = st.columns(2)

        telefono = c1.text_input(
            "Teléfono *",
            placeholder="+56 9 1234 5678",
        )

        email = c2.text_input(
            "Correo *",
            placeholder="nombre@correo.cl",
        )

        modalidad = st.radio(
            "Modalidad *",
            MODALIDADES,
            horizontal=True,
            format_func=str.capitalize,
        )

        motivo = st.text_area(
            "Motivo de la consulta *",
            placeholder=(
                "Cuéntanos brevemente tu caso "
                "(máximo 500 caracteres)"
            ),
            max_chars=500,
            height=110,
        )

        st.markdown(
            f"""
            <div style="
                margin-top:12px;
                margin-bottom:16px;
                color:#555;
                font-size:13px;
            ">

                <strong>
                    Valor de la consulta:
                </strong>

                {VALOR_CONSULTA}

                <br>

                El pago se realiza por transferencia.

            </div>
            """,
            unsafe_allow_html=True,
        )

        enviar = st.form_submit_button(
            "Confirmar reunión",
            type="primary",
            use_container_width=True,
        )

        st.caption(
            "No necesitas crear una cuenta. "
            "Al confirmar, el horario queda reservado para ti."
        )


# =========================================================
# PROCESAR RESERVA
# =========================================================

if enviar:

    datos = {
        "id_bloque": bloque["id_bloque"],
        "rut": normalizar_rut(rut),
        "nombre_completo": nombre.strip(),
        "telefono": telefono.strip(),
        "email": email.strip(),
        "modalidad": modalidad,
        "motivo": motivo.strip(),
    }

    errores = validar_reserva(datos)

    if errores:

        ui.errores(errores)

    else:

        try:

            codigo = db.rpc(
                "agendar_reunion",
                {
                    "p_id_bloque": datos["id_bloque"],
                    "p_rut": datos["rut"],
                    "p_nombre": datos["nombre_completo"],
                    "p_telefono": datos["telefono"],
                    "p_email": datos["email"],
                    "p_modalidad": datos["modalidad"],
                    "p_motivo": datos["motivo"],
                },
            )

        except Exception as e:

            st.error(
                db.mensaje_error(e)
            )

        else:

            st.session_state.reserva_ok = {
                "codigo": codigo,
                "fecha": bloque["fecha"],
                "inicio": bloque["hora_inicio"],
                "fin": bloque["hora_fin"],
                "modalidad": modalidad,
                "nombre": datos["nombre_completo"],
            }

            st.rerun()
