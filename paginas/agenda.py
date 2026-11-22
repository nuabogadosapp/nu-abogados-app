from datetime import date, time, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import ESTADOS_REUNION, validar_bloqueo


# ============================================================
# USUARIO
# ============================================================
u = ui.requiere_abogado()
hoy = date.today()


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
.st-key-card_lista,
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
    margin-bottom: 4px;
}

.card-subtitle {
    color: #98A2B3;
    font-size: 12px;
    line-height: 1.5;
    margin-bottom: 16px;
}


/* =========================================================
   CALENDARIO
   ========================================================= */

.calendar-day {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 13px;
    padding: 14px;
    min-height: 250px;
}

.calendar-day-today {
    border: 2px solid #D4AF6A;
}

.calendar-date {
    color: #12263F;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 13px;
}

.calendar-event {
    background: #EEF4FA;
    border-left: 3px solid #12263F;
    border-radius: 8px;
    padding: 9px 10px;
    margin-bottom: 8px;
}

.calendar-time {
    color: #12263F;
    font-size: 12px;
    font-weight: 800;
}

.calendar-client {
    color: #101828;
    font-size: 12px;
    font-weight: 700;
    margin-top: 3px;
}

.calendar-detail {
    color: #667085;
    font-size: 11px;
    margin-top: 2px;
}

.calendar-empty {
    color: #98A2B3;
    font-size: 12px;
    padding-top: 8px;
}


/* =========================================================
   AVISO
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
   BOTONES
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

div[data-testid="stButton"] button {
    border-radius: 10px !important;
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
# DATOS DE CITAS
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

    vista_calendario, vista_lista = st.tabs(
        [
            "Calendario",
            "Lista",
        ]
    )


    # ========================================================
    # CALENDARIO
    # ========================================================
    with vista_calendario:

        with st.container(key="card_calendario"):

            st.markdown(
                """
                <div class="card-title">
                    Calendario semanal
                </div>

                <div class="card-subtitle">
                    Revisa las citas programadas de lunes a viernes.
                </div>
                """,
                unsafe_allow_html=True
            )


            fecha_referencia = st.date_input(
                "Semana que contiene",
                hoy,
                format="DD-MM-YYYY",
                key="semana_calendario"
            )


            # Lunes de la semana seleccionada
            lunes = (
                fecha_referencia
                - timedelta(
                    days=fecha_referencia.weekday()
                )
            )


            dias_semana = [
                lunes + timedelta(days=i)
                for i in range(5)
            ]


            nombres_dias = [
                "Lunes",
                "Martes",
                "Miércoles",
                "Jueves",
                "Viernes",
            ]


            st.markdown(
                f"**Semana del "
                f"{dias_semana[0].strftime('%d-%m-%Y')} "
                f"al {dias_semana[-1].strftime('%d-%m-%Y')}**"
            )


            columnas = st.columns(5)


            for indice, dia in enumerate(dias_semana):

                citas_dia = [
                    r
                    for r in reuniones
                    if ui.a_date(
                        r["bloque_horario"]["fecha"]
                    ) == dia
                ]


                with columnas[indice]:

                    clase = "calendar-day"

                    if dia == hoy:
                        clase += " calendar-day-today"


                    eventos_html = ""


                    if citas_dia:

                        for r in citas_dia:

                            hora = ui.hora(
                                r["bloque_horario"]["hora_inicio"]
                            )

                            cliente = (
                                r["cliente"]["nombre_completo"]
                            )

                            modalidad = (
                                r["modalidad"]
                                or ""
                            )

                            estado = (
                                r["estado"]
                                or ""
                            )


                            eventos_html += (
                                '<div class="calendar-event">'
                                f'<div class="calendar-time">{hora}</div>'
                                f'<div class="calendar-client">{cliente}</div>'
                                f'<div class="calendar-detail">'
                                f'{modalidad} · {estado}'
                                '</div>'
                                '</div>'
                            )

                    else:

                        eventos_html = (
                            '<div class="calendar-empty">'
                            'Sin citas'
                            '</div>'
                        )


                    st.markdown(
                        (
                            f'<div class="{clase}">'
                            '<div class="calendar-date">'
                            f'{nombres_dias[indice]} '
                            f'{dia.strftime("%d-%m")}'
                            '</div>'
                            f'{eventos_html}'
                            '</div>'
                        ),
                        unsafe_allow_html=True
                    )


            st.markdown(
                """
                <div class="agenda-note" style="margin-top:18px;">
                    Al cancelar una cita, su bloque vuelve a quedar
                    disponible automáticamente para nuevas reservas.
                </div>
                """,
                unsafe_allow_html=True
            )


    # ========================================================
    # LISTA
    # ========================================================
    with vista_lista:

        with st.container(key="card_lista"):

            st.markdown(
                """
                <div class="card-title">
                    Lista de citas
                </div>

                <div class="card-subtitle">
                    Filtra las reservas por estado y fecha.
                </div>
                """,
                unsafe_allow_html=True
            )


            c1, c2 = st.columns(2)


            estados = c1.multiselect(
                "Estado",
                ESTADOS_REUNION,
                default=["agendada"]
            )


            desde = c2.date_input(
                "Desde",
                hoy - timedelta(days=7),
                format="DD-MM-YYYY",
                key="lista_desde"
            )


            visibles = [
                r
                for r in reuniones
                if r["estado"] in estados
                and ui.a_date(
                    r["bloque_horario"]["fecha"]
                ) >= desde
            ]


            ui.tabla(
                [
                    {
                        "fecha": ui.fecha_corta(
                            r["bloque_horario"]["fecha"]
                        ),
                        "hora": ui.hora(
                            r["bloque_horario"]["hora_inicio"]
                        ),
                        "cliente": r["cliente"]["nombre_completo"],
                        "telefono": r["cliente"]["telefono"],
                        "modalidad": r["modalidad"],
                        "motivo": r["motivo"],
                        "codigo": r["codigo_reserva"],
                        "estado": r["estado"],
                    }
                    for r in visibles
                ],
                {
                    "fecha": "Fecha",
                    "hora": "Hora",
                    "cliente": "Cliente",
                    "telefono": "Teléfono",
                    "modalidad": "Modalidad",
                    "motivo": "Motivo",
                    "codigo": "Código",
                    "estado": "Estado",
                },
                vacio="No hay citas con esos filtros."
            )


        # ----------------------------------------------------
        # ACTUALIZAR CITA
        # ----------------------------------------------------
        if visibles:

            with st.container(key="card_estado"):

                st.markdown(
                    """
                    <div class="card-title">
                        Actualizar estado de una cita
                    </div>

                    <div class="card-subtitle">
                        Selecciona una reserva y registra su nuevo estado.
                    </div>
                    """,
                    unsafe_allow_html=True
                )


                etiquetas = {
                    (
                        f"{ui.fecha_corta(r['bloque_horario']['fecha'])} "
                        f"{ui.hora(r['bloque_horario']['hora_inicio'])}"
                        f" · {r['cliente']['nombre_completo']}"
                        f" · {r['codigo_reserva']}"
                    ): r
                    for r in visibles
                }


                with st.form("estado_cita"):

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

                    r = etiquetas[elegida]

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


                        st.success(mensaje)

                        st.rerun()

                    except Exception as e:

                        st.error(
                            db.mensaje_error(e)
                        )


# ============================================================
# BLOQUEAR HORARIO
# ============================================================
with t_bloqueos:

    with st.container(key="card_bloqueo"):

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


        # ====================================================
        # POR HORAS
        # ====================================================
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
                        "La hora de término debe ser "
                        "posterior a la hora de inicio."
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


        # ====================================================
        # DÍA COMPLETO
        # ====================================================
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


        # ====================================================
        # RANGO
        # ====================================================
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
                        b["motivo"] or ""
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
                "Quitar bloqueo seleccionado"
            ):

                try:

                    db.sb().table(
                        "bloqueo_agenda"
                    ).delete().eq(
                        "id_bloqueo",
                        etiquetas[quitar][
                            "id_bloqueo"
                        ]
                    ).execute()


                    st.success(
                        "Bloqueo eliminado."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        db.mensaje_error(e)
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
