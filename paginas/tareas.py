from datetime import date, timedelta

import streamlit as st

from lib import db, ui


# ============================================================
# USUARIO Y FECHAS
# ============================================================

ui.requiere_abogado()

hoy = date.today()
manana = hoy + timedelta(days=1)
fin_7_dias = hoy + timedelta(days=7)


# ============================================================
# MENSAJE PERSISTENTE
# ============================================================

mensaje_tarea = st.session_state.pop(
    "mensaje_tarea",
    None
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


/* Mantener los íconos de Streamlit */

section[data-testid="stSidebar"]
[data-testid="stIconMaterial"] {

    font-family:
        "Material Symbols Rounded"
        !important;

    font-variation-settings:
        'FILL' 0,
        'wght' 400,
        'GRAD' 0,
        'opsz' 24;

    font-style: normal !important;
    font-weight: normal !important;
    font-size: 20px !important;

    line-height: 1 !important;
    letter-spacing: normal !important;
    text-transform: none !important;

    white-space: nowrap !important;
    word-wrap: normal !important;

    direction: ltr !important;

    -webkit-font-feature-settings:
        'liga' !important;

    -webkit-font-smoothing:
        antialiased !important;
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
   KPI
   ========================================================= */

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 16px 18px;
    min-height: 110px;
    box-shadow:
        0 4px 14px rgba(16,24,40,0.03);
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
   TARJETAS
   ========================================================= */

.st-key-card_prioridad,
.st-key-card_tareas,
.st-key-card_actualizar_tarea,
.st-key-card_nueva_tarea {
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
   AVISOS
   ========================================================= */

.task-alert {
    background: #FFF9ED;
    border: 1px solid #F2D59C;
    border-left: 4px solid #D4AF6A;
    border-radius: 12px;
    padding: 13px 15px;
    color: #6B5A35;
    font-size: 13px;
    line-height: 1.6;
    margin-bottom: 20px;
}

.task-danger {
    background: #FFF4F2;
    border: 1px solid #FECDCA;
    border-left: 4px solid #D92D20;
    border-radius: 12px;
    padding: 13px 15px;
    color: #B42318;
    font-size: 13px;
    line-height: 1.6;
    margin-bottom: 20px;
}


/* =========================================================
   SIN RESULTADOS
   ========================================================= */

.no-results {
    background: #F9FAFB;
    border: 1px dashed #D0D5DD;
    border-radius: 14px;
    padding: 28px;
    text-align: center;
    margin-top: 10px;
}

.no-results-title {
    color: #344054;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 6px;
}

.no-results-text {
    color: #98A2B3;
    font-size: 13px;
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
    min-height: 44px;
    font-weight: 700 !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #1A385C !important;
    color: #FFFFFF !important;
}


/* =========================================================
   TABLAS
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
        ORGANIZACIÓN
    </div>

    <div class="page-title">
        Tareas y plazos
    </div>

    <div class="page-description">
        Administra tus pendientes y fechas límite para mantener
        el seguimiento de cada cliente y evitar atrasos.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# MOSTRAR MENSAJE DESPUÉS DEL RERUN
# ============================================================

if mensaje_tarea:

    st.success(
        mensaje_tarea
    )


# ============================================================
# CARGAR TAREAS
# ============================================================

tareas = db.leer(
    "tarea",
    (
        "id_tarea,"
        "descripcion,"
        "fecha_limite,"
        "estado,"
        "cliente(nombre_completo,rut)"
    ),
    orden="fecha_limite"
)


# ============================================================
# CLASIFICACIÓN
# ============================================================

pendientes = [
    t
    for t in tareas
    if t.get(
        "estado"
    ) == "pendiente"
]


hechas = [
    t
    for t in tareas
    if t.get(
        "estado"
    ) == "hecha"
]


atrasadas = [
    t
    for t in pendientes
    if (
        t.get(
            "fecha_limite"
        )
        and ui.a_date(
            t[
                "fecha_limite"
            ]
        ) < hoy
    )
]


vencen_hoy = [
    t
    for t in pendientes
    if (
        t.get(
            "fecha_limite"
        )
        and ui.a_date(
            t[
                "fecha_limite"
            ]
        ) == hoy
    )
]


vencen_manana = [
    t
    for t in pendientes
    if (
        t.get(
            "fecha_limite"
        )
        and ui.a_date(
            t[
                "fecha_limite"
            ]
        ) == manana
    )
]


proximos_7 = [
    t
    for t in pendientes
    if (
        t.get(
            "fecha_limite"
        )
        and hoy
        <= ui.a_date(
            t[
                "fecha_limite"
            ]
        )
        <= fin_7_dias
    )
]


# ============================================================
# RESUMEN
# ============================================================

k1, k2, k3, k4, k5 = st.columns(
    5
)


k1.metric(
    "Pendientes",
    len(
        pendientes
    )
)


k2.metric(
    "Vencen hoy",
    len(
        vencen_hoy
    )
)


k3.metric(
    "Vencen mañana",
    len(
        vencen_manana
    )
)


k4.metric(
    "Próximos 7 días",
    len(
        proximos_7
    )
)


k5.metric(
    "Atrasadas",
    len(
        atrasadas
    )
)


# ============================================================
# AVISOS
# ============================================================

if atrasadas:

    st.markdown(
        (
            '<div class="task-danger">'
            f'Tienes {len(atrasadas)} tarea'
            f'{"s" if len(atrasadas) != 1 else ""} '
            'con fecha límite vencida. '
            'Estas tareas requieren revisión prioritaria.'
            '</div>'
        ),
        unsafe_allow_html=True
    )


elif vencen_hoy:

    st.markdown(
        (
            '<div class="task-alert">'
            f'Hoy vence {len(vencen_hoy)} tarea'
            f'{"s" if len(vencen_hoy) != 1 else ""}. '
            'Revísala antes de finalizar la jornada.'
            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# PESTAÑAS
# ============================================================

t_lista, t_nueva = st.tabs(
    [
        "Tareas",
        "Nueva tarea",
    ]
)


# ============================================================
# LISTADO
# ============================================================

with t_lista:

    # ========================================================
    # PRIORIDAD
    # ========================================================

    tareas_prioritarias = (
        atrasadas
        + vencen_hoy
        + vencen_manana
    )


    if tareas_prioritarias:

        tareas_prioritarias = sorted(
            tareas_prioritarias,
            key=lambda t: (
                ui.a_date(
                    t[
                        "fecha_limite"
                    ]
                )
                if t.get(
                    "fecha_limite"
                )
                else date.max
            )
        )


        with st.container(
            key="card_prioridad"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Atención prioritaria
                </div>

                <div class="card-subtitle">
                    Tareas atrasadas o con vencimiento
                    entre hoy y mañana.
                </div>
                """,
                unsafe_allow_html=True
            )


            filas_prioridad = []


            for tarea in tareas_prioritarias:

                fecha_tarea = (
                    ui.a_date(
                        tarea[
                            "fecha_limite"
                        ]
                    )
                )


                if fecha_tarea < hoy:

                    situacion = (
                        "Atrasada"
                    )


                elif fecha_tarea == hoy:

                    situacion = (
                        "Vence hoy"
                    )


                else:

                    situacion = (
                        "Vence mañana"
                    )


                cliente_data = (
                    tarea.get(
                        "cliente"
                    )
                    or {}
                )


                filas_prioridad.append(
                    {
                        "tarea":
                            tarea.get(
                                "descripcion"
                            )
                            or "",

                        "cliente":
                            cliente_data.get(
                                "nombre_completo"
                            )
                            or "",

                        "fecha":
                            ui.fecha_corta(
                                tarea[
                                    "fecha_limite"
                                ]
                            ),

                        "situacion":
                            situacion,
                    }
                )


            ui.tabla(
                filas_prioridad,
                {
                    "tarea":
                        "Tarea",

                    "cliente":
                        "Cliente",

                    "fecha":
                        "Fecha límite",

                    "situacion":
                        "Prioridad",
                },
                vacio=(
                    "No existen tareas prioritarias."
                )
            )


    # ========================================================
    # LISTADO GENERAL
    # ========================================================

    with st.container(
        key="card_tareas"
    ):

        st.markdown(
            """
            <div class="card-title">
                Todas las tareas
            </div>

            <div class="card-subtitle">
                Busca y filtra los pendientes y plazos
                asociados a los clientes.
            </div>
            """,
            unsafe_allow_html=True
        )


        c1, c2, c3 = st.columns(
            [
                2,
                1,
                1,
            ]
        )


        buscar = c1.text_input(
            "Buscar",
            placeholder=(
                "Tarea o nombre del cliente"
            )
        )


        estado_filtro = c2.selectbox(
            "Estado",
            [
                "Pendientes",
                "Hechas",
                "Todas",
            ]
        )


        plazo_filtro = c3.selectbox(
            "Plazo",
            [
                "Todos",
                "Atrasadas",
                "Hoy",
                "Mañana",
                "Próximos 7 días",
                "Sin fecha",
            ]
        )


        # ====================================================
        # FILTROS
        # ====================================================

        visibles = []


        for tarea in tareas:

            estado = tarea.get(
                "estado"
            )


            if (
                estado_filtro
                == "Pendientes"
                and estado
                != "pendiente"
            ):

                continue


            if (
                estado_filtro
                == "Hechas"
                and estado
                != "hecha"
            ):

                continue


            fecha_limite = None


            if tarea.get(
                "fecha_limite"
            ):

                fecha_limite = (
                    ui.a_date(
                        tarea[
                            "fecha_limite"
                        ]
                    )
                )


            if plazo_filtro == "Atrasadas":

                if not (
                    estado
                    == "pendiente"
                    and fecha_limite
                    and fecha_limite
                    < hoy
                ):

                    continue


            elif plazo_filtro == "Hoy":

                if fecha_limite != hoy:

                    continue


            elif plazo_filtro == "Mañana":

                if fecha_limite != manana:

                    continue


            elif plazo_filtro == "Próximos 7 días":

                if not (
                    fecha_limite
                    and hoy
                    <= fecha_limite
                    <= fin_7_dias
                ):

                    continue


            elif plazo_filtro == "Sin fecha":

                if fecha_limite:

                    continue


            if buscar:

                texto = (
                    buscar
                    .strip()
                    .lower()
                )


                descripcion = str(
                    tarea.get(
                        "descripcion",
                        ""
                    )
                ).lower()


                cliente = str(
                    (
                        tarea.get(
                            "cliente"
                        )
                        or {}
                    ).get(
                        "nombre_completo",
                        ""
                    )
                ).lower()


                if not (
                    texto in descripcion
                    or texto in cliente
                ):

                    continue


            visibles.append(
                tarea
            )


        # ====================================================
        # FILAS
        # ====================================================

        filas = []


        for tarea in visibles:

            fecha_limite = (
                ui.a_date(
                    tarea[
                        "fecha_limite"
                    ]
                )
                if tarea.get(
                    "fecha_limite"
                )
                else None
            )


            if (
                tarea.get(
                    "estado"
                )
                == "hecha"
            ):

                situacion = (
                    "Completada"
                )


            elif (
                fecha_limite
                and fecha_limite
                < hoy
            ):

                situacion = (
                    "Atrasada"
                )


            elif fecha_limite == hoy:

                situacion = (
                    "Vence hoy"
                )


            elif fecha_limite == manana:

                situacion = (
                    "Vence mañana"
                )


            elif fecha_limite:

                situacion = (
                    "Pendiente"
                )


            else:

                situacion = (
                    "Sin fecha"
                )


            cliente_data = (
                tarea.get(
                    "cliente"
                )
                or {}
            )


            filas.append(
                {
                    "tarea":
                        tarea.get(
                            "descripcion"
                        )
                        or "",

                    "cliente":
                        cliente_data.get(
                            "nombre_completo"
                        )
                        or "",

                    "vence":
                        (
                            ui.fecha_corta(
                                tarea[
                                    "fecha_limite"
                                ]
                            )
                            if tarea.get(
                                "fecha_limite"
                            )
                            else "Sin fecha"
                        ),

                    "situacion":
                        situacion,

                    "estado":
                        tarea.get(
                            "estado"
                        )
                        or "",
                }
            )


        if visibles:

            st.caption(
                (
                    f"{len(visibles)} tarea"
                    f'{"s" if len(visibles) != 1 else ""} '
                    "encontrada"
                    f'{"s" if len(visibles) != 1 else ""}.'
                )
            )


            ui.tabla(
                filas,
                {
                    "tarea":
                        "Tarea",

                    "cliente":
                        "Cliente",

                    "vence":
                        "Fecha límite",

                    "situacion":
                        "Plazo",

                    "estado":
                        "Estado",
                },
                vacio=(
                    "Sin tareas."
                )
            )


        else:

            st.markdown(
                """
                <div class="no-results">

                    <div class="no-results-title">
                        No se encontraron tareas
                    </div>

                    <div class="no-results-text">
                        Cambie los filtros o realice
                        otra búsqueda.
                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )


    # ========================================================
    # ACTUALIZAR ESTADO
    # ========================================================

    if visibles:

        with st.container(
            key="card_actualizar_tarea"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Actualizar tarea
                </div>

                <div class="card-subtitle">
                    Marca una tarea como pendiente
                    o completada.
                </div>
                """,
                unsafe_allow_html=True
            )


            etiquetas = {}


            for tarea in visibles:

                cliente = (
                    (
                        tarea.get(
                            "cliente"
                        )
                        or {}
                    ).get(
                        "nombre_completo"
                    )
                    or "Sin cliente"
                )


                etiqueta = (
                    f"{tarea['descripcion']} "
                    f"· {cliente}"
                )


                etiquetas[
                    etiqueta
                ] = tarea


            with st.form(
                "actualizar_tarea_form"
            ):

                c1, c2 = st.columns(
                    [
                        3,
                        1,
                    ]
                )


                seleccion = (
                    c1.selectbox(
                        "Tarea",
                        list(
                            etiquetas
                        )
                    )
                )


                tarea_actual = (
                    etiquetas[
                        seleccion
                    ]
                )


                estados_tarea = [
                    "pendiente",
                    "hecha",
                ]


                estado_actual = (
                    tarea_actual.get(
                        "estado"
                    )
                )


                indice = (
                    estados_tarea.index(
                        estado_actual
                    )
                    if estado_actual
                    in estados_tarea
                    else 0
                )


                nuevo_estado = (
                    c2.selectbox(
                        "Nuevo estado",
                        estados_tarea,
                        index=indice,
                        format_func=lambda e: (
                            "Pendiente"
                            if e == "pendiente"
                            else "Completada"
                        )
                    )
                )


                guardar_estado = (
                    st.form_submit_button(
                        "Guardar estado",
                        type="primary"
                    )
                )


            if guardar_estado:

                try:

                    db.actualizar(
                        "tarea",
                        "id_tarea",
                        tarea_actual[
                            "id_tarea"
                        ],
                        {
                            "estado":
                                nuevo_estado
                        }
                    )


                    # -----------------------------------------
                    # MENSAJE PERSISTENTE
                    # -----------------------------------------

                    if nuevo_estado == "hecha":

                        st.session_state.mensaje_tarea = (
                            "Tarea marcada como completada correctamente."
                        )

                    else:

                        st.session_state.mensaje_tarea = (
                            "Tarea marcada como pendiente correctamente."
                        )


                    st.rerun()


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )


# ============================================================
# NUEVA TAREA
# ============================================================

with t_nueva:

    with st.container(
        key="card_nueva_tarea"
    ):

        st.markdown(
            """
            <div class="card-title">
                Nueva tarea
            </div>

            <div class="card-subtitle">
                Crea un pendiente, asígnalo a un cliente
                y define su fecha límite.
            </div>
            """,
            unsafe_allow_html=True
        )


        clientes = (
            ui.opciones_clientes()
        )


        if not clientes:

            st.info(
                (
                    "Primero debe registrar un cliente "
                    "en «Clientes y expedientes»."
                )
            )


        else:

            with st.form(
                "nueva_tarea_form",
                clear_on_submit=True
            ):

                descripcion = (
                    st.text_input(
                        "Tarea *",
                        placeholder=(
                            "Ej.: Preparar escrito "
                            "para audiencia"
                        )
                    )
                )


                cliente = (
                    st.selectbox(
                        "Cliente *",
                        list(
                            clientes
                        ),
                        index=None,
                        placeholder=(
                            "Seleccione un cliente"
                        )
                    )
                )


                fecha_limite = (
                    st.date_input(
                        "Fecha límite *",
                        hoy,
                        min_value=hoy,
                        format="DD-MM-YYYY"
                    )
                )


                guardar = (
                    st.form_submit_button(
                        "Guardar tarea",
                        type="primary"
                    )
                )


            if guardar:

                errores = []


                if not descripcion.strip():

                    errores.append(
                        (
                            "Tarea",
                            (
                                "Debe ingresar "
                                "una descripción."
                            )
                        )
                    )


                if not cliente:

                    errores.append(
                        (
                            "Cliente",
                            (
                                "Debe seleccionar "
                                "un cliente."
                            )
                        )
                    )


                if errores:

                    ui.errores(
                        errores
                    )


                else:

                    datos = {
                        "id_cliente":
                            clientes.get(
                                cliente
                            ),

                        "descripcion":
                            descripcion.strip(),

                        "fecha_limite":
                            fecha_limite,

                        "estado":
                            "pendiente",
                    }


                    try:

                        db.insertar(
                            "tarea",
                            datos
                        )


                        # -------------------------------------
                        # MENSAJE PERSISTENTE
                        # -------------------------------------

                        st.session_state.mensaje_tarea = (
                            f"Tarea «{descripcion.strip()}» "
                            "creada correctamente."
                        )


                        st.rerun()


                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )
