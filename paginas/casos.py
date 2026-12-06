from datetime import date

import streamlit as st

from lib import db, ui
from lib.validaciones import (
    ESTADOS_CASO,
    MATERIAS,
    validar_caso,
)


# ============================================================
# USUARIO Y FECHA
# ============================================================

ui.requiere_abogado()

hoy = date.today()


# ============================================================
# MENSAJE PERSISTENTE
# ============================================================

mensaje_caso = st.session_state.pop(
    "mensaje_caso",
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

.st-key-card_casos,
.st-key-card_estado_caso,
.st-key-card_nuevo_caso {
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
div[data-testid="stDateInput"] input,
div[data-testid="stTextArea"] textarea {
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
        EXPEDIENTES
    </div>

    <div class="page-title">
        Casos
    </div>

    <div class="page-description">
        Administra las causas y asuntos asociados
        a los clientes del estudio jurídico.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# MENSAJE
# ============================================================

if mensaje_caso:

    st.success(
        mensaje_caso
    )


# ============================================================
# CARGAR CASOS
# ============================================================

casos = db.leer(
    "caso",
    (
        "id_caso,"
        "id_cliente,"
        "rol_causa,"
        "materia,"
        "tribunal,"
        "fecha_inicio,"
        "estado,"
        "descripcion,"
        "cliente(nombre_completo,rut)"
    ),
    orden="fecha_inicio",
    desc=True,
)


# ============================================================
# RESUMEN
# ============================================================

activos = [
    caso
    for caso in casos
    if str(
        caso.get(
            "estado",
            ""
        )
    ).lower()
    == "activo"
]


suspendidos = [
    caso
    for caso in casos
    if str(
        caso.get(
            "estado",
            ""
        )
    ).lower()
    == "suspendido"
]


cerrados = [
    caso
    for caso in casos
    if str(
        caso.get(
            "estado",
            ""
        )
    ).lower()
    == "cerrado"
]


k1, k2, k3, k4 = st.columns(
    4
)


k1.metric(
    "Total de casos",
    len(
        casos
    )
)


k2.metric(
    "Activos",
    len(
        activos
    )
)


k3.metric(
    "Suspendidos",
    len(
        suspendidos
    )
)


k4.metric(
    "Cerrados",
    len(
        cerrados
    )
)


# ============================================================
# PESTAÑAS
# ============================================================

t_lista, t_nuevo = st.tabs(
    [
        "Casos",
        "Nuevo caso",
    ]
)


# ============================================================
# LISTADO
# ============================================================

with t_lista:

    with st.container(
        key="card_casos"
    ):

        st.markdown(
            """
            <div class="card-title">
                Casos registrados
            </div>

            <div class="card-subtitle">
                Busca por rol, cliente o tribunal
                y filtra según estado o materia.
            </div>
            """,
            unsafe_allow_html=True,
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
                "Rol, cliente o tribunal"
            ),
            key="buscar_caso",
        )


        estado_filtro = c2.selectbox(
            "Estado",
            [
                "Todos",
                "Activo",
                "Suspendido",
                "Cerrado",
            ],
            key="estado_caso_filtro",
        )


        materia_filtro = c3.selectbox(
            "Materia",
            [
                "Todas",
                *MATERIAS,
            ],
            key="materia_caso_filtro",
        )


        visibles = []


        for caso in casos:

            cliente_data = (
                caso.get(
                    "cliente"
                )
                or {}
            )


            if estado_filtro != "Todos":

                if (
                    str(
                        caso.get(
                            "estado",
                            ""
                        )
                    ).lower()
                    != estado_filtro.lower()
                ):

                    continue


            if materia_filtro != "Todas":

                if (
                    caso.get(
                        "materia"
                    )
                    != materia_filtro
                ):

                    continue


            if buscar:

                texto_busqueda = (
                    buscar
                    .strip()
                    .lower()
                )


                rol_texto = str(
                    caso.get(
                        "rol_causa",
                        ""
                    )
                ).lower()


                nombre_cliente = str(
                    cliente_data.get(
                        "nombre_completo",
                        ""
                    )
                ).lower()


                tribunal_texto = str(
                    caso.get(
                        "tribunal"
                    )
                    or ""
                ).lower()


                if not (
                    texto_busqueda
                    in rol_texto

                    or texto_busqueda
                    in nombre_cliente

                    or texto_busqueda
                    in tribunal_texto
                ):

                    continue


            visibles.append(
                caso
            )


        filas = []


        for caso in visibles:

            cliente_data = (
                caso.get(
                    "cliente"
                )
                or {}
            )


            filas.append(
                {
                    "rol":
                        caso.get(
                            "rol_causa"
                        )
                        or "",

                    "cliente":
                        cliente_data.get(
                            "nombre_completo"
                        )
                        or "",

                    "rut":
                        cliente_data.get(
                            "rut"
                        )
                        or "",

                    "materia":
                        caso.get(
                            "materia"
                        )
                        or "",

                    "tribunal":
                        caso.get(
                            "tribunal"
                        )
                        or "—",

                    "inicio":
                        (
                            ui.fecha_corta(
                                caso.get(
                                    "fecha_inicio"
                                )
                            )
                            if caso.get(
                                "fecha_inicio"
                            )
                            else ""
                        ),

                    "estado":
                        str(
                            caso.get(
                                "estado"
                            )
                            or ""
                        ).capitalize(),

                    "descripcion":
                        caso.get(
                            "descripcion"
                        )
                        or "",
                }
            )


        if visibles:

            st.caption(
                (
                    f"{len(visibles)} caso"
                    f'{"s" if len(visibles) != 1 else ""} '
                    "encontrado"
                    f'{"s" if len(visibles) != 1 else ""}.'
                )
            )


            ui.tabla(
                filas,
                {
                    "rol":
                        "Rol",

                    "cliente":
                        "Cliente",

                    "rut":
                        "RUT",

                    "materia":
                        "Materia",

                    "tribunal":
                        "Tribunal",

                    "inicio":
                        "Fecha de inicio",

                    "estado":
                        "Estado",

                    "descripcion":
                        "Descripción",
                },
                vacio=(
                    "No hay casos registrados."
                ),
            )


        else:

            st.markdown(
                """
                <div class="no-results">

                    <div class="no-results-title">
                        No se encontraron casos
                    </div>

                    <div class="no-results-text">
                        Cambie los filtros o realice otra búsqueda.
                    </div>

                </div>
                """,
                unsafe_allow_html=True,
            )


    # ========================================================
    # ACCIONES DEL CASO
    # ========================================================

    if visibles:

        with st.container(
            key="card_estado_caso"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Acciones del caso
                </div>

                <div class="card-subtitle">
                    Selecciona un caso y utiliza los iconos para
                    editarlo o eliminarlo.
                </div>
                """,
                unsafe_allow_html=True,
            )


            etiquetas = {}


            for caso in visibles:

                cliente_data = (
                    caso.get(
                        "cliente"
                    )
                    or {}
                )


                nombre_cliente = (
                    cliente_data.get(
                        "nombre_completo"
                    )
                    or "Sin cliente"
                )


                etiqueta = (
                    f"{caso.get('rol_causa')} "
                    f"· {nombre_cliente}"
                )


                etiquetas[
                    etiqueta
                ] = caso


            c_sel, c_edit, c_del = st.columns(
                [
                    10,
                    1,
                    1,
                ],
                vertical_alignment="bottom",
            )


            seleccion = c_sel.selectbox(
                "Caso",
                list(
                    etiquetas
                ),
                key="caso_acciones_selector",
            )


            caso_actual = (
                etiquetas[
                    seleccion
                ]
            )


            if c_edit.button(
                "",
                key="editar_caso_icono",
                help="Editar caso",
                icon=":material/edit:",
                type="tertiary",
                use_container_width=True,
            ):

                st.session_state.caso_editar_id = (
                    caso_actual[
                        "id_caso"
                    ]
                )

                st.session_state.pop(
                    "caso_eliminar_id",
                    None,
                )

                st.rerun()


            if c_del.button(
                "",
                key="eliminar_caso_icono",
                help="Eliminar caso",
                icon=":material/delete:",
                type="tertiary",
                use_container_width=True,
            ):

                st.session_state.caso_eliminar_id = (
                    caso_actual[
                        "id_caso"
                    ]
                )

                st.session_state.pop(
                    "caso_editar_id",
                    None,
                )

                st.rerun()


            # =================================================
            # EDITAR CASO
            # =================================================

            id_editar = st.session_state.get(
                "caso_editar_id"
            )


            caso_editar = next(
                (
                    caso
                    for caso in casos
                    if caso.get(
                        "id_caso"
                    ) == id_editar
                ),
                None,
            )


            if caso_editar:

                st.divider()

                st.markdown(
                    (
                        "**Editar caso "
                        f"{caso_editar.get('rol_causa') or ''}**"
                    )
                )


                cliente_editar = (
                    caso_editar.get(
                        "cliente"
                    )
                    or {}
                )


                materia_actual = (
                    caso_editar.get(
                        "materia"
                    )
                )


                indice_materia = (
                    MATERIAS.index(
                        materia_actual
                    )
                    if materia_actual
                    in MATERIAS
                    else 0
                )


                estado_actual = str(
                    caso_editar.get(
                        "estado"
                    )
                    or "activo"
                ).lower()


                indice_estado = (
                    ESTADOS_CASO.index(
                        estado_actual
                    )
                    if estado_actual
                    in ESTADOS_CASO
                    else 0
                )


                with st.form(
                    "editar_caso_form"
                ):

                    st.text_input(
                        "Cliente",
                        (
                            cliente_editar.get(
                                "nombre_completo"
                            )
                            or "Sin cliente"
                        ),
                        disabled=True,
                    )


                    e1, e2 = st.columns(
                        2
                    )


                    rol_editado = e1.text_input(
                        "Rol de causa *",
                        caso_editar.get(
                            "rol_causa"
                        )
                        or "",
                    )


                    materia_editada = e2.selectbox(
                        "Materia *",
                        MATERIAS,
                        index=indice_materia,
                    )


                    tribunal_editado = st.text_input(
                        "Tribunal",
                        caso_editar.get(
                            "tribunal"
                        )
                        or "",
                    )


                    e3, e4 = st.columns(
                        2
                    )


                    fecha_editada = e3.date_input(
                        "Fecha de inicio *",
                        ui.a_date(
                            caso_editar.get(
                                "fecha_inicio"
                            )
                        ),
                        format="DD-MM-YYYY",
                    )


                    estado_editado = e4.selectbox(
                        "Estado *",
                        ESTADOS_CASO,
                        index=indice_estado,
                        format_func=lambda e: (
                            e.capitalize()
                        ),
                    )


                    descripcion_editada = st.text_area(
                        "Descripción",
                        caso_editar.get(
                            "descripcion"
                        )
                        or "",
                        height=110,
                    )


                    b1, b2 = st.columns(
                        2
                    )


                    guardar_cambios = b1.form_submit_button(
                        "Guardar cambios",
                        type="primary",
                        use_container_width=True,
                    )


                    cancelar_edicion = b2.form_submit_button(
                        "Cancelar",
                        use_container_width=True,
                    )


                if cancelar_edicion:

                    st.session_state.pop(
                        "caso_editar_id",
                        None,
                    )

                    st.rerun()


                if guardar_cambios:

                    rol_limpio = (
                        rol_editado
                        .strip()
                        .upper()
                    )


                    datos_editados = {
                        "id_cliente":
                            caso_editar[
                                "id_cliente"
                            ],

                        "rol_causa":
                            rol_limpio,

                        "materia":
                            materia_editada,

                        "tribunal":
                            (
                                tribunal_editado.strip()
                                or None
                            ),

                        "fecha_inicio":
                            fecha_editada,

                        "estado":
                            estado_editado,

                        "descripcion":
                            (
                                descripcion_editada.strip()
                                or None
                            ),
                    }


                    roles_existentes_edicion = {
                        str(
                            caso.get(
                                "rol_causa",
                                ""
                            )
                        )
                        .strip()
                        .upper()

                        for caso in casos

                        if (
                            caso.get(
                                "id_caso"
                            )
                            != caso_editar.get(
                                "id_caso"
                            )
                            and caso.get(
                                "rol_causa"
                            )
                        )
                    }


                    errores = validar_caso(
                        datos_editados,
                        roles_existentes_edicion,
                    )


                    if errores:

                        ui.errores(
                            errores
                        )

                    else:

                        try:

                            db.actualizar(
                                "caso",
                                "id_caso",
                                caso_editar[
                                    "id_caso"
                                ],
                                {
                                    "rol_causa":
                                        datos_editados[
                                            "rol_causa"
                                        ],

                                    "materia":
                                        datos_editados[
                                            "materia"
                                        ],

                                    "tribunal":
                                        datos_editados[
                                            "tribunal"
                                        ],

                                    "fecha_inicio":
                                        datos_editados[
                                            "fecha_inicio"
                                        ],

                                    "estado":
                                        datos_editados[
                                            "estado"
                                        ],

                                    "descripcion":
                                        datos_editados[
                                            "descripcion"
                                        ],
                                },
                            )


                            st.session_state.pop(
                                "caso_editar_id",
                                None,
                            )


                            st.session_state.mensaje_caso = (
                                f"Caso {rol_limpio} "
                                "actualizado correctamente."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


            # =================================================
            # ELIMINAR CASO
            # =================================================

            id_eliminar = st.session_state.get(
                "caso_eliminar_id"
            )


            caso_eliminar = next(
                (
                    caso
                    for caso in casos
                    if caso.get(
                        "id_caso"
                    ) == id_eliminar
                ),
                None,
            )


            if caso_eliminar:

                st.divider()

                st.warning(
                    (
                        "Está a punto de eliminar el caso "
                        f"{caso_eliminar.get('rol_causa')}."
                    )
                )


                id_caso_eliminar = (
                    caso_eliminar[
                        "id_caso"
                    ]
                )


                eventos_relacionados = db.leer(
                    "evento_legal",
                    "id_evento",
                    id_caso=id_caso_eliminar,
                )


                seguimientos_relacionados = db.leer(
                    "seguimiento",
                    "id_seguimiento",
                    id_caso=id_caso_eliminar,
                )


                acuerdos_relacionados = db.leer(
                    "acuerdo_pago",
                    "id_acuerdo",
                    id_caso=id_caso_eliminar,
                )


                ingresos_relacionados = db.leer(
                    "ingreso",
                    "id_ingreso",
                    id_caso=id_caso_eliminar,
                )


                cantidad_relaciones = (
                    len(
                        eventos_relacionados
                    )
                    + len(
                        seguimientos_relacionados
                    )
                    + len(
                        acuerdos_relacionados
                    )
                    + len(
                        ingresos_relacionados
                    )
                )


                if cantidad_relaciones > 0:

                    st.info(
                        (
                            "Este caso tiene información asociada "
                            "y no se eliminará para mantener la "
                            "trazabilidad. Puede cerrarlo en su lugar."
                        )
                    )


                    st.caption(
                        (
                            f"Audiencias/fechas: {len(eventos_relacionados)} · "
                            f"Seguimientos: {len(seguimientos_relacionados)} · "
                            f"Acuerdos: {len(acuerdos_relacionados)} · "
                            f"Ingresos: {len(ingresos_relacionados)}"
                        )
                    )


                    c_cerrar, c_cancelar = st.columns(
                        2
                    )


                    if c_cerrar.button(
                        "Cerrar caso",
                        type="primary",
                        key="cerrar_caso_relacionado",
                        use_container_width=True,
                    ):

                        try:

                            db.actualizar(
                                "caso",
                                "id_caso",
                                id_caso_eliminar,
                                {
                                    "estado":
                                        "cerrado"
                                },
                            )


                            st.session_state.pop(
                                "caso_eliminar_id",
                                None,
                            )


                            st.session_state.mensaje_caso = (
                                f"Caso {caso_eliminar.get('rol_causa')} "
                                "cerrado correctamente."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


                    if c_cancelar.button(
                        "Cancelar",
                        key="cancelar_eliminar_relacionado",
                        use_container_width=True,
                    ):

                        st.session_state.pop(
                            "caso_eliminar_id",
                            None,
                        )

                        st.rerun()


                else:

                    confirmar_eliminacion = st.checkbox(
                        (
                            "Confirmo que deseo eliminar "
                            "definitivamente este caso."
                        ),
                        key="confirmar_eliminar_caso",
                    )


                    c_confirmar, c_cancelar = st.columns(
                        2
                    )


                    if c_confirmar.button(
                        "Eliminar definitivamente",
                        icon=":material/delete:",
                        type="primary",
                        key="confirmar_eliminar_caso_boton",
                        disabled=not confirmar_eliminacion,
                        use_container_width=True,
                    ):

                        try:

                            respuesta = (
                                db.sb()
                                .table(
                                    "caso"
                                )
                                .delete()
                                .eq(
                                    "id_caso",
                                    id_caso_eliminar,
                                )
                                .execute()
                            )


                            if respuesta.data:

                                st.session_state.pop(
                                    "caso_eliminar_id",
                                    None,
                                )


                                st.session_state.mensaje_caso = (
                                    f"Caso {caso_eliminar.get('rol_causa')} "
                                    "eliminado correctamente."
                                )


                                st.rerun()

                            else:

                                st.error(
                                    (
                                        "No se pudo eliminar el caso. "
                                        "No se encontró el registro o "
                                        "no tiene permisos."
                                    )
                                )


                        except Exception as e:

                            st.error(
                                (
                                    "No se pudo eliminar el caso: "
                                    f"{db.mensaje_error(e)}"
                                )
                            )


                    if c_cancelar.button(
                        "Cancelar",
                        key="cancelar_eliminar_caso",
                        use_container_width=True,
                    ):

                        st.session_state.pop(
                            "caso_eliminar_id",
                            None,
                        )

                        st.rerun()


# ============================================================
# NUEVO CASO
# ============================================================

with t_nuevo:

    with st.container(
        key="card_nuevo_caso"
    ):

        st.markdown(
            """
            <div class="card-title">
                Nuevo caso
            </div>

            <div class="card-subtitle">
                Asocia una nueva causa a la ficha
                de un cliente registrado.
            </div>
            """,
            unsafe_allow_html=True,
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

            roles_existentes = {
                str(
                    caso.get(
                        "rol_causa",
                        ""
                    )
                )
                .strip()
                .upper()

                for caso in casos

                if caso.get(
                    "rol_causa"
                )
            }


            with st.form(
                "nuevo_caso_form",
                clear_on_submit=True,
            ):

                cliente = st.selectbox(
                    "Cliente *",
                    list(
                        clientes
                    ),
                    index=None,
                    placeholder=(
                        "Seleccione un cliente"
                    ),
                )


                c1, c2 = st.columns(
                    2
                )


                rol = c1.text_input(
                    "Rol de causa *",
                    placeholder=(
                        "Ej.: C-1234-2026"
                    ),
                )


                materia = c2.selectbox(
                    "Materia *",
                    MATERIAS,
                    index=None,
                    placeholder=(
                        "Seleccione la materia"
                    ),
                )


                tribunal = st.text_input(
                    "Tribunal",
                    placeholder=(
                        "Ej.: Juzgado de Letras de Vallenar"
                    ),
                )


                c3, c4 = st.columns(
                    2
                )


                fecha_inicio = (
                    c3.date_input(
                        "Fecha de inicio *",
                        hoy,
                        format="DD-MM-YYYY",
                    )
                )


                estado = c4.selectbox(
                    "Estado *",
                    ESTADOS_CASO,
                    index=0,
                    format_func=lambda e: (
                        e.capitalize()
                    ),
                )


                descripcion = (
                    st.text_area(
                        "Descripción",
                        placeholder=(
                            "Resumen breve de la causa, "
                            "antecedentes principales o "
                            "materia del conflicto."
                        ),
                        height=110,
                    )
                )


                guardar = (
                    st.form_submit_button(
                        "Guardar caso",
                        type="primary",
                    )
                )


            if guardar:

                rol_limpio = (
                    rol
                    .strip()
                    .upper()
                )


                datos = {
                    "id_cliente":
                        clientes.get(
                            cliente
                        ),

                    "rol_causa":
                        rol_limpio,

                    "materia":
                        materia,

                    "tribunal":
                        (
                            tribunal.strip()
                            or None
                        ),

                    "fecha_inicio":
                        fecha_inicio,

                    "estado":
                        estado,

                    "descripcion":
                        (
                            descripcion.strip()
                            or None
                        ),
                }


                errores = (
                    validar_caso(
                        datos,
                        roles_existentes,
                    )
                )


                if errores:

                    ui.errores(
                        errores
                    )


                else:

                    try:

                        db.insertar(
                            "caso",
                            datos,
                        )


                        st.session_state.mensaje_caso = (
                            f"Caso {rol_limpio} "
                            "creado correctamente y "
                            "asociado a la ficha del cliente."
                        )


                        st.rerun()


                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )
