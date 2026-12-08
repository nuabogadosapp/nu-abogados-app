import calendar
import json
from datetime import date, time, timedelta

import streamlit as st
import streamlit.components.v1 as components

from lib import db, ui
from lib.validaciones import (
    ESTADOS_REUNION,
    normalizar_rut,
    validar_bloqueo,
    validar_cliente,
)

u = ui.requiere_abogado()
hoy = date.today()

if "agenda_mes" not in st.session_state:
    st.session_state.agenda_mes = hoy.replace(day=1)

if "agenda_dia" not in st.session_state:
    st.session_state.agenda_dia = hoy

mensaje_cita_manual = st.session_state.pop(
    "mensaje_cita_manual",
    None,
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


def a_time(valor):
    if isinstance(valor, time):
        return valor

    texto = str(
        valor or ""
    )[:8]

    if not texto:
        return None

    partes = texto.split(
        ":"
    )

    return time(
        int(partes[0]),
        int(partes[1]),
        int(partes[2])
        if len(partes) > 2
        else 0,
    )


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

section[data-testid="stSidebar"] {
    background: #12263F;
    border-right: none;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] a {
    color: #DCE6F0 !important;
}

section[data-testid="stSidebar"] a:hover {
    background: rgba(255,255,255,.07);
    border-radius: 10px;
}

.block-container {
    max-width: 1500px;
    padding: 65px 38px 50px 38px;
}

.page-eyebrow {
    color: #667085;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin-bottom: 7px;
}

.page-title {
    color: #101828;
    font-size: 36px;
    line-height: 1.15;
    font-weight: 800;
    margin-bottom: 7px;
}

.page-description {
    color: #667085;
    font-size: 14px;
    line-height: 1.6;
    margin-bottom: 24px;
}

.st-key-card_cita_manual,
.st-key-card_calendario,
.st-key-card_detalle,
.st-key-card_estado,
.st-key-card_proximas_citas,
.st-key-card_bloqueo,
.st-key-card_bloqueos,
.st-key-card_generar {

    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow: 0 4px 14px rgba(16,24,40,.035);
    margin-bottom: 20px;
}

.card-title {
    color: #101828;
    font-size: 18px;
    font-weight: 800;
    line-height: 1.3;
    margin-bottom: 4px;
}

.card-subtitle {
    color: #98A2B3;
    font-size: 12px;
    line-height: 1.5;
    margin-bottom: 16px;
}


/* =========================================================
   AGENDAR CITA COMPACTO
   ========================================================= */

.st-key-card_cita_manual {
    padding: 16px 18px !important;
}

.st-key-card_cita_manual .card-title {
    font-size: 16px !important;
    margin-bottom: 2px !important;
}

.st-key-card_cita_manual .card-subtitle {
    font-size: 11px !important;
    margin-bottom: 10px !important;
}

.st-key-card_cita_manual textarea {
    min-height: 68px !important;
    height: 68px !important;
}


/* =========================================================
   KPI
   ========================================================= */

div[data-testid="stMetric"] {

    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 16px 18px;
    min-height: 112px;
    box-shadow: 0 4px 14px rgba(16,24,40,.03);
    margin-bottom: 18px;
}

div[data-testid="stMetricLabel"] {
    color: #667085;
    font-size: 11px;
    font-weight: 700;
}

div[data-testid="stMetricValue"] {
    color: #12263F;
    font-size: 26px;
    font-weight: 800;
}


/* =========================================================
   CALENDARIO
   ========================================================= */

.calendar-month-title {

    text-align: center;
    color: #12263F;
    font-size: 20px;
    font-weight: 800;
    padding-top: 7px;
}

.calendar-weekday {

    text-align: center;
    color: #667085;
    font-size: 12px;
    font-weight: 700;
    padding: 8px 0;
}

.st-key-card_calendario
div[data-testid="stButton"]
button {

    width: 100%;
    min-height: 58px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 700;
}


/* =========================================================
   AVISOS
   ========================================================= */

.agenda-note {

    background: #F7F9FC;
    border: 1px solid #E4E7EC;
    border-left: 4px solid #D4AF6A;
    border-radius: 12px;
    padding: 13px 15px;
    color: #667085;
    font-size: 13px;
    line-height: 1.6;
    margin-top: 16px;
    margin-bottom: 18px;
}


/* =========================================================
   FORMULARIOS
   ========================================================= */

div[data-testid="stForm"] {
    border: none;
    padding: 0;
}

div[data-testid="stTextInput"] input,
div[data-testid="stDateInput"] input {

    border-radius: 10px !important;
    border: 1px solid #D0D5DD !important;
}

div[data-testid="stSelectbox"] > div > div {
    border-radius: 10px !important;
}


/* =========================================================
   BOTONES
   ========================================================= */

div[data-testid="stFormSubmitButton"] button {

    background: #12263F !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 42px;
    font-weight: 700 !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #1A385C !important;
}

div[data-testid="stAlert"] {
    border-radius: 11px;
}


@media (max-width: 900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
        padding-top: 55px;
    }

    .page-title {
        font-size: 30px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# CABECERA
# ============================================================

st.markdown(
    """
    <div class="page-eyebrow">
        AGENDA
    </div>

    <div class="page-title">
        Citas y disponibilidad
    </div>

    <div class="page-description">
        Administra las reservas de clientes,
        bloquea periodos no disponibles
        y genera horarios para la agenda pública.
    </div>
    """,
    unsafe_allow_html=True,
)


if mensaje_cita_manual:
    st.success(
        mensaje_cita_manual
    )


# ============================================================
# DATOS
# ============================================================

reuniones = db.leer(
    "reunion",
    "id_reunion,estado,modalidad,motivo,codigo_reserva,"
    "cliente(nombre_completo,rut,telefono,email),"
    "bloque_horario(fecha,hora_inicio)",
)


reuniones = [
    r
    for r in reuniones
    if r.get(
        "bloque_horario"
    )
]


reuniones.sort(
    key=lambda r: (
        r[
            "bloque_horario"
        ][
            "fecha"
        ],
        r[
            "bloque_horario"
        ][
            "hora_inicio"
        ],
    )
)


# ============================================================
# PESTAÑAS
# ============================================================

t_citas, t_bloqueos, t_bloques = st.tabs(
    [
        "Citas",
        "Bloquear horario",
        "Generar bloques",
    ]
)


# ============================================================
# CITAS
# ============================================================

with t_citas:

    # ========================================================
    # KPIs
    # ========================================================

    mes_actual = (
        st.session_state.agenda_mes
    )

    inicio_mes = (
        mes_actual
    )

    fin_mes = (
        mes_siguiente(
            mes_actual
        )
        - timedelta(
            days=1
        )
    )


    reuniones_mes = [
        r
        for r in reuniones
        if (
            inicio_mes
            <= ui.a_date(
                r[
                    "bloque_horario"
                ][
                    "fecha"
                ]
            )
            <= fin_mes
        )
    ]


    reuniones_hoy = [
        r
        for r in reuniones
        if (
            ui.a_date(
                r[
                    "bloque_horario"
                ][
                    "fecha"
                ]
            )
            == hoy

            and str(
                r.get(
                    "estado",
                    ""
                )
            ).lower()
            != "cancelada"
        )
    ]


    proximas_reuniones = [
        r
        for r in reuniones
        if (
            ui.a_date(
                r[
                    "bloque_horario"
                ][
                    "fecha"
                ]
            )
            >= hoy

            and str(
                r.get(
                    "estado",
                    ""
                )
            ).lower()
            != "cancelada"
        )
    ]


    reuniones_mes_activas = [
        r
        for r in reuniones_mes
        if str(
            r.get(
                "estado",
                ""
            )
        ).lower()
        != "cancelada"
    ]


    reuniones_mes_canceladas = [
        r
        for r in reuniones_mes
        if str(
            r.get(
                "estado",
                ""
            )
        ).lower()
        == "cancelada"
    ]


    k1, k2, k3, k4 = (
        st.columns(
            4
        )
    )


    k1.metric(
        "Citas de hoy",
        len(
            reuniones_hoy
        )
    )


    k2.metric(
        "Próximas citas",
        len(
            proximas_reuniones
        )
    )


    k3.metric(
        "Citas del mes",
        len(
            reuniones_mes_activas
        )
    )


    k4.metric(
        "Canceladas del mes",
        len(
            reuniones_mes_canceladas
        )
    )


    # ========================================================
    # CALENDARIO
    # ========================================================

    with st.container(
        key="card_calendario"
    ):

        st.markdown(
            """
            <div class="card-title">
                Calendario mensual
            </div>

            <div class="card-subtitle">
                Selecciona un día para revisar sus reservas.
                Las citas canceladas no se cuentan
                como reservas activas.
            </div>
            """,
            unsafe_allow_html=True,
        )


        nav1, nav2, nav_hoy, nav3 = (
            st.columns(
                [
                    1.15,
                    2.3,
                    0.8,
                    1.15,
                ]
            )
        )


        with nav1:

            if st.button(
                "← Mes anterior",
                use_container_width=True,
                key="agenda_mes_anterior",
            ):

                nuevo_mes = (
                    mes_anterior(
                        mes_actual
                    )
                )

                st.session_state.agenda_mes = (
                    nuevo_mes
                )

                st.session_state.agenda_dia = (
                    nuevo_mes
                )

                st.rerun()


        with nav2:

            nombre_mes = (
                ui.MESES[
                    mes_actual.month - 1
                ]
            )

            st.markdown(
                (
                    '<div class="calendar-month-title">'
                    f'{nombre_mes.capitalize()} '
                    f'{mes_actual.year}'
                    '</div>'
                ),
                unsafe_allow_html=True,
            )


        with nav_hoy:

            if st.button(
                "Hoy",
                use_container_width=True,
                key="agenda_ir_hoy",
            ):

                st.session_state.agenda_mes = (
                    hoy.replace(
                        day=1
                    )
                )

                st.session_state.agenda_dia = (
                    hoy
                )

                st.rerun()


        with nav3:

            if st.button(
                "Mes siguiente →",
                use_container_width=True,
                key="agenda_mes_siguiente",
            ):

                nuevo_mes = (
                    mes_siguiente(
                        mes_actual
                    )
                )

                st.session_state.agenda_mes = (
                    nuevo_mes
                )

                st.session_state.agenda_dia = (
                    nuevo_mes
                )

                st.rerun()


        st.write("")


        nombres_dias = [
            "Lun",
            "Mar",
            "Mié",
            "Jue",
            "Vie",
            "Sáb",
            "Dom",
        ]


        columnas_dias = (
            st.columns(
                7
            )
        )


        for col, nombre in zip(
            columnas_dias,
            nombres_dias,
        ):

            with col:

                st.markdown(
                    (
                        '<div class="calendar-weekday">'
                        f'{nombre}'
                        '</div>'
                    ),
                    unsafe_allow_html=True,
                )


        calendario = (
            calendar.Calendar(
                firstweekday=0
            )
        )


        semanas = (
            calendario.monthdatescalendar(
                mes_actual.year,
                mes_actual.month,
            )
        )


        for semana in semanas:

            columnas = (
                st.columns(
                    7
                )
            )


            for indice, dia in enumerate(
                semana
            ):

                with columnas[
                    indice
                ]:

                    if (
                        dia.month
                        != mes_actual.month
                    ):

                        st.markdown(
                            (
                                "<div "
                                "style='height:64px;'>"
                                "</div>"
                            ),
                            unsafe_allow_html=True,
                        )

                        continue


                    citas_dia_activas = [
                        r
                        for r in reuniones
                        if (
                            ui.a_date(
                                r[
                                    "bloque_horario"
                                ][
                                    "fecha"
                                ]
                            )
                            == dia

                            and str(
                                r.get(
                                    "estado",
                                    ""
                                )
                            ).lower()
                            != "cancelada"
                        )
                    ]


                    cantidad = len(
                        citas_dia_activas
                    )


                    if cantidad:

                        texto_dia = (
                            f"{dia.day} · "
                            f"{cantidad} cita"
                            f"{'s' if cantidad != 1 else ''}"
                        )

                    else:

                        texto_dia = (
                            str(
                                dia.day
                            )
                        )


                    seleccionado = (
                        dia
                        == st.session_state.agenda_dia
                    )


                    if st.button(
                        texto_dia,
                        key=(
                            f"cal_{dia.isoformat()}"
                        ),
                        type=(
                            "primary"
                            if seleccionado
                            else "secondary"
                        ),
                        use_container_width=True,
                    ):

                        st.session_state.agenda_dia = (
                            dia
                        )

                        st.rerun()


        st.markdown(
            """
            <div class="agenda-note">
                Los días que muestran una cantidad
                tienen citas activas.
                Selecciona cualquier día
                para revisar el detalle.
            </div>
            """,
            unsafe_allow_html=True,
        )


    # ========================================================
    # DÍA SELECCIONADO
    # ========================================================

    dia_seleccionado = (
        st.session_state.agenda_dia
    )


    citas_dia = [
        r
        for r in reuniones
        if (
            ui.a_date(
                r[
                    "bloque_horario"
                ][
                    "fecha"
                ]
            )
            == dia_seleccionado
        )
    ]


    # ========================================================
    # AGENDAR + GESTIONAR EN MISMA FILA
    # ========================================================

    accion_manual_col, accion_gestion_col = (
        st.columns(
            [
                1.45,
                1,
            ],
            gap="large",
        )
    )


    # ========================================================
    # AGENDAR CITA MANUAL
    # ========================================================

    with accion_manual_col:

        with st.container(
            key="card_cita_manual"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Agendar cita manualmente
                </div>

                <div class="card-subtitle">
                    Registra una cita directamente
                    desde la agenda interna.
                </div>
                """,
                unsafe_allow_html=True,
            )


            tipo_cliente_manual = (
                st.radio(
                    "Cliente",
                    [
                        "Cliente existente",
                        "Nuevo cliente",
                    ],
                    horizontal=True,
                    key="tipo_cliente_cita_manual",
                )
            )


            clientes_manual = db.leer(
                "cliente",
                (
                    "id_cliente,"
                    "rut,"
                    "nombre_completo,"
                    "telefono,"
                    "email"
                ),
                orden="nombre_completo",
            )


            cliente_manual = None


            if (
                tipo_cliente_manual
                == "Cliente existente"
            ):

                if clientes_manual:

                    opciones_clientes_manual = {
                        (
                            f"{cliente.get('nombre_completo') or ''} "
                            f"· {cliente.get('rut') or ''}"
                        ):
                            cliente

                        for cliente
                        in clientes_manual
                    }


                    etiqueta_cliente_manual = (
                        st.selectbox(
                            "Cliente *",
                            list(
                                opciones_clientes_manual
                            ),
                            key="cliente_cita_manual",
                        )
                    )


                    cliente_manual = (
                        opciones_clientes_manual[
                            etiqueta_cliente_manual
                        ]
                    )

                else:

                    st.info(
                        (
                            "No hay clientes registrados. "
                            "Seleccione «Nuevo cliente»."
                        )
                    )


            with st.form(
                "form_cita_manual",
                clear_on_submit=False,
            ):

                if (
                    tipo_cliente_manual
                    == "Nuevo cliente"
                ):

                    nc1, nc2 = (
                        st.columns(
                            2
                        )
                    )


                    rut_nuevo = (
                        nc1.text_input(
                            "RUT *",
                            placeholder=(
                                "12345678-9"
                            ),
                        )
                    )


                    nombre_nuevo = (
                        nc2.text_input(
                            "Nombre completo *"
                        )
                    )


                    telefono_nuevo = (
                        nc1.text_input(
                            "Teléfono *",
                            placeholder=(
                                "+56 9 1234 5678"
                            ),
                        )
                    )


                    email_nuevo = (
                        nc2.text_input(
                            "Correo *"
                        )
                    )


                f1, f2, f3 = (
                    st.columns(
                        [
                            1.4,
                            1,
                            1.2,
                        ]
                    )
                )


                fecha_manual = (
                    f1.date_input(
                        "Fecha *",
                        hoy,
                        min_value=hoy,
                        format="DD-MM-YYYY",
                        key="fecha_cita_manual",
                    )
                )


                horas_manual = [
                    time(
                        h,
                        0,
                    )
                    for h in range(
                        9,
                        16,
                    )
                ]


                hora_manual = (
                    f2.selectbox(
                        "Hora *",
                        horas_manual,
                        format_func=lambda valor: (
                            valor.strftime(
                                "%H:%M"
                            )
                        ),
                        key="hora_cita_manual",
                    )
                )


                modalidad_manual = (
                    f3.selectbox(
                        "Modalidad *",
                        [
                            "presencial",
                            "online",
                        ],
                        format_func=lambda valor: (
                            valor.capitalize()
                        ),
                        key="modalidad_cita_manual",
                    )
                )


                motivo_manual = (
                    st.text_area(
                        "Motivo *",
                        max_chars=500,
                        height=68,
                        key="motivo_cita_manual",
                    )
                )


                guardar_cita_manual = (
                    st.form_submit_button(
                        "Agendar cita",
                        type="primary",
                        use_container_width=True,
                    )
                )


            if guardar_cita_manual:

                errores_manual = []


                if (
                    fecha_manual.weekday()
                    >= 5
                ):

                    errores_manual.append(
                        (
                            "Fecha",
                            (
                                "Las citas se registran "
                                "de lunes a viernes"
                            ),
                        )
                    )


                if not motivo_manual.strip():

                    errores_manual.append(
                        (
                            "Motivo",
                            (
                                "Ingrese el motivo "
                                "de la cita"
                            ),
                        )
                    )


                id_cliente_manual = None
                datos_cliente_nuevo = None


                if (
                    tipo_cliente_manual
                    == "Cliente existente"
                ):

                    if cliente_manual:

                        id_cliente_manual = (
                            cliente_manual[
                                "id_cliente"
                            ]
                        )

                    else:

                        errores_manual.append(
                            (
                                "Cliente",
                                (
                                    "Seleccione "
                                    "un cliente"
                                ),
                            )
                        )

                else:

                    datos_cliente_nuevo = {
                        "rut":
                            normalizar_rut(
                                rut_nuevo
                            ),

                        "nombre_completo":
                            nombre_nuevo.strip(),

                        "telefono":
                            telefono_nuevo.strip(),

                        "email":
                            email_nuevo.strip(),
                    }


                    errores_cliente = (
                        validar_cliente(
                            datos_cliente_nuevo
                        )
                    )


                    errores_manual.extend(
                        errores_cliente
                    )


                    if not errores_cliente:

                        rut_duplicado = next(
                            (
                                cliente

                                for cliente
                                in clientes_manual

                                if normalizar_rut(
                                    cliente.get(
                                        "rut"
                                    )
                                    or ""
                                )
                                == datos_cliente_nuevo[
                                    "rut"
                                ]
                            ),
                            None,
                        )


                        if rut_duplicado:

                            errores_manual.append(
                                (
                                    "RUT",
                                    (
                                        "Ya existe un cliente "
                                        "con este RUT. "
                                        "Seleccione "
                                        "«Cliente existente»."
                                    ),
                                )
                            )


                hora_fin_manual = (
                    time(
                        hora_manual.hour + 1,
                        0,
                    )
                )


                bloqueo_encontrado = None


                bloqueos_manual = (
                    db.leer(
                        "bloqueo_agenda",
                        "*",
                    )
                )


                for bloqueo in bloqueos_manual:

                    fecha_inicio_bloqueo = (
                        ui.a_date(
                            bloqueo.get(
                                "fecha_inicio"
                            )
                        )
                    )


                    fecha_fin_bloqueo = (
                        ui.a_date(
                            bloqueo.get(
                                "fecha_fin"
                            )
                        )
                    )


                    if not (
                        fecha_inicio_bloqueo
                        <= fecha_manual
                        <= fecha_fin_bloqueo
                    ):

                        continue


                    hi_bloqueo = (
                        a_time(
                            bloqueo.get(
                                "hora_inicio"
                            )
                        )
                    )


                    hf_bloqueo = (
                        a_time(
                            bloqueo.get(
                                "hora_fin"
                            )
                        )
                    )


                    if (
                        hi_bloqueo is None
                        or hf_bloqueo is None
                        or (
                            hora_manual
                            < hf_bloqueo

                            and hora_fin_manual
                            > hi_bloqueo
                        )
                    ):

                        bloqueo_encontrado = (
                            bloqueo
                        )

                        break


                if bloqueo_encontrado:

                    errores_manual.append(
                        (
                            "Horario",
                            (
                                "Este horario está "
                                "bloqueado en la agenda. "
                                "Seleccione otra hora."
                            ),
                        )
                    )


                if errores_manual:

                    ui.errores(
                        errores_manual
                    )


                else:

                    bloque_creado = False
                    bloque_reservado_previamente = False
                    id_bloque_manual = None


                    try:

                        if (
                            tipo_cliente_manual
                            == "Nuevo cliente"
                        ):

                            respuesta_cliente = (
                                db.sb()
                                .table(
                                    "cliente"
                                )
                                .insert(
                                    datos_cliente_nuevo
                                )
                                .execute()
                            )


                            if not respuesta_cliente.data:

                                raise RuntimeError(
                                    (
                                        "No se pudo "
                                        "crear el cliente."
                                    )
                                )


                            id_cliente_manual = (
                                respuesta_cliente.data[
                                    0
                                ][
                                    "id_cliente"
                                ]
                            )


                        respuesta_bloque = (
                            db.sb()
                            .table(
                                "bloque_horario"
                            )
                            .select(
                                "*"
                            )
                            .eq(
                                "fecha",
                                fecha_manual.isoformat(),
                            )
                            .eq(
                                "hora_inicio",
                                hora_manual.strftime(
                                    "%H:%M:%S"
                                ),
                            )
                            .execute()
                        )


                        bloque_existente = (
                            respuesta_bloque.data[0]
                            if respuesta_bloque.data
                            else None
                        )


                        if bloque_existente:

                            id_bloque_manual = (
                                bloque_existente[
                                    "id_bloque"
                                ]
                            )


                            if (
                                bloque_existente.get(
                                    "estado"
                                )
                                == "reservado"
                            ):

                                raise RuntimeError(
                                    (
                                        "Ese horario ya "
                                        "está reservado. "
                                        "Seleccione otra hora."
                                    )
                                )


                            (
                                db.sb()
                                .table(
                                    "bloque_horario"
                                )
                                .update(
                                    {
                                        "estado":
                                            "reservado"
                                    }
                                )
                                .eq(
                                    "id_bloque",
                                    id_bloque_manual,
                                )
                                .execute()
                            )


                            bloque_reservado_previamente = (
                                True
                            )


                        else:

                            respuesta_nuevo_bloque = (
                                db.sb()
                                .table(
                                    "bloque_horario"
                                )
                                .insert(
                                    {
                                        "id_usuario":
                                            u[
                                                "id"
                                            ],

                                        "fecha":
                                            fecha_manual.isoformat(),

                                        "hora_inicio":
                                            hora_manual.strftime(
                                                "%H:%M:%S"
                                            ),

                                        "hora_fin":
                                            hora_fin_manual.strftime(
                                                "%H:%M:%S"
                                            ),

                                        "estado":
                                            "reservado",
                                    }
                                )
                                .execute()
                            )


                            if (
                                not respuesta_nuevo_bloque.data
                            ):

                                raise RuntimeError(
                                    (
                                        "No se pudo crear "
                                        "el horario para la cita."
                                    )
                                )


                            id_bloque_manual = (
                                respuesta_nuevo_bloque.data[
                                    0
                                ][
                                    "id_bloque"
                                ]
                            )


                            bloque_creado = True


                        respuesta_reunion = (
                            db.sb()
                            .table(
                                "reunion"
                            )
                            .insert(
                                {
                                    "id_cliente":
                                        id_cliente_manual,

                                    "id_bloque":
                                        id_bloque_manual,

                                    "modalidad":
                                        modalidad_manual,

                                    "motivo":
                                        motivo_manual.strip(),

                                    "estado":
                                        "agendada",
                                }
                            )
                            .execute()
                        )


                        if not respuesta_reunion.data:

                            raise RuntimeError(
                                (
                                    "No se pudo "
                                    "registrar la cita."
                                )
                            )


                        st.session_state.agenda_mes = (
                            fecha_manual.replace(
                                day=1
                            )
                        )


                        st.session_state.agenda_dia = (
                            fecha_manual
                        )


                        st.session_state.mensaje_cita_manual = (
                            (
                                "Cita agendada correctamente "
                                f"para "
                                f"{ui.fecha_corta(fecha_manual)} "
                                f"a las "
                                f"{hora_manual.strftime('%H:%M')} "
                                "hrs."
                            )
                        )


                        st.rerun()


                    except Exception as e:

                        if (
                            id_bloque_manual
                            and bloque_creado
                        ):

                            try:

                                (
                                    db.sb()
                                    .table(
                                        "bloque_horario"
                                    )
                                    .delete()
                                    .eq(
                                        "id_bloque",
                                        id_bloque_manual,
                                    )
                                    .execute()
                                )

                            except Exception:
                                pass


                        elif (
                            id_bloque_manual
                            and bloque_reservado_previamente
                        ):

                            try:

                                (
                                    db.sb()
                                    .table(
                                        "bloque_horario"
                                    )
                                    .update(
                                        {
                                            "estado":
                                                "disponible"
                                        }
                                    )
                                    .eq(
                                        "id_bloque",
                                        id_bloque_manual,
                                    )
                                    .execute()
                                )

                            except Exception:
                                pass


                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )


    # ========================================================
    # GESTIONAR CITA
    # ========================================================

    with accion_gestion_col:

        with st.container(
            key="card_estado"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Gestionar cita
                </div>

                <div class="card-subtitle">
                    Actualiza el estado de una reserva
                    del día seleccionado.
                </div>
                """,
                unsafe_allow_html=True,
            )


            if citas_dia:

                etiquetas = {
                    (
                        f"{ui.hora(r['bloque_horario']['hora_inicio'])}"
                        f" · "
                        f"{r['cliente']['nombre_completo']}"
                        f" · "
                        f"{r['codigo_reserva']}"
                    ):
                        r

                    for r in citas_dia
                }


                with st.form(
                    "estado_cita"
                ):

                    elegida = (
                        st.selectbox(
                            "Cita",
                            list(
                                etiquetas
                            ),
                        )
                    )


                    r_actual = (
                        etiquetas[
                            elegida
                        ]
                    )


                    estado_actual = (
                        r_actual.get(
                            "estado"
                        )
                    )


                    st.caption(
                        (
                            "Estado actual: "
                            f"{estado_actual}"
                        )
                    )


                    if str(estado_actual).lower() == "agendada":

                        cliente_recordatorio = (
                            r_actual.get("cliente") or {}
                        )

                        bloque_recordatorio = (
                            r_actual.get("bloque_horario") or {}
                        )

                        nombre_recordatorio = (
                            cliente_recordatorio.get(
                                "nombre_completo"
                            )
                            or "cliente"
                        )

                        fecha_recordatorio = (
                            ui.fecha_corta(
                                bloque_recordatorio.get(
                                    "fecha"
                                )
                            )
                        )

                        hora_recordatorio = (
                            ui.hora(
                                bloque_recordatorio.get(
                                    "hora_inicio"
                                )
                            )
                        )

                        modalidad_recordatorio = (
                            str(
                                r_actual.get(
                                    "modalidad",
                                    ""
                                )
                                or ""
                            ).capitalize()
                        )

                        mensaje_recordatorio = (
                            f"Hola, {nombre_recordatorio}. "
                            "Le recordamos que tiene una cita "
                            "agendada con NU Abogados para el día "
                            f"{fecha_recordatorio} a las "
                            f"{hora_recordatorio} hrs., "
                            f"en modalidad {modalidad_recordatorio}.\n\n"
                            "Si tiene algún inconveniente para asistir, "
                            "por favor avísenos con anticipación.\n\n"
                            "Saludos,\nNU Abogados"
                        )

                        mensaje_js = json.dumps(
                            mensaje_recordatorio
                        )

                        components.html(
                            f"""
                            <div style="display:flex;justify-content:flex-end;">
                                <button
                                    id="copiar-recordatorio"
                                    title="Copiar recordatorio de cita"
                                    aria-label="Copiar recordatorio de cita"
                                    style="
                                        width:38px;
                                        height:38px;
                                        border:1px solid #D0D5DD;
                                        border-radius:9px;
                                        background:#FFFFFF;
                                        cursor:pointer;
                                        font-size:18px;
                                    "
                                    onclick='copiarRecordatorio()'
                                >
                                    📋
                                </button>
                            </div>

                            <script>
                            const mensaje = {mensaje_js};

                            async function copiarRecordatorio() {{
                                const boton = document.getElementById(
                                    "copiar-recordatorio"
                                );

                                try {{
                                    await navigator.clipboard.writeText(
                                        mensaje
                                    );
                                }} catch (error) {{
                                    const area = document.createElement(
                                        "textarea"
                                    );
                                    area.value = mensaje;
                                    area.style.position = "fixed";
                                    area.style.opacity = "0";
                                    document.body.appendChild(area);
                                    area.focus();
                                    area.select();
                                    document.execCommand("copy");
                                    document.body.removeChild(area);
                                }}

                                boton.textContent = "✓";
                                boton.title = "Mensaje copiado";

                                setTimeout(() => {{
                                    boton.textContent = "📋";
                                    boton.title =
                                        "Copiar recordatorio de cita";
                                }}, 1800);
                            }}
                            </script>
                            """,
                            height=46,
                        )


                    nuevo = (
                        st.selectbox(
                            "Nuevo estado",
                            ESTADOS_REUNION,
                            index=(
                                ESTADOS_REUNION.index(
                                    estado_actual
                                )
                                if estado_actual
                                in ESTADOS_REUNION
                                else 0
                            ),
                        )
                    )


                    guardar_estado = (
                        st.form_submit_button(
                            "Guardar estado",
                            type="primary",
                            use_container_width=True,
                        )
                    )


                if guardar_estado:

                    try:

                        db.actualizar(
                            "reunion",
                            "id_reunion",
                            r_actual[
                                "id_reunion"
                            ],
                            {
                                "estado":
                                    nuevo
                            },
                        )


                        mensaje = (
                            "Estado actualizado."
                        )


                        if (
                            nuevo
                            == "cancelada"
                        ):

                            mensaje += (
                                " El bloque quedó "
                                "disponible nuevamente."
                            )


                        st.success(
                            mensaje
                        )


                        st.rerun()


                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )


            else:

                st.info(
                    (
                        "Selecciona en el calendario "
                        "un día que tenga citas."
                    )
                )


    # ========================================================
    # DETALLE DEL DÍA
    # ========================================================

    with st.container(
        key="card_detalle"
    ):

        st.markdown(
            (
                '<div class="card-title">'
                f'{ui.fecha_larga(dia_seleccionado)}'
                '</div>'

                '<div class="card-subtitle">'
                f'{len(citas_dia)} reserva'
                f'{"s" if len(citas_dia) != 1 else ""} '
                f'registrada'
                f'{"s" if len(citas_dia) != 1 else ""} '
                'para el día seleccionado.'
                '</div>'
            ),
            unsafe_allow_html=True,
        )


        ui.tabla(
            [
                {
                    "hora":
                        ui.hora(
                            r[
                                "bloque_horario"
                            ][
                                "hora_inicio"
                            ]
                        ),

                    "cliente":
                        r[
                            "cliente"
                        ][
                            "nombre_completo"
                        ],

                    "telefono":
                        r[
                            "cliente"
                        ][
                            "telefono"
                        ],

                    "modalidad":
                        r[
                            "modalidad"
                        ],

                    "motivo":
                        r[
                            "motivo"
                        ],

                    "codigo":
                        r[
                            "codigo_reserva"
                        ],

                    "estado":
                        r[
                            "estado"
                        ],
                }

                for r in citas_dia
            ],
            {
                "hora":
                    "Hora",

                "cliente":
                    "Cliente",

                "telefono":
                    "Teléfono",

                "modalidad":
                    "Modalidad",

                "motivo":
                    "Motivo",

                "codigo":
                    "Código",

                "estado":
                    "Estado",
            },
            vacio=(
                "No hay citas programadas "
                "para este día."
            ),
        )


    # ========================================================
    # PRÓXIMAS CITAS
    # ========================================================

    with st.container(
        key="card_proximas_citas"
    ):

        st.markdown(
            """
            <div class="card-title">
                Próximas citas
            </div>

            <div class="card-subtitle">
                Reservas activas desde hoy
                en adelante,
                ordenadas cronológicamente.
            </div>
            """,
            unsafe_allow_html=True,
        )


        proximas_ordenadas = (
            sorted(
                proximas_reuniones,
                key=lambda r: (
                    r[
                        "bloque_horario"
                    ][
                        "fecha"
                    ],
                    r[
                        "bloque_horario"
                    ][
                        "hora_inicio"
                    ],
                ),
            )
        )


        ui.tabla(
            [
                {
                    "fecha":
                        ui.fecha_corta(
                            r[
                                "bloque_horario"
                            ][
                                "fecha"
                            ]
                        ),

                    "hora":
                        ui.hora(
                            r[
                                "bloque_horario"
                            ][
                                "hora_inicio"
                            ]
                        ),

                    "cliente":
                        r[
                            "cliente"
                        ][
                            "nombre_completo"
                        ],

                    "modalidad":
                        r[
                            "modalidad"
                        ],

                    "motivo":
                        r[
                            "motivo"
                        ],

                    "estado":
                        r[
                            "estado"
                        ],
                }

                for r
                in proximas_ordenadas[
                    :12
                ]
            ],
            {
                "fecha":
                    "Fecha",

                "hora":
                    "Hora",

                "cliente":
                    "Cliente",

                "modalidad":
                    "Modalidad",

                "motivo":
                    "Motivo",

                "estado":
                    "Estado",
            },
            vacio=(
                "No hay próximas "
                "citas registradas."
            ),
        )


# ============================================================
# BLOQUEAR HORARIO
# ============================================================

with t_bloqueos:

    with st.container(
        key="card_bloqueo"
    ):

        st.markdown(
            """
            <div class="card-title">
                Nuevo bloqueo
            </div>

            <div class="card-subtitle">
                Registra una hora,
                un día completo
                o un rango de días
                sin disponibilidad.
            </div>
            """,
            unsafe_allow_html=True,
        )


        tipo_bloqueo = (
            st.selectbox(
                "Tipo de bloqueo",
                [
                    "Por horas",
                    "Día completo",
                    "Rango de días",
                ],
                key="tipo_bloqueo",
            )
        )


        # ====================================================
        # POR HORAS
        # ====================================================

        if (
            tipo_bloqueo
            == "Por horas"
        ):

            with st.form(
                "bloqueo_horas",
                clear_on_submit=True,
            ):

                fecha_bloqueo = (
                    st.date_input(
                        "Fecha *",
                        hoy,
                        min_value=hoy,
                        format="DD-MM-YYYY",
                    )
                )


                c1, c2 = (
                    st.columns(
                        2
                    )
                )


                horas_inicio = [
                    time(
                        h
                    )
                    for h in range(
                        8,
                        20
                    )
                ]


                horas_fin = [
                    time(
                        h
                    )
                    for h in range(
                        9,
                        21
                    )
                ]


                hi = (
                    c1.selectbox(
                        "Hora inicio *",
                        horas_inicio,
                        index=1,
                        format_func=lambda t: (
                            t.strftime(
                                "%H:%M"
                            )
                        ),
                    )
                )


                hf = (
                    c2.selectbox(
                        "Hora término *",
                        horas_fin,
                        index=1,
                        format_func=lambda t: (
                            t.strftime(
                                "%H:%M"
                            )
                        ),
                    )
                )


                motivo = (
                    st.text_input(
                        "Motivo (opcional)",
                        max_chars=200,
                    )
                )


                bloquear = (
                    st.form_submit_button(
                        "Bloquear horario",
                        type="primary",
                    )
                )


            if bloquear:

                if hf <= hi:

                    st.error(
                        (
                            "La hora de término "
                            "debe ser posterior "
                            "a la hora de inicio."
                        )
                    )


                else:

                    datos = {
                        "id_usuario":
                            u[
                                "id"
                            ],

                        "fecha_inicio":
                            fecha_bloqueo,

                        "fecha_fin":
                            fecha_bloqueo,

                        "hora_inicio":
                            hi,

                        "hora_fin":
                            hf,

                        "motivo":
                            (
                                motivo.strip()
                                or None
                            ),
                    }


                    errs = (
                        validar_bloqueo(
                            datos
                        )
                    )


                    if errs:

                        ui.errores(
                            errs
                        )


                    else:

                        try:

                            db.insertar(
                                "bloqueo_agenda",
                                datos,
                            )


                            st.success(
                                (
                                    "Horario bloqueado "
                                    "correctamente."
                                )
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


        # ====================================================
        # DÍA COMPLETO
        # ====================================================

        elif (
            tipo_bloqueo
            == "Día completo"
        ):

            with st.form(
                "bloqueo_dia",
                clear_on_submit=True,
            ):

                fecha_bloqueo = (
                    st.date_input(
                        "Fecha *",
                        hoy,
                        min_value=hoy,
                        format="DD-MM-YYYY",
                    )
                )


                motivo = (
                    st.text_input(
                        "Motivo (opcional)",
                        max_chars=200,
                    )
                )


                bloquear = (
                    st.form_submit_button(
                        "Bloquear día completo",
                        type="primary",
                    )
                )


            if bloquear:

                datos = {
                    "id_usuario":
                        u[
                            "id"
                        ],

                    "fecha_inicio":
                        fecha_bloqueo,

                    "fecha_fin":
                        fecha_bloqueo,

                    "hora_inicio":
                        None,

                    "hora_fin":
                        None,

                    "motivo":
                        (
                            motivo.strip()
                            or None
                        ),
                }


                errs = (
                    validar_bloqueo(
                        datos
                    )
                )


                if errs:

                    ui.errores(
                        errs
                    )


                else:

                    try:

                        db.insertar(
                            "bloqueo_agenda",
                            datos,
                        )


                        st.success(
                            (
                                "Día completo "
                                "bloqueado."
                            )
                        )


                        st.rerun()


                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )


        # ====================================================
        # RANGO DE DÍAS
        # ====================================================

        else:

            with st.form(
                "bloqueo_rango",
                clear_on_submit=True,
            ):

                c1, c2 = (
                    st.columns(
                        2
                    )
                )


                fi = (
                    c1.date_input(
                        "Desde *",
                        hoy,
                        min_value=hoy,
                        format="DD-MM-YYYY",
                        key="rango_desde",
                    )
                )


                ff = (
                    c2.date_input(
                        "Hasta *",
                        hoy,
                        min_value=hoy,
                        format="DD-MM-YYYY",
                        key="rango_hasta",
                    )
                )


                motivo = (
                    st.text_input(
                        "Motivo (opcional)",
                        max_chars=200,
                    )
                )


                bloquear = (
                    st.form_submit_button(
                        "Bloquear periodo",
                        type="primary",
                    )
                )


            if bloquear:

                if ff < fi:

                    st.error(
                        (
                            "La fecha final "
                            "no puede ser anterior "
                            "a la inicial."
                        )
                    )


                else:

                    datos = {
                        "id_usuario":
                            u[
                                "id"
                            ],

                        "fecha_inicio":
                            fi,

                        "fecha_fin":
                            ff,

                        "hora_inicio":
                            None,

                        "hora_fin":
                            None,

                        "motivo":
                            (
                                motivo.strip()
                                or None
                            ),
                    }


                    errs = (
                        validar_bloqueo(
                            datos
                        )
                    )


                    if errs:

                        ui.errores(
                            errs
                        )


                    else:

                        try:

                            db.insertar(
                                "bloqueo_agenda",
                                datos,
                            )


                            st.success(
                                (
                                    "Periodo bloqueado "
                                    "correctamente."
                                )
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


    # ========================================================
    # BLOQUEOS VIGENTES
    # ========================================================

    bloqueos = [
        b
        for b in db.leer(
            "bloqueo_agenda",
            orden="fecha_inicio",
        )
        if (
            ui.a_date(
                b[
                    "fecha_fin"
                ]
            )
            >= hoy
        )
    ]


    with st.container(
        key="card_bloqueos"
    ):

        st.markdown(
            """
            <div class="card-title">
                Bloqueos vigentes
            </div>

            <div class="card-subtitle">
                Periodos excluidos
                de la agenda pública.
            </div>
            """,
            unsafe_allow_html=True,
        )


        ui.tabla(
            [
                {
                    "desde":
                        ui.fecha_corta(
                            b[
                                "fecha_inicio"
                            ]
                        ),

                    "hasta":
                        ui.fecha_corta(
                            b[
                                "fecha_fin"
                            ]
                        ),

                    "horario":
                        (
                            f"{ui.hora(b['hora_inicio'])}"
                            f" – "
                            f"{ui.hora(b['hora_fin'])}"

                            if b[
                                "hora_inicio"
                            ]

                            else "Día completo"
                        ),

                    "motivo":
                        (
                            b[
                                "motivo"
                            ]
                            or ""
                        ),
                }

                for b in bloqueos
            ],
            {
                "desde":
                    "Desde",

                "hasta":
                    "Hasta",

                "horario":
                    "Horario",

                "motivo":
                    "Motivo",
            },
            vacio=(
                "Sin bloqueos vigentes."
            ),
        )


        if bloqueos:

            etiquetas = {
                (
                    f"{ui.fecha_corta(b['fecha_inicio'])} "
                    f"a "
                    f"{ui.fecha_corta(b['fecha_fin'])}"
                    f" · "
                    f"{b['motivo'] or 'Sin motivo'}"
                ):
                    b

                for b in bloqueos
            }


            quitar = (
                st.selectbox(
                    "Quitar bloqueo",
                    list(
                        etiquetas
                    ),
                    index=None,
                    placeholder=(
                        "Seleccione un bloqueo"
                    ),
                )
            )


            if (
                quitar

                and st.button(
                    "Quitar bloqueo seleccionado",
                    type="primary",
                    use_container_width=True,
                )
            ):

                try:

                    id_bloqueo = (
                        etiquetas[
                            quitar
                        ][
                            "id_bloqueo"
                        ]
                    )


                    respuesta = (
                        db.sb()
                        .table(
                            "bloqueo_agenda"
                        )
                        .delete()
                        .eq(
                            "id_bloqueo",
                            id_bloqueo,
                        )
                        .execute()
                    )


                    if respuesta.data:

                        st.success(
                            (
                                "Bloqueo eliminado "
                                "correctamente. "
                                "El periodo vuelve "
                                "a estar disponible."
                            )
                        )


                        st.rerun()


                    else:

                        st.error(
                            (
                                "No se pudo eliminar "
                                "el bloqueo. "
                                "No se encontró el registro "
                                "o no tienes permisos."
                            )
                        )


                except Exception as e:

                    st.error(
                        (
                            "No se pudo eliminar "
                            "el bloqueo: "
                            f"{db.mensaje_error(e)}"
                        )
                    )


# ============================================================
# GENERAR BLOQUES
# ============================================================

with t_bloques:

    with st.container(
        key="card_generar"
    ):

        st.markdown(
            """
            <div class="card-title">
                Generar disponibilidad
            </div>

            <div class="card-subtitle">
                Define el periodo y las horas
                que estarán disponibles
                para reservas públicas.
            </div>
            """,
            unsafe_allow_html=True,
        )


        st.markdown(
            """
            <div class="agenda-note">
                Se crearán bloques de una hora
                de lunes a viernes.
                Los horarios existentes
                no se duplicarán.
            </div>
            """,
            unsafe_allow_html=True,
        )


        with st.form(
            "generar_bloques_form"
        ):

            c1, c2 = (
                st.columns(
                    2
                )
            )


            desde_generar = (
                c1.date_input(
                    "Desde *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY",
                    key="generar_desde",
                )
            )


            hasta_generar = (
                c2.date_input(
                    "Hasta *",
                    hoy
                    + timedelta(
                        days=30
                    ),
                    min_value=hoy,
                    format="DD-MM-YYYY",
                    key="generar_hasta",
                )
            )


            c3, c4 = (
                st.columns(
                    2
                )
            )


            horas_inicio = [
                time(
                    h
                )
                for h in range(
                    8,
                    20
                )
            ]


            horas_fin = [
                time(
                    h
                )
                for h in range(
                    9,
                    21
                )
            ]


            hora_inicio = (
                c3.selectbox(
                    "Hora inicio *",
                    horas_inicio,
                    index=1,
                    format_func=lambda t: (
                        t.strftime(
                            "%H:%M"
                        )
                    ),
                )
            )


            hora_fin = (
                c4.selectbox(
                    "Hora término *",
                    horas_fin,
                    index=7,
                    format_func=lambda t: (
                        t.strftime(
                            "%H:%M"
                        )
                    ),
                )
            )


            generar = (
                st.form_submit_button(
                    "Generar bloques",
                    type="primary",
                )
            )


        if generar:

            if (
                hasta_generar
                < desde_generar
            ):

                st.error(
                    (
                        "La fecha final "
                        "no puede ser anterior "
                        "a la inicial."
                    )
                )


            elif (
                hora_fin
                <= hora_inicio
            ):

                st.error(
                    (
                        "La hora de término "
                        "debe ser posterior "
                        "a la hora de inicio."
                    )
                )


            else:

                try:

                    n = db.rpc(
                        "generar_bloques",
                        {
                            "p_id_usuario":
                                u[
                                    "id"
                                ],

                            "p_desde":
                                desde_generar,

                            "p_hasta":
                                hasta_generar,

                            "p_hora_inicio":
                                hora_inicio.strftime(
                                    "%H:%M:%S"
                                ),

                            "p_hora_fin":
                                hora_fin.strftime(
                                    "%H:%M:%S"
                                ),
                        },
                    )


                    st.success(
                        (
                            f"Se crearon "
                            f"{n} bloques nuevos."
                        )
                    )


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )
