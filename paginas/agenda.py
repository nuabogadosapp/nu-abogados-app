import calendar
from datetime import date, time, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import ESTADOS_REUNION, validar_bloqueo


# ============================================================
# USUARIO Y FECHA
# ============================================================
u = ui.requiere_abogado()
hoy = date.today()


# ============================================================
# ESTADO DEL CALENDARIO
# ============================================================
if "agenda_mes" not in st.session_state:
    st.session_state.agenda_mes = hoy.replace(day=1)

if "agenda_dia" not in st.session_state:
    st.session_state.agenda_dia = hoy


def mes_anterior(fecha):
    if fecha.month == 1:
        return date(fecha.year - 1, 12, 1)

    return date(
        fecha.year,
        fecha.month - 1,
        1
    )


def mes_siguiente(fecha):
    if fecha.month == 12:
        return date(fecha.year + 1, 1, 1)

    return date(
        fecha.year,
        fecha.month + 1,
        1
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


/* =========================================================
   SIDEBAR
   ========================================================= */

section[data-testid="stSidebar"] {
    background: #12263F;
    border-right: none;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] a {
    font-family: 'Manrope', sans-serif;
}

section[data-testid="stSidebar"] [data-testid="stIconMaterial"] {
    font-family: "Material Symbols Rounded" !important;
    font-variation-settings:
        'FILL' 0,
        'wght' 400,
        'GRAD' 0,
        'opsz' 24;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #DCE6F0;
}

section[data-testid="stSidebar"] a {
    color: #DCE6F0 !important;
}

section[data-testid="stSidebar"] a:hover {
    background: rgba(255,255,255,0.07);
    border-radius: 10px;
}


/* =========================================================
   CONTENIDO
   ========================================================= */

.block-container {
    max-width: 1500px;
    padding-top: 65px;
    padding-bottom: 50px;
    padding-left: 38px;
    padding-right: 38px;
}


/* =========================================================
   CABECERA
   ========================================================= */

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


/* =========================================================
   TARJETAS
   ========================================================= */

.st-key-card_calendario,
.st-key-card_detalle,
.st-key-card_estado,
.st-key-card_bloqueo,
.st-key-card_bloqueos,
.st-key-card_generar {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow:
        0 4px 14px rgba(16,24,40,0.035);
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
   CALENDARIO MENSUAL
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

/* Botones de días */
.st-key-card_calendario div[data-testid="stButton"] button {
    width: 100%;
    min-height: 58px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 700;
}

/* Botones navegación mes */
.st-key-card_calendario div[data-testid="stButton"] button:hover {
    border-color: #12263F;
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

div[data-testid="stSelectbox"] > div > div,
div[data-testid="stMultiSelect"] > div > div {
    border-radius: 10px !important;
}


/* =========================================================
   BOTONES PRINCIPALES
   ========================================================= */

div[data-testid="stFormSubmitButton"] button {
    background: #12263F !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 44px;
    font-weight: 700 !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #1A385C !important;
    color: #FFFFFF !important;
}


/* =========================================================
   ALERTAS
   ========================================================= */

div[data-testid="stAlert"] {
    border-radius: 11px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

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
        Administra las reservas de clientes, bloquea periodos
        no disponibles y genera horarios para la agenda pública.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# DATOS
# ============================================================
reuniones = db.leer(
    "reunion",
    "id_reunion,estado,modalidad,motivo,codigo_reserva,"
    "cliente(nombre_completo,rut,telefono,email),"
    "bloque_horario(fecha,hora_inicio)"
)

reuniones = [
    r
    for r in reuniones
    if r.get("bloque_horario")
]

reuniones.sort(
    key=lambda r: (
        r["bloque_horario"]["fecha"],
        r["bloque_horario"]["hora_inicio"]
    )
)


# ============================================================
# PESTAÑAS PRINCIPALES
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
    # CALENDARIO MENSUAL
    # ========================================================
    with st.container(key="card_calendario"):

        st.markdown(
            """
            <div class="card-title">
                Calendario de citas
            </div>

            <div class="card-subtitle">
                Selecciona un día para revisar las citas programadas.
            </div>
            """,
            unsafe_allow_html=True
        )


        mes_actual = st.session_state.agenda_mes


        # ----------------------------------------------------
        # NAVEGACIÓN DEL MES
        # ----------------------------------------------------
        nav1, nav2, nav3 = st.columns(
            [1, 3, 1]
        )


        with nav1:

            if st.button(
                "← Mes anterior",
                use_container_width=True
            ):

                nuevo_mes = mes_anterior(
                    mes_actual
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
                unsafe_allow_html=True
            )


        with nav3:

            if st.button(
                "Mes siguiente →",
                use_container_width=True
            ):

                nuevo_mes = mes_siguiente(
                    mes_actual
                )

                st.session_state.agenda_mes = (
                    nuevo_mes
                )

                st.session_state.agenda_dia = (
                    nuevo_mes
                )

                st.rerun()


        st.write("")


        # ----------------------------------------------------
        # CABECERA DÍAS
        # ----------------------------------------------------
        nombres_dias = [
            "Lun",
            "Mar",
            "Mié",
            "Jue",
            "Vie",
            "Sáb",
            "Dom",
        ]


        columnas_dias = st.columns(7)


        for i, nombre in enumerate(
            nombres_dias
        ):

            with columnas_dias[i]:

                st.markdown(
                    (
                        '<div class="calendar-weekday">'
                        f'{nombre}'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


        # ----------------------------------------------------
        # MATRIZ DEL MES
        # ----------------------------------------------------
        calendario = calendar.Calendar(
            firstweekday=0
        )


        semanas = calendario.monthdatescalendar(
            mes_actual.year,
            mes_actual.month
        )


        for semana in semanas:

            columnas = st.columns(7)


            for indice, dia in enumerate(
                semana
            ):

                with columnas[indice]:

                    # Días fuera del mes
                    if dia.month != mes_actual.month:

                        st.markdown(
                            "<div style='height:58px;'></div>",
                            unsafe_allow_html=True
                        )

                        continue


                    citas_dia = [
                        r
                        for r in reuniones
                        if ui.a_date(
                            r["bloque_horario"]["fecha"]
                        ) == dia
                    ]


                    cantidad = len(
                        citas_dia
                    )


                    # Texto del botón
                    if cantidad:

                        texto_dia = (
                            f"{dia.day} · "
                            f"{cantidad} cita"
                            f"{'s' if cantidad != 1 else ''}"
                        )

                    else:

                        texto_dia = (
                            str(dia.day)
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
                        use_container_width=True
                    ):

                        st.session_state.agenda_dia = (
                            dia
                        )

                        st.rerun()


        st.markdown(
            """
            <div class="agenda-note">
                Los días que muestran “1 cita”, “2 citas”, etc.
                tienen reservas registradas. Seleccione cualquier día
                para revisar su detalle.
            </div>
            """,
            unsafe_allow_html=True
        )


    # ========================================================
    # DETALLE DEL DÍA SELECCIONADO
    # ========================================================
    dia_seleccionado = (
        st.session_state.agenda_dia
    )


    citas_dia = [
        r
        for r in reuniones
        if ui.a_date(
            r["bloque_horario"]["fecha"]
        ) == dia_seleccionado
    ]


    with st.container(key="card_detalle"):

        st.markdown(
            (
                '<div class="card-title">'
                f'Citas del '
                f'{ui.fecha_larga(dia_seleccionado)}'
                '</div>'

                '<div class="card-subtitle">'
                'Detalle de las reservas programadas '
                'para el día seleccionado.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        ui.tabla(
            [
                {
                    "hora": ui.hora(
                        r["bloque_horario"][
                            "hora_inicio"
                        ]
                    ),
                    "cliente": (
                        r["cliente"][
                            "nombre_completo"
                        ]
                    ),
                    "telefono": (
                        r["cliente"][
                            "telefono"
                        ]
                    ),
                    "modalidad": (
                        r["modalidad"]
                    ),
                    "motivo": (
                        r["motivo"]
                    ),
                    "codigo": (
                        r["codigo_reserva"]
                    ),
                    "estado": (
                        r["estado"]
                    ),
                }
                for r in citas_dia
            ],
            {
                "hora": "Hora",
                "cliente": "Cliente",
                "telefono": "Teléfono",
                "modalidad": "Modalidad",
                "motivo": "Motivo",
                "codigo": "Código",
                "estado": "Estado",
            },
            vacio=(
                "No hay citas programadas "
                "para este día."
            )
        )


    # ========================================================
    # ACTUALIZAR ESTADO
    # ========================================================
    if citas_dia:

        with st.container(
            key="card_estado"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Actualizar cita
                </div>

                <div class="card-subtitle">
                    Cambia el estado de una reserva del día seleccionado.
                </div>
                """,
                unsafe_allow_html=True
            )


            etiquetas = {
                (
                    f"{ui.hora(r['bloque_horario']['hora_inicio'])}"
                    f" · {r['cliente']['nombre_completo']}"
                    f" · {r['codigo_reserva']}"
                ): r
                for r in citas_dia
            }


            with st.form(
                "estado_cita"
            ):

                c1, c2 = st.columns(
                    [3, 1]
                )


                elegida = c1.selectbox(
                    "Cita",
                    list(etiquetas)
                )


                nuevo = c2.selectbox(
                    "Nuevo estado",
                    ESTADOS_REUNION
                )


                guardar_estado = (
                    st.form_submit_button(
                        "Guardar estado",
                        type="primary"
                    )
                )


            if guardar_estado:

                r = etiquetas[
                    elegida
                ]

                try:

                    db.actualizar(
                        "reunion",
                        "id_reunion",
                        r["id_reunion"],
                        {
                            "estado": nuevo
                        }
                    )


                    mensaje = (
                        "Estado actualizado."
                    )


                    if nuevo == "cancelada":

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
                        db.mensaje_error(e)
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
                Registra una hora, un día completo
                o un rango de días sin disponibilidad.
            </div>
            """,
            unsafe_allow_html=True
        )


        tipo_bloqueo = st.selectbox(
            "Tipo de bloqueo",
            [
                "Por horas",
                "Día completo",
                "Rango de días",
            ],
            key="tipo_bloqueo"
        )


        # ----------------------------------------------------
        # POR HORAS
        # ----------------------------------------------------
        if tipo_bloqueo == "Por horas":

            with st.form(
                "bloqueo_horas",
                clear_on_submit=True
            ):

                fecha_bloqueo = st.date_input(
                    "Fecha *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY"
                )


                c1, c2 = st.columns(2)


                horas_inicio = [
                    time(h)
                    for h in range(8, 20)
                ]


                horas_fin = [
                    time(h)
                    for h in range(9, 21)
                ]


                hi = c1.selectbox(
                    "Hora inicio *",
                    horas_inicio,
                    index=1,
                    format_func=lambda t: (
                        t.strftime("%H:%M")
                    )
                )


                hf = c2.selectbox(
                    "Hora término *",
                    horas_fin,
                    index=1,
                    format_func=lambda t: (
                        t.strftime("%H:%M")
                    )
                )


                motivo = st.text_input(
                    "Motivo (opcional)",
                    max_chars=200
                )


                bloquear = (
                    st.form_submit_button(
                        "Bloquear horario",
                        type="primary"
                    )
                )


            if bloquear:

                if hf <= hi:

                    st.error(
                        "La hora de término debe "
                        "ser posterior a la hora de inicio."
                    )

                else:

                    datos = {
                        "id_usuario": u["id"],
                        "fecha_inicio": fecha_bloqueo,
                        "fecha_fin": fecha_bloqueo,
                        "hora_inicio": hi,
                        "hora_fin": hf,
                        "motivo": (
                            motivo.strip()
                            or None
                        ),
                    }


                    errs = validar_bloqueo(
                        datos
                    )


                    if errs:

                        ui.errores(errs)

                    else:

                        try:

                            db.insertar(
                                "bloqueo_agenda",
                                datos
                            )

                            st.success(
                                "Horario bloqueado correctamente."
                            )

                            st.rerun()

                        except Exception as e:

                            st.error(
                                db.mensaje_error(e)
                            )


        # ----------------------------------------------------
        # DÍA COMPLETO
        # ----------------------------------------------------
        elif tipo_bloqueo == "Día completo":

            with st.form(
                "bloqueo_dia",
                clear_on_submit=True
            ):

                fecha_bloqueo = st.date_input(
                    "Fecha *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY"
                )


                motivo = st.text_input(
                    "Motivo (opcional)",
                    max_chars=200
                )


                bloquear = (
                    st.form_submit_button(
                        "Bloquear día completo",
                        type="primary"
                    )
                )


            if bloquear:

                datos = {
                    "id_usuario": u["id"],
                    "fecha_inicio": fecha_bloqueo,
                    "fecha_fin": fecha_bloqueo,
                    "hora_inicio": None,
                    "hora_fin": None,
                    "motivo": (
                        motivo.strip()
                        or None
                    ),
                }


                errs = validar_bloqueo(
                    datos
                )


                if errs:

                    ui.errores(errs)

                else:

                    try:

                        db.insertar(
                            "bloqueo_agenda",
                            datos
                        )

                        st.success(
                            "Día completo bloqueado."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            db.mensaje_error(e)
                        )


        # ----------------------------------------------------
        # RANGO DE DÍAS
        # ----------------------------------------------------
        else:

            with st.form(
                "bloqueo_rango",
                clear_on_submit=True
            ):

                c1, c2 = st.columns(2)


                fi = c1.date_input(
                    "Desde *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY",
                    key="rango_desde"
                )


                ff = c2.date_input(
                    "Hasta *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY",
                    key="rango_hasta"
                )


                motivo = st.text_input(
                    "Motivo (opcional)",
                    max_chars=200
                )


                bloquear = (
                    st.form_submit_button(
                        "Bloquear periodo",
                        type="primary"
                    )
                )


            if bloquear:

                if ff < fi:

                    st.error(
                        "La fecha final no puede ser "
                        "anterior a la inicial."
                    )

                else:

                    datos = {
                        "id_usuario": u["id"],
                        "fecha_inicio": fi,
                        "fecha_fin": ff,
                        "hora_inicio": None,
                        "hora_fin": None,
                        "motivo": (
                            motivo.strip()
                            or None
                        ),
                    }


                    errs = validar_bloqueo(
                        datos
                    )


                    if errs:

                        ui.errores(errs)

                    else:

                        try:

                            db.insertar(
                                "bloqueo_agenda",
                                datos
                            )

                            st.success(
                                "Periodo bloqueado correctamente."
                            )

                            st.rerun()

                        except Exception as e:

                            st.error(
                                db.mensaje_error(e)
                            )


    # ========================================================
    # BLOQUEOS VIGENTES
    # ========================================================
    bloqueos = [
        b
        for b in db.leer(
            "bloqueo_agenda",
            orden="fecha_inicio"
        )
        if ui.a_date(
            b["fecha_fin"]
        ) >= hoy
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
                Periodos excluidos de la agenda pública.
            </div>
            """,
            unsafe_allow_html=True
        )


        ui.tabla(
            [
                {
                    "desde": ui.fecha_corta(
                        b["fecha_inicio"]
                    ),
                    "hasta": ui.fecha_corta(
                        b["fecha_fin"]
                    ),
                    "horario": (
                        f"{ui.hora(b['hora_inicio'])}"
                        f" – {ui.hora(b['hora_fin'])}"
                        if b["hora_inicio"]
                        else "Día completo"
                    ),
                    "motivo": (
                        b["motivo"]
                        or ""
                    ),
                }
                for b in bloqueos
            ],
            {
                "desde": "Desde",
                "hasta": "Hasta",
                "horario": "Horario",
                "motivo": "Motivo",
            },
            vacio="Sin bloqueos vigentes."
        )


        if bloqueos:

            etiquetas = {
                (
                    f"{ui.fecha_corta(b['fecha_inicio'])} "
                    f"a {ui.fecha_corta(b['fecha_fin'])}"
                    f" · {b['motivo'] or 'Sin motivo'}"
                ): b
                for b in bloqueos
            }


            quitar = st.selectbox(
                "Quitar bloqueo",
                list(etiquetas),
                index=None,
                placeholder="Seleccione un bloqueo"
            )


            if quitar and st.button(
                "Quitar bloqueo seleccionado",
                type="primary",
                use_container_width=True
            ):

                try:

                    id_bloqueo = etiquetas[quitar][
                        "id_bloqueo"
                    ]

                    respuesta = (
                        db.sb()
                        .table("bloqueo_agenda")
                        .delete()
                        .eq(
                            "id_bloqueo",
                            id_bloqueo
                        )
                        .execute()
                    )

                    if respuesta.data:

                        st.success(
                            "Bloqueo eliminado correctamente. "
                            "El periodo vuelve a estar disponible."
                        )

                        st.rerun()

                    else:

                        st.error(
                            "No se pudo eliminar el bloqueo. "
                            "No se encontró el registro o no tienes permisos."
                        )

                except Exception as e:

                    st.error(
                        "No se pudo eliminar el bloqueo: "
                        f"{db.mensaje_error(e)}"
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
                Define el periodo y las horas que estarán
                disponibles para reservas públicas.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            """
            <div class="agenda-note">
                Se crearán bloques de una hora de lunes a viernes.
                Los horarios existentes no se duplicarán.
            </div>
            """,
            unsafe_allow_html=True
        )


        with st.form(
            "generar_bloques_form"
        ):

            c1, c2 = st.columns(2)


            desde_generar = c1.date_input(
                "Desde *",
                hoy,
                min_value=hoy,
                format="DD-MM-YYYY",
                key="generar_desde"
            )


            hasta_generar = c2.date_input(
                "Hasta *",
                hoy + timedelta(days=30),
                min_value=hoy,
                format="DD-MM-YYYY",
                key="generar_hasta"
            )


            c3, c4 = st.columns(2)


            horas_inicio = [
                time(h)
                for h in range(8, 20)
            ]


            horas_fin = [
                time(h)
                for h in range(9, 21)
            ]


            hora_inicio = c3.selectbox(
                "Hora inicio *",
                horas_inicio,
                index=1,
                format_func=lambda t: (
                    t.strftime("%H:%M")
                )
            )


            hora_fin = c4.selectbox(
                "Hora término *",
                horas_fin,
                index=7,
                format_func=lambda t: (
                    t.strftime("%H:%M")
                )
            )


            generar = (
                st.form_submit_button(
                    "Generar bloques",
                    type="primary"
                )
            )


        if generar:

            if hasta_generar < desde_generar:

                st.error(
                    "La fecha final no puede ser "
                    "anterior a la inicial."
                )

            elif hora_fin <= hora_inicio:

                st.error(
                    "La hora de término debe ser "
                    "posterior a la hora de inicio."
                )

            else:

                try:

                    n = db.rpc(
                        "generar_bloques",
                        {
                            "p_id_usuario": u["id"],
                            "p_desde": desde_generar,
                            "p_hasta": hasta_generar,
                            "p_hora_inicio": (
                                hora_inicio.strftime(
                                    "%H:%M:%S"
                                )
                            ),
                            "p_hora_fin": (
                                hora_fin.strftime(
                                    "%H:%M:%S"
                                )
                            ),
                        }
                    )


                    st.success(
                        f"Se crearon {n} bloques nuevos."
                    )

                except Exception as e:

                    st.error(
                        db.mensaje_error(e)
                    )
