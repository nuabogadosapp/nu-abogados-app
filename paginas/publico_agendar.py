"""
Reserva pública: usa solo las funciones bloques_disponibles() y agendar_reunion(),
que Supabase permite a visitantes sin sesión. No lee ninguna tabla de clientes.
"""

import calendar
from datetime import date, datetime, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import MODALIDADES, normalizar_rut, validar_reserva


# =========================================================
# CONFIGURACIÓN
# =========================================================

VALOR_CONSULTA = "$30.000"
DIAS_DISPONIBILIDAD = 30

MESES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}

DIAS_SEMANA = [
    "Lun",
    "Mar",
    "Mié",
    "Jue",
    "Vie",
    "Sáb",
    "Dom",
]


# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def convertir_fecha(valor):
    """Convierte una fecha recibida desde Supabase a date."""

    if isinstance(valor, datetime):
        return valor.date()

    if isinstance(valor, date):
        return valor

    return date.fromisoformat(str(valor)[:10])


def primer_dia_mes(fecha):
    return date(
        fecha.year,
        fecha.month,
        1,
    )


def mes_anterior(fecha):
    if fecha.month == 1:
        return date(
            fecha.year - 1,
            12,
            1,
        )

    return date(
        fecha.year,
        fecha.month - 1,
        1,
    )


def mes_siguiente(fecha):
    if fecha.month == 12:
        return date(
            fecha.year + 1,
            1,
            1,
        )

    return date(
        fecha.year,
        fecha.month + 1,
        1,
    )


def fecha_del_bloque(bloque):
    return convertir_fecha(
        bloque["fecha"]
    )


# =========================================================
# ESTILOS
# =========================================================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1250px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .section-title {
        font-size: 22px;
        font-weight: 700;
        color: #17233c;
        margin-bottom: 4px;
    }

    .section-subtitle {
        font-size: 14px;
        color: #727272;
        margin-bottom: 22px;
    }

    .calendar-title {
        text-align: center;
        font-size: 18px;
        font-weight: 700;
        color: #17233c;
        padding-top: 9px;
    }

    .calendar-day-name {
        text-align: center;
        font-size: 12px;
        font-weight: 700;
        color: #777777;
        padding: 8px 0;
    }

    .hours-title {
        font-size: 15px;
        font-weight: 700;
        color: #17233c;
        margin-top: 18px;
        margin-bottom: 10px;
    }

    .selected-box {
        background: #f7f8fa;
        border: 1px solid #e1e5ea;
        border-radius: 10px;
        padding: 15px 17px;
        margin-bottom: 20px;
    }

    .selected-label {
        color: #777777;
        font-size: 12px;
        margin-bottom: 3px;
    }

    .selected-value {
        color: #17233c;
        font-size: 15px;
        font-weight: 600;
    }

    .calendar-legend {
        font-size: 12px;
        color: #777777;
        margin-top: 12px;
    }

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

    .summary-card {
        background: #ffffff;
        border: 1px solid #e4e7eb;
        border-radius: 14px;
        padding: 22px 24px;
        margin-bottom: 20px;
    }

    .summary-row {
        display: flex;
        justify-content: space-between;
        gap: 20px;
        padding: 13px 0;
        border-bottom: 1px solid #eeeeee;
    }

    .summary-row:last-child {
        border-bottom: none;
    }

    .summary-label {
        color: #777777;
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
        border: 1px solid #eeeeee;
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

    div[data-testid="stForm"] {
        border: none;
        padding: 0;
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

    @media (max-width: 700px) {

        .block-container {
            padding-top: 1rem;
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
# CABECERA
# =========================================================

def mostrar_cabecera(confirmacion=False):

    col_logo, col_info = st.columns(
        [1, 1]
    )

    with col_logo:
        st.markdown(
            "### NU Abogados"
        )

    with col_info:

        if confirmacion:

            st.markdown(
                "<div style='"
                "text-align:right;"
                "color:#777;"
                "font-size:13px;"
                "line-height:1.6;"
                "padding-top:10px;'>"
                "Paso 3 de 3 · Confirmación"
                "</div>",
                unsafe_allow_html=True,
            )

        else:

            st.markdown(
                "<div style='"
                "text-align:right;"
                "color:#777;"
                "font-size:13px;"
                "line-height:1.6;"
                "padding-top:8px;'>"
                "Paso 1 y 2 de 3 · Reuniones de 1 hora<br>"
                "Lunes a viernes · 9:00 a 16:00"
                "</div>",
                unsafe_allow_html=True,
            )

    st.divider()


# =========================================================
# CONFIRMACIÓN
# =========================================================

if st.session_state.get(
    "reserva_ok"
):

    r = st.session_state.reserva_ok

    mostrar_cabecera(
        confirmacion=True
    )

    st.markdown(
        "<div class='success-icon'>✓</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='success-title'>"
        "Tu reunión está agendada"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='success-subtitle'>"
        "Tu hora quedó reservada. "
        "Guarda este resumen de tu reserva."
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='reservation-code'>"
        f"<div class='reservation-code-label'>"
        f"N° de reserva"
        f"</div>"
        f"<div class='reservation-code-value'>"
        f"{r['codigo']}"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='summary-card'>"

        f"<div class='summary-row'>"
        f"<div class='summary-label'>"
        f"Fecha"
        f"</div>"
        f"<div class='summary-value'>"
        f"{ui.fecha_larga(r['fecha'])}"
        f"</div>"
        f"</div>"

        f"<div class='summary-row'>"
        f"<div class='summary-label'>"
        f"Horario"
        f"</div>"
        f"<div class='summary-value'>"
        f"{ui.hora(r['inicio'])} "
        f"a "
        f"{ui.hora(r['fin'])}"
        f"</div>"
        f"</div>"

        f"<div class='summary-row'>"
        f"<div class='summary-label'>"
        f"Modalidad"
        f"</div>"
        f"<div class='summary-value'>"
        f"{str(r['modalidad']).capitalize()}"
        f"</div>"
        f"</div>"

        f"<div class='summary-row'>"
        f"<div class='summary-label'>"
        f"A nombre de"
        f"</div>"
        f"<div class='summary-value'>"
        f"{r.get('nombre', '')}"
        f"</div>"
        f"</div>"

        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='price-box'>"
        f"<div class='price-title'>"
        f"Valor de la consulta: "
        f"{VALOR_CONSULTA}"
        f"</div>"
        f"<div class='price-text'>"
        f"El pago se realiza por transferencia."
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.info(
        "Si necesita cambiar o cancelar su hora, "
        "comuníquese directamente con el estudio "
        "e indique su número de reserva."
    )

    c1, c2 = st.columns(2)

    with c1:

        if st.button(
            "← Volver al inicio",
            use_container_width=True,
        ):

            del st.session_state.reserva_ok

            st.session_state.pop(
                "fecha_seleccionada",
                None,
            )

            st.session_state.pop(
                "bloque_seleccionado",
                None,
            )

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

            st.session_state.pop(
                "fecha_seleccionada",
                None,
            )

            st.session_state.pop(
                "bloque_seleccionado",
                None,
            )

            st.rerun()

    st.stop()


# =========================================================
# CABECERA PRINCIPAL
# =========================================================

mostrar_cabecera()


# =========================================================
# CARGAR DISPONIBILIDAD
# =========================================================

hoy = date.today()

hasta = (
    hoy
    + timedelta(
        days=DIAS_DISPONIBILIDAD
    )
)

try:

    bloques = db.rpc(
        "bloques_disponibles",
        {
            "p_desde": hoy,
            "p_hasta": hasta,
        },
    )

except Exception:

    st.error(
        "No se pudo cargar la disponibilidad. "
        "Intente nuevamente en unos minutos."
    )

    st.stop()


bloques = bloques or []


# =========================================================
# AGRUPAR BLOQUES POR FECHA
# =========================================================

por_fecha = {}

for bloque_db in bloques:

    fecha = fecha_del_bloque(
        bloque_db
    )

    por_fecha.setdefault(
        fecha,
        [],
    ).append(
        bloque_db
    )


for fecha in por_fecha:

    por_fecha[fecha].sort(
        key=lambda b: str(
            b["hora_inicio"]
        )
    )


# =========================================================
# INICIALIZAR MES DEL CALENDARIO
# =========================================================

mes_minimo = primer_dia_mes(
    hoy
)

mes_maximo = primer_dia_mes(
    hasta
)


if "mes_calendario" not in st.session_state:

    if bloques:

        primera_fecha = min(
            por_fecha.keys()
        )

        st.session_state.mes_calendario = (
            primer_dia_mes(
                primera_fecha
            )
        )

    else:

        st.session_state.mes_calendario = (
            mes_minimo
        )


mes_actual = (
    st.session_state.mes_calendario
)


# =========================================================
# VALIDAR FECHA SELECCIONADA
# =========================================================

fecha_seleccionada = (
    st.session_state.get(
        "fecha_seleccionada"
    )
)


fechas_del_mes = sorted(
    [
        fecha
        for fecha in por_fecha
        if (
            fecha.year == mes_actual.year
            and
            fecha.month == mes_actual.month
        )
    ]
)


if (
    fecha_seleccionada is None
    or fecha_seleccionada
    not in por_fecha
    or fecha_seleccionada.year
    != mes_actual.year
    or fecha_seleccionada.month
    != mes_actual.month
):

    if fechas_del_mes:

        st.session_state[
            "fecha_seleccionada"
        ] = fechas_del_mes[0]

    else:

        st.session_state[
            "fecha_seleccionada"
        ] = None


fecha_seleccionada = (
    st.session_state.get(
        "fecha_seleccionada"
    )
)


# =========================================================
# CONTENIDO PRINCIPAL
# =========================================================

col_calendario, col_datos = st.columns(
    [1.15, 0.85],
    gap="large",
)


# =========================================================
# PASO 1 — CALENDARIO MENSUAL
# =========================================================

with col_calendario:

    st.markdown(
        "<div class='section-title'>"
        "1. Elige un horario"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='section-subtitle'>"
        "Selecciona una fecha del calendario "
        "para ver sus horarios disponibles."
        "</div>",
        unsafe_allow_html=True,
    )


    # -----------------------------------------------------
    # NAVEGACIÓN DEL MES
    # -----------------------------------------------------

    nav_izq, nav_centro, nav_der = (
        st.columns(
            [1, 4, 1]
        )
    )

    with nav_izq:

        if st.button(
            "‹",
            key="mes_anterior",
            disabled=(
                mes_actual
                <= mes_minimo
            ),
            use_container_width=True,
        ):

            st.session_state[
                "mes_calendario"
            ] = mes_anterior(
                mes_actual
            )

            st.session_state.pop(
                "bloque_seleccionado",
                None,
            )

            st.rerun()


    with nav_centro:

        st.markdown(
            f"<div class='calendar-title'>"
            f"{MESES[mes_actual.month]} "
            f"{mes_actual.year}"
            f"</div>",
            unsafe_allow_html=True,
        )


    with nav_der:

        if st.button(
            "›",
            key="mes_siguiente",
            disabled=(
                mes_actual
                >= mes_maximo
            ),
            use_container_width=True,
        ):

            st.session_state[
                "mes_calendario"
            ] = mes_siguiente(
                mes_actual
            )

            st.session_state.pop(
                "bloque_seleccionado",
                None,
            )

            st.rerun()


    # -----------------------------------------------------
    # NOMBRES DE LOS DÍAS
    # -----------------------------------------------------

    columnas_semana = st.columns(7)

    for indice, nombre_dia in enumerate(
        DIAS_SEMANA
    ):

        with columnas_semana[indice]:

            st.markdown(
                f"<div class='calendar-day-name'>"
                f"{nombre_dia}"
                f"</div>",
                unsafe_allow_html=True,
            )


    # -----------------------------------------------------
    # CALENDARIO
    # -----------------------------------------------------

    calendario = calendar.Calendar(
        firstweekday=0
    )

    semanas = (
        calendario.monthdayscalendar(
            mes_actual.year,
            mes_actual.month,
        )
    )


    for numero_semana, semana in enumerate(
        semanas
    ):

        columnas = st.columns(7)

        for indice_dia, numero_dia in enumerate(
            semana
        ):

            with columnas[indice_dia]:

                if numero_dia == 0:

                    st.write("")

                    continue


                fecha_dia = date(
                    mes_actual.year,
                    mes_actual.month,
                    numero_dia,
                )


                bloques_dia = por_fecha.get(
                    fecha_dia,
                    [],
                )


                tiene_horas = (
                    len(bloques_dia) > 0
                )


                seleccionada = (
                    fecha_seleccionada
                    == fecha_dia
                )


                dentro_rango = (
                    hoy
                    <= fecha_dia
                    <= hasta
                )


                if tiene_horas:

                    if seleccionada:

                        texto_boton = (
                            f"✓ {numero_dia}"
                        )

                    else:

                        texto_boton = str(
                            numero_dia
                        )


                    if st.button(
                        texto_boton,
                        key=(
                            f"dia_"
                            f"{fecha_dia.isoformat()}"
                        ),
                        use_container_width=True,
                    ):

                        st.session_state[
                            "fecha_seleccionada"
                        ] = fecha_dia

                        st.session_state.pop(
                            "bloque_seleccionado",
                            None,
                        )

                        st.rerun()


                    cantidad = len(
                        bloques_dia
                    )


                    st.caption(
                        f"{cantidad} "
                        f"{'hora' if cantidad == 1 else 'horas'}"
                    )


                else:

                    st.button(
                        str(numero_dia),
                        key=(
                            f"dia_disabled_"
                            f"{fecha_dia.isoformat()}"
                        ),
                        disabled=True,
                        use_container_width=True,
                    )

                    if dentro_rango:

                        st.caption(
                            "Sin horas"
                        )

                    else:

                        st.caption("")


    st.markdown(
        "<div class='calendar-legend'>"
        "Los días habilitados tienen horas "
        "disponibles para reservar."
        "</div>",
        unsafe_allow_html=True,
    )


    # -----------------------------------------------------
    # HORARIOS DE LA FECHA
    # -----------------------------------------------------

    if fecha_seleccionada:

        st.markdown(
            f"<div class='hours-title'>"
            f"Horarios para "
            f"{ui.fecha_larga(fecha_seleccionada)}"
            f"</div>",
            unsafe_allow_html=True,
        )


        bloques_dia = por_fecha.get(
            fecha_seleccionada,
            [],
        )


        if bloques_dia:

            columnas_horas = st.columns(
                2
            )


            for indice, b in enumerate(
                bloques_dia
            ):

                id_bloque = str(
                    b["id_bloque"]
                )


                seleccionado = (
                    st.session_state.get(
                        "bloque_seleccionado"
                    )
                    is not None
                    and
                    str(
                        st.session_state[
                            "bloque_seleccionado"
                        ]["id_bloque"]
                    )
                    == id_bloque
                )


                etiqueta = (
                    f"{ui.hora(b['hora_inicio'])}"
                    f" – "
                    f"{ui.hora(b['hora_fin'])}"
                )


                if seleccionado:

                    etiqueta = (
                        f"✓ {etiqueta}"
                    )


                with columnas_horas[
                    indice % 2
                ]:

                    if st.button(
                        etiqueta,
                        key=(
                            f"hora_"
                            f"{id_bloque}"
                        ),
                        use_container_width=True,
                    ):

                        st.session_state[
                            "bloque_seleccionado"
                        ] = b

                        st.rerun()


        else:

            st.info(
                "No hay horarios disponibles "
                "para esta fecha."
            )


    elif not bloques:

        st.info(
            "Actualmente no hay horas disponibles "
            "en los próximos 30 días."
        )


# =========================================================
# PASO 2 — DATOS
# =========================================================

with col_datos:

    st.markdown(
        "<div class='section-title'>"
        "2. Tus datos"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='section-subtitle'>"
        "Completa la información para "
        "reservar tu reunión."
        "</div>",
        unsafe_allow_html=True,
    )


    bloque = st.session_state.get(
        "bloque_seleccionado"
    )


    # -----------------------------------------------------
    # SIN HORA SELECCIONADA
    # -----------------------------------------------------

    if not bloque:

        if fecha_seleccionada:

            st.info(
                "Ahora selecciona uno de los "
                "horarios disponibles del día."
            )

        else:

            st.info(
                "Selecciona primero una fecha "
                "con disponibilidad."
            )


    # -----------------------------------------------------
    # HORA SELECCIONADA
    # -----------------------------------------------------

    else:

        st.markdown(
            f"<div class='selected-box'>"
            f"<div class='selected-label'>"
            f"Horario seleccionado"
            f"</div>"
            f"<div class='selected-value'>"
            f"{ui.fecha_larga(bloque['fecha'])}"
            f" · "
            f"{ui.hora(bloque['hora_inicio'])}"
            f" a "
            f"{ui.hora(bloque['hora_fin'])}"
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


        with st.form(
            "reserva",
            clear_on_submit=False,
        ):

            rut = st.text_input(
                "RUT *",
                placeholder="12345678-9",
                help=(
                    "Ingrese su RUT sin puntos "
                    "y con guion."
                ),
            )


            nombre = st.text_input(
                "Nombre completo *",
                placeholder=(
                    "Nombre y apellido"
                ),
            )


            c1, c2 = st.columns(2)


            telefono = c1.text_input(
                "Teléfono *",
                placeholder=(
                    "+56 9 1234 5678"
                ),
            )


            email = c2.text_input(
                "Correo *",
                placeholder=(
                    "nombre@correo.cl"
                ),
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
                f"<div style='"
                f"margin-top:12px;"
                f"margin-bottom:16px;"
                f"color:#555;"
                f"font-size:13px;'>"

                f"<strong>"
                f"Valor de la consulta:"
                f"</strong> "
                f"{VALOR_CONSULTA}"

                f"<br>"

                f"El pago se realiza por "
                f"transferencia."

                f"</div>",
                unsafe_allow_html=True,
            )


            enviar = (
                st.form_submit_button(
                    "Confirmar reunión",
                    type="primary",
                    use_container_width=True,
                )
            )


            st.caption(
                "No necesitas crear una cuenta. "
                "Al confirmar, el horario queda "
                "reservado para ti."
            )


        # =================================================
        # PROCESAR RESERVA
        # =================================================

        if enviar:

            datos = {
                "id_bloque": (
                    bloque["id_bloque"]
                ),
                "rut": normalizar_rut(
                    rut
                ),
                "nombre_completo": (
                    nombre.strip()
                ),
                "telefono": (
                    telefono.strip()
                ),
                "email": (
                    email.strip()
                ),
                "modalidad": modalidad,
                "motivo": (
                    motivo.strip()
                ),
            }


            errs = validar_reserva(
                datos
            )


            if errs:

                ui.errores(
                    errs
                )


            else:

                try:

                    codigo = db.rpc(
                        "agendar_reunion",
                        {
                            "p_id_bloque": (
                                datos[
                                    "id_bloque"
                                ]
                            ),
                            "p_rut": (
                                datos["rut"]
                            ),
                            "p_nombre": (
                                datos[
                                    "nombre_completo"
                                ]
                            ),
                            "p_telefono": (
                                datos[
                                    "telefono"
                                ]
                            ),
                            "p_email": (
                                datos["email"]
                            ),
                            "p_modalidad": (
                                datos[
                                    "modalidad"
                                ]
                            ),
                            "p_motivo": (
                                datos[
                                    "motivo"
                                ]
                            ),
                        },
                    )


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )


                else:

                    st.session_state[
                        "reserva_ok"
                    ] = {
                        "codigo": codigo,
                        "fecha": (
                            bloque[
                                "fecha"
                            ]
                        ),
                        "inicio": (
                            bloque[
                                "hora_inicio"
                            ]
                        ),
                        "fin": (
                            bloque[
                                "hora_fin"
                            ]
                        ),
                        "modalidad": (
                            modalidad
                        ),
                        "nombre": (
                            datos[
                                "nombre_completo"
                            ]
                        ),
                    }


                    st.session_state.pop(
                        "bloque_seleccionado",
                        None,
                    )


                    st.rerun()
