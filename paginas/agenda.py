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
   CONTENIDO PRINCIPAL
   ========================================================= */

.block-container {
    max-width: 1500px;

    /* Lo bajamos para que AGENDA no quede oculto */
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
    letter-spacing: -0.7px;
    margin-bottom: 7px;
}

.page-description {
    color: #667085;
    font-size: 14px;
    line-height: 1.6;
    margin-bottom: 24px;
}


/* =========================================================
   PESTAÑAS
   ========================================================= */

div[data-baseweb="tab-list"] {
    gap: 8px;
    background: transparent;
    margin-bottom: 20px;
}


/* =========================================================
   TARJETAS
   ========================================================= */

.st-key-card_citas,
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
   TABLAS Y ALERTAS
   ========================================================= */

[data-testid="stDataFrame"] {
    border: 1px solid #EAECF0;
    border-radius: 11px;
    overflow: hidden;
}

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
        Administra las citas del estudio, bloquea periodos no disponibles
        y genera nuevos horarios para la agenda pública.
    </div>
    """,
    unsafe_allow_html=True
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

    reuniones = db.leer(
        "reunion",
        "id_reunion,estado,modalidad,motivo,codigo_reserva,"
        "cliente(nombre_completo,rut,telefono,email),"
        "bloque_horario(fecha,hora_inicio)"
    )

    # Solo reuniones que realmente tienen horario asociado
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


    # --------------------------------------------------------
    # LISTADO Y FILTROS
    # --------------------------------------------------------
    with st.container(key="card_citas"):

        st.markdown(
            """
            <div class="card-title">
                Calendario de citas
            </div>

            <div class="card-subtitle">
                Consulta y filtra las reservas registradas en la agenda.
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
            format="DD-MM-YYYY"
        )


        visibles = [
            r
            for r in reuniones
            if r["estado"] in estados
            and ui.a_date(
                r["bloque_horario"]["fecha"]
            ) >= desde
        ]


        st.markdown(
            """
            <div class="agenda-note">
                Al cancelar una cita, su bloque vuelve a quedar disponible
                automáticamente para nuevas reservas en la página pública.
            </div>
            """,
            unsafe_allow_html=True
        )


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


    # --------------------------------------------------------
    # CAMBIAR ESTADO
    # --------------------------------------------------------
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

                c1, c2 = st.columns([3, 1])

                elegida = c1.selectbox(
                    "Cita",
                    list(etiquetas)
                )

                nuevo = c2.selectbox(
                    "Nuevo estado",
                    ESTADOS_REUNION
                )

                guardar_estado = st.form_submit_button(
                    "Guardar estado",
                    type="primary"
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

                    mensaje = "Estado actualizado."

                    if nuevo == "cancelada":
                        mensaje += (
                            " El bloque quedó disponible nuevamente."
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
                Registra una hora específica, un día completo
                o un rango de días sin disponibilidad.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            """
            <div class="agenda-note">
                Los horarios bloqueados dejan de mostrarse como disponibles
                en la página pública de reservas.
            </div>
            """,
            unsafe_allow_html=True
        )


        # ----------------------------------------------------
        # TIPO DE BLOQUEO
        #
        # Queda fuera del formulario para que Streamlit
        # actualice inmediatamente los campos visibles.
        # ----------------------------------------------------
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
        # BLOQUEO POR HORAS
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
                    time(h, 0)
                    for h in range(9, 17)
                ]

                horas_fin = [
                    time(h, 0)
                    for h in range(10, 18)
                ]


                hi = c1.selectbox(
                    "Hora inicio *",
                    horas_inicio,
                    format_func=lambda t: t.strftime("%H:%M")
                )

                hf = c2.selectbox(
                    "Hora término *",
                    horas_fin,
                    format_func=lambda t: t.strftime("%H:%M")
                )


                motivo = st.text_input(
                    "Motivo (opcional)",
                    max_chars=200,
                    placeholder=(
                        "Ej.: audiencia, trámite, reunión..."
                    )
                )


                bloquear = st.form_submit_button(
                    "Bloquear horario",
                    type="primary"
                )


            if bloquear:

                datos = {
                    "id_usuario": u["id"],
                    "fecha_inicio": fecha_bloqueo,
                    "fecha_fin": fecha_bloqueo,
                    "hora_inicio": hi,
                    "hora_fin": hf,
                    "motivo": motivo.strip() or None,
                }


                # Validación básica adicional
                if hf <= hi:

                    st.error(
                        "La hora de término debe ser posterior "
                        "a la hora de inicio."
                    )

                else:

                    errs = validar_bloqueo(datos)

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
                    max_chars=200,
                    placeholder=(
                        "Ej.: vacaciones, jornada administrativa..."
                    )
                )


                bloquear = st.form_submit_button(
                    "Bloquear día completo",
                    type="primary"
                )


            if bloquear:

                datos = {
                    "id_usuario": u["id"],
                    "fecha_inicio": fecha_bloqueo,
                    "fecha_fin": fecha_bloqueo,
                    "hora_inicio": None,
                    "hora_fin": None,
                    "motivo": motivo.strip() or None,
                }


                errs = validar_bloqueo(datos)


                if errs:

                    ui.errores(errs)

                else:

                    try:

                        db.insertar(
                            "bloqueo_agenda",
                            datos
                        )

                        st.success(
                            "Día completo bloqueado correctamente."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            db.mensaje_error(e)
                        )


        # ====================================================
        # RANGO DE DÍAS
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
                    key="bloqueo_rango_desde"
                )


                ff = c2.date_input(
                    "Hasta *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY",
                    key="bloqueo_rango_hasta"
                )


                motivo = st.text_input(
                    "Motivo (opcional)",
                    max_chars=200,
                    placeholder=(
                        "Ej.: vacaciones, capacitación..."
                    )
                )


                bloquear = st.form_submit_button(
                    "Bloquear periodo",
                    type="primary"
                )


            if bloquear:

                if ff < fi:

                    st.error(
                        "La fecha «Hasta» no puede ser "
                        "anterior a «Desde»."
                    )

                else:

                    datos = {
                        "id_usuario": u["id"],
                        "fecha_inicio": fi,
                        "fecha_fin": ff,
                        "hora_inicio": None,
                        "hora_fin": None,
                        "motivo": motivo.strip() or None,
                    }


                    errs = validar_bloqueo(datos)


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


    with st.container(key="card_bloqueos"):

        st.markdown(
            """
            <div class="card-title">
                Bloqueos vigentes
            </div>

            <div class="card-subtitle">
                Periodos actualmente excluidos de la agenda pública.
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
                "Quitar bloqueo seleccionado"
            ):

                try:

                    db.sb().table(
                        "bloqueo_agenda"
                    ).delete().eq(
                        "id_bloqueo",
                        etiquetas[quitar]["id_bloqueo"]
                    ).execute()


                    st.success(
                        "Bloqueo eliminado. "
                        "Esos horarios vuelven a estar disponibles."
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

    with st.container(key="card_generar"):

        st.markdown(
            """
            <div class="card-title">
                Generar disponibilidad
            </div>

            <div class="card-subtitle">
                Crea automáticamente bloques de una hora,
                de lunes a viernes entre las 09:00 y las 16:00.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            """
            <div class="agenda-note">
                Los bloques que ya existen no se duplicarán.
                Solo se crearán nuevos horarios dentro del periodo indicado.
            </div>
            """,
            unsafe_allow_html=True
        )


        with st.form("generar"):

            c1, c2 = st.columns(2)


            desde_generar = c1.date_input(
                "Desde",
                hoy,
                min_value=hoy,
                format="DD-MM-YYYY",
                key="generar_desde"
            )


            hasta_generar = c2.date_input(
                "Hasta",
                hoy + timedelta(days=60),
                min_value=hoy,
                format="DD-MM-YYYY",
                key="generar_hasta"
            )


            generar = st.form_submit_button(
                "Generar bloques",
                type="primary"
            )


        if generar:

            if hasta_generar < desde_generar:

                st.error(
                    "La fecha «Hasta» no puede ser "
                    "anterior a «Desde»."
                )

            else:

                try:

                    n = db.rpc(
                        "generar_bloques",
                        {
                            "p_id_usuario": u["id"],
                            "p_desde": desde_generar,
                            "p_hasta": hasta_generar,
                        }
                    )


                    st.success(
                        f"Se crearon {n} bloques nuevos."
                    )

                except Exception as e:

                    st.error(
                        db.mensaje_error(e)
                    )
