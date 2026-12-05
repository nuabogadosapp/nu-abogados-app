from datetime import date

import pandas as pd
import streamlit as st

from lib import db, ui
from lib.validaciones import (
    TIPOS_SEGUIMIENTO,
    normalizar_rut,
    validar_cliente,
)


# ============================================================
# USUARIO
# ============================================================

u = ui.requiere_abogado()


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
   GENERAL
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

.st-key-card_busqueda,
.st-key-card_ficha,
.st-key-card_nuevo {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow: 0 4px 14px rgba(16,24,40,0.035);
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
   FICHA CLIENTE
   ========================================================= */

.client-header {
    background: #F8FAFC;
    border: 1px solid #EAECF0;
    border-radius: 14px;
    padding: 20px 22px;
    margin-bottom: 18px;
}

.client-name {
    color: #12263F;
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 6px;
}

.client-meta {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
}


/* =========================================================
   EXPANDERS
   ========================================================= */

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 12px;
    box-shadow: 0 2px 8px rgba(16,24,40,0.025);
}

div[data-testid="stExpander"] details summary {
    font-weight: 700;
    color: #12263F;
    padding-top: 5px;
    padding-bottom: 5px;
}


/* =========================================================
   AVISO
   ========================================================= */

.confidential-note {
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
   RESULTADOS
   ========================================================= */

.result-info {
    color: #667085;
    font-size: 13px;
    margin-top: 8px;
    margin-bottom: 14px;
}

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

div[data-testid="stTextArea"] textarea {
    border-radius: 10px !important;
    border: 1px solid #D0D5DD !important;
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

    .client-name {
        font-size: 22px;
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
        Clientes y expedientes
    </div>

    <div class="page-description">
        Consulta la ficha completa de cada cliente, sus casos,
        acuerdos, cuotas, pagos, seguimientos y tareas.
    </div>
    """,
    unsafe_allow_html=True
)


st.markdown(
    """
    <div class="confidential-note">
        Información confidencial. Solo puede ser consultada por
        usuarios autorizados del estudio.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# PESTAÑAS PRINCIPALES
# ============================================================

t_lista, t_nuevo = st.tabs(
    [
        "Clientes",
        "Registrar cliente",
    ]
)


# ============================================================
# CLIENTES
# ============================================================

with t_lista:

    # ========================================================
    # CARGAR DATOS GENERALES
    # ========================================================

    clientes_todos = db.leer(
        "cliente",
        orden="nombre_completo"
    )


    casos_busqueda = db.leer(
        "caso",
        "id_cliente,rol_causa,estado"
    )


    tareas_resumen = db.leer(
        "tarea",
        "id_cliente,estado"
    )


    # ========================================================
    # MAPA DE CASOS
    # ========================================================

    casos_por_cliente = {}


    for caso in casos_busqueda:

        id_cliente = caso.get(
            "id_cliente"
        )

        if not id_cliente:
            continue


        casos_por_cliente.setdefault(
            id_cliente,
            []
        ).append(
            caso
        )


    # ========================================================
    # MAPA TAREAS PENDIENTES
    # ========================================================

    tareas_por_cliente = {}


    for tarea in tareas_resumen:

        if tarea.get(
            "estado"
        ) != "pendiente":
            continue


        id_cliente = tarea.get(
            "id_cliente"
        )

        if not id_cliente:
            continue


        tareas_por_cliente[
            id_cliente
        ] = (
            tareas_por_cliente.get(
                id_cliente,
                0
            )
            + 1
        )


    # ========================================================
    # BUSCADOR
    # ========================================================

    with st.container(
        key="card_busqueda"
    ):

        st.markdown(
            """
            <div class="card-title">
                Buscar clientes
            </div>

            <div class="card-subtitle">
                Busca por nombre, RUT o rol de causa.
            </div>
            """,
            unsafe_allow_html=True
        )


        c1, c2 = st.columns(
            [2, 1]
        )


        buscar = c1.text_input(
            "Buscar",
            placeholder=(
                "Nombre, RUT o rol de causa"
            )
        )


        situacion = c2.selectbox(
            "Situación",
            [
                "Todos",
                "Caso activo",
                "Sin caso activo",
            ]
        )


        clientes = []


        for cliente in clientes_todos:

            id_cliente = cliente[
                "id_cliente"
            ]


            casos_cliente = (
                casos_por_cliente.get(
                    id_cliente,
                    []
                )
            )


            tiene_caso_activo = any(
                str(
                    caso.get(
                        "estado",
                        ""
                    )
                ).lower()
                == "activo"

                for caso in casos_cliente
            )


            # ------------------------------------------------
            # FILTRO SITUACIÓN
            # ------------------------------------------------

            if (
                situacion == "Caso activo"
                and not tiene_caso_activo
            ):
                continue


            if (
                situacion == "Sin caso activo"
                and tiene_caso_activo
            ):
                continue


            # ------------------------------------------------
            # FILTRO BÚSQUEDA
            # ------------------------------------------------

            if buscar:

                b = (
                    buscar
                    .strip()
                    .lower()
                    .replace(
                        ".",
                        ""
                    )
                )


                nombre_cliente = (
                    cliente.get(
                        "nombre_completo",
                        ""
                    )
                    .lower()
                )


                rut_cliente = (
                    cliente.get(
                        "rut",
                        ""
                    )
                    .lower()
                    .replace(
                        ".",
                        ""
                    )
                )


                roles = [
                    str(
                        caso.get(
                            "rol_causa",
                            ""
                        )
                    ).lower()

                    for caso in casos_cliente
                ]


                coincide = (
                    b in nombre_cliente
                    or b in rut_cliente
                    or any(
                        b in rol
                        for rol in roles
                    )
                )


                if not coincide:
                    continue


            clientes.append(
                cliente
            )


        # ====================================================
        # CONTADOR
        # ====================================================

        cantidad = len(
            clientes
        )


        if buscar:

            st.markdown(
                (
                    '<div class="result-info">'
                    f'{cantidad} cliente'
                    f'{"s" if cantidad != 1 else ""} '
                    f'encontrado'
                    f'{"s" if cantidad != 1 else ""} '
                    f'para «{buscar}»'
                    '</div>'
                ),
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                (
                    '<div class="result-info">'
                    f'{cantidad} cliente'
                    f'{"s" if cantidad != 1 else ""} '
                    'registrado'
                    f'{"s" if cantidad != 1 else ""}.'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


        # ====================================================
        # TABLA DE CLIENTES
        # ====================================================

        filas_clientes = []


        for cliente in clientes:

            id_cliente = cliente[
                "id_cliente"
            ]


            casos_cliente = (
                casos_por_cliente.get(
                    id_cliente,
                    []
                )
            )


            caso_activo = any(
                str(
                    caso.get(
                        "estado",
                        ""
                    )
                ).lower()
                == "activo"

                for caso in casos_cliente
            )


            filas_clientes.append(
                {
                    "nombre":
                        cliente[
                            "nombre_completo"
                        ],

                    "rut":
                        cliente[
                            "rut"
                        ],

                    "situacion":
                        (
                            "Caso activo"
                            if caso_activo
                            else "Sin caso activo"
                        ),

                    "telefono":
                        cliente.get(
                            "telefono"
                        ),

                    "tareas":
                        tareas_por_cliente.get(
                            id_cliente,
                            0
                        ),
                }
            )


        if clientes:

            ui.tabla(
                filas_clientes,
                {
                    "nombre":
                        "Cliente",

                    "rut":
                        "RUT",

                    "situacion":
                        "Situación",

                    "telefono":
                        "Teléfono",

                    "tareas":
                        "Tareas pendientes",
                },
                vacio=(
                    "No se encontraron clientes."
                )
            )

        else:

            texto_busqueda = (
                buscar
                if buscar
                else "los filtros seleccionados"
            )


            st.markdown(
                (
                    '<div class="no-results">'
                    '<div class="no-results-title">'
                    f'No encontramos clientes con '
                    f'«{texto_busqueda}»'
                    '</div>'

                    '<div class="no-results-text">'
                    'Revise cómo está escrito o busque '
                    'por nombre, RUT o rol de causa.'
                    '</div>'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


    # ========================================================
    # FICHA COMPLETA
    # ========================================================

    if clientes:

        por_etiqueta = {
            (
                f"{cliente['nombre_completo']} "
                f"· {cliente['rut']}"
            ):
                cliente

            for cliente in clientes
        }


        elegido = st.selectbox(
            "Abrir ficha de",
            list(
                por_etiqueta
            ),
            key="cliente_ficha"
        )


        c = por_etiqueta[
            elegido
        ]


        idc = c[
            "id_cliente"
        ]


        # ====================================================
        # CARGAR DATOS DE LA FICHA
        # ====================================================

        casos = db.leer(
            "caso",
            orden="fecha_inicio",
            id_cliente=idc
        )


        acuerdos = db.leer(
            "acuerdo_pago",
            "*,caso(rol_causa)",
            orden="fecha_acuerdo",
            desc=True,
            id_cliente=idc
        )


        ids_acuerdos = {
            acuerdo.get(
                "id_acuerdo"
            )

            for acuerdo in acuerdos

            if acuerdo.get(
                "id_acuerdo"
            )
        }


        cuotas_todas = db.leer(
            "v_control_cuotas",
            "*",
            orden="fecha_vencimiento"
        )


        cuotas_cliente = [
            cuota

            for cuota in cuotas_todas

            if cuota.get(
                "id_acuerdo"
            ) in ids_acuerdos
        ]


        pagos = db.leer(
            "ingreso",
            (
                "fecha_ingreso,"
                "concepto,"
                "materia,"
                "monto,"
                "medio_pago,"
                "observaciones"
            ),
            orden="fecha_ingreso",
            desc=True,
            id_cliente=idc
        )


        tareas = db.leer(
            "tarea",
            orden="fecha_limite",
            id_cliente=idc
        )


        seguimientos = db.leer(
            "seguimiento",
            (
                "tipo,fecha,detalle,"
                "caso(rol_causa)"
            ),
            orden="fecha",
            desc=True,
            id_cliente=idc
        )


        # ====================================================
        # CÁLCULOS
        # ====================================================

        total_acordado = sum(
            int(
                acuerdo.get(
                    "monto_acordado"
                )
                or 0
            )

            for acuerdo in acuerdos
        )


        total_pagado_acuerdos = sum(
            int(
                cuota.get(
                    "monto_pagado"
                )
                or 0
            )

            for cuota in cuotas_cliente
        )


        saldo_pendiente = sum(
            int(
                cuota.get(
                    "saldo_cuota"
                )
                or 0
            )

            for cuota in cuotas_cliente
        )


        cuotas_vencidas = [
            cuota

            for cuota in cuotas_cliente

            if str(
                cuota.get(
                    "estado_calculado",
                    ""
                )
            ).lower()
            == "vencida"
        ]


        total_pagado = sum(
            int(
                pago.get(
                    "monto"
                )
                or 0
            )

            for pago in pagos
        )


        casos_activos = [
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


        tareas_pendientes = [
            tarea

            for tarea in tareas

            if tarea.get(
                "estado"
            )
            == "pendiente"
        ]


        # ====================================================
        # TARJETA PRINCIPAL
        # ====================================================

        with st.container(
            key="card_ficha"
        ):

            st.markdown(
                (
                    '<div class="client-header">'
                    '<div class="client-name">'
                    f'{c["nombre_completo"]}'
                    '</div>'

                    '<div class="client-meta">'
                    f'RUT: {c["rut"]}'
                    f' · Teléfono: {c.get("telefono") or "—"}'
                    f' · Correo: {c.get("email") or "—"}'
                    '</div>'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


            # =================================================
            # RESUMEN GENERAL
            # =================================================

            r1, r2, r3, r4 = st.columns(
                4
            )


            r1.metric(
                "Casos activos",
                len(
                    casos_activos
                )
            )


            r2.metric(
                "Saldo pendiente",
                ui.clp(
                    saldo_pendiente
                )
            )


            r3.metric(
                "Cuotas vencidas",
                len(
                    cuotas_vencidas
                )
            )


            r4.metric(
                "Tareas pendientes",
                len(
                    tareas_pendientes
                )
            )


            st.write("")


            # =================================================
            # 1. DATOS
            # =================================================

            with st.expander(
                "1. Datos del cliente",
                expanded=True
            ):

                with st.form(
                    "editar_cliente"
                ):

                    c1, c2 = st.columns(
                        2
                    )


                    c1.text_input(
                        "RUT",
                        c["rut"],
                        disabled=True,
                        help=(
                            "El RUT no se modifica"
                        )
                    )


                    nombre = c2.text_input(
                        "Nombre completo *",
                        c[
                            "nombre_completo"
                        ]
                    )


                    tel = c1.text_input(
                        "Teléfono *",
                        c[
                            "telefono"
                        ]
                    )


                    email = c2.text_input(
                        "Correo *",
                        c[
                            "email"
                        ]
                    )


                    direccion = st.text_input(
                        "Dirección",
                        (
                            c.get(
                                "direccion"
                            )
                            or ""
                        )
                    )


                    guardar_datos = (
                        st.form_submit_button(
                            "Guardar cambios",
                            type="primary"
                        )
                    )


                if guardar_datos:

                    datos_cliente = {
                        "rut":
                            c[
                                "rut"
                            ],

                        "nombre_completo":
                            nombre.strip(),

                        "telefono":
                            tel.strip(),

                        "email":
                            email.strip(),
                    }


                    errores = validar_cliente(
                        datos_cliente
                    )


                    if errores:

                        ui.errores(
                            errores
                        )

                    else:

                        try:

                            db.actualizar(
                                "cliente",
                                "id_cliente",
                                idc,
                                {
                                    **datos_cliente,

                                    "direccion":
                                        (
                                            direccion.strip()
                                            or None
                                        ),
                                }
                            )


                            st.success(
                                "Datos actualizados."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


            # =================================================
            # 2. CASOS
            # =================================================

            with st.expander(
                (
                    f"2. Casos "
                    f"({len(casos)})"
                ),
                expanded=True
            ):

                ui.tabla(
                    [
                        {
                            **caso,

                            "fecha_inicio":
                                ui.fecha_corta(
                                    caso[
                                        "fecha_inicio"
                                    ]
                                ),
                        }

                        for caso in casos
                    ],
                    {
                        "rol_causa":
                            "Rol",

                        "materia":
                            "Materia",

                        "tribunal":
                            "Tribunal",

                        "fecha_inicio":
                            "Inicio",

                        "estado":
                            "Estado",

                        "descripcion":
                            "Descripción",
                    },
                    vacio=(
                        "Este cliente no tiene casos. "
                        "Puede crear uno desde «Casos»."
                    )
                )


            # =================================================
            # 3. ACUERDOS Y CUOTAS
            # =================================================

            with st.expander(
                (
                    f"3. Acuerdos y cuotas "
                    f"({len(acuerdos)} acuerdos)"
                ),
                expanded=True
            ):

                a1, a2, a3, a4 = st.columns(
                    4
                )


                a1.metric(
                    "Total acordado",
                    ui.clp(
                        total_acordado
                    )
                )


                a2.metric(
                    "Pagado",
                    ui.clp(
                        total_pagado_acuerdos
                    )
                )


                a3.metric(
                    "Saldo pendiente",
                    ui.clp(
                        saldo_pendiente
                    )
                )


                a4.metric(
                    "Cuotas vencidas",
                    len(
                        cuotas_vencidas
                    )
                )


                st.write("")


                st.markdown(
                    "**Acuerdos de pago**"
                )


                filas_acuerdos = []


                for acuerdo in acuerdos:

                    caso_acuerdo = (
                        acuerdo.get(
                            "caso"
                        )
                        or {}
                    )


                    filas_acuerdos.append(
                        {
                            "acuerdo":
                                acuerdo.get(
                                    "id_acuerdo"
                                )
                                or "",

                            "caso":
                                (
                                    caso_acuerdo.get(
                                        "rol_causa"
                                    )
                                    or "—"
                                ),

                            "fecha":
                                (
                                    ui.fecha_corta(
                                        acuerdo.get(
                                            "fecha_acuerdo"
                                        )
                                    )
                                    if acuerdo.get(
                                        "fecha_acuerdo"
                                    )
                                    else ""
                                ),

                            "monto":
                                ui.clp(
                                    acuerdo.get(
                                        "monto_acordado"
                                    )
                                    or 0
                                ),

                            "cuotas":
                                acuerdo.get(
                                    "total_cuotas"
                                )
                                or 0,

                            "estado":
                                acuerdo.get(
                                    "estado"
                                )
                                or "",
                        }
                    )


                ui.tabla(
                    filas_acuerdos,
                    {
                        "acuerdo":
                            "Acuerdo",

                        "caso":
                            "Caso",

                        "fecha":
                            "Fecha",

                        "monto":
                            "Monto acordado",

                        "cuotas":
                            "N.º cuotas",

                        "estado":
                            "Estado",
                    },
                    vacio=(
                        "Este cliente no tiene "
                        "acuerdos de pago."
                    )
                )


                st.write("")


                st.markdown(
                    "**Detalle de cuotas**"
                )


                filas_cuotas = []


                for cuota in cuotas_cliente:

                    filas_cuotas.append(
                        {
                            "acuerdo":
                                cuota.get(
                                    "id_acuerdo"
                                )
                                or "",

                            "numero":
                                cuota.get(
                                    "numero_cuota"
                                )
                                or "",

                            "vencimiento":
                                (
                                    ui.fecha_corta(
                                        cuota.get(
                                            "fecha_vencimiento"
                                        )
                                    )
                                    if cuota.get(
                                        "fecha_vencimiento"
                                    )
                                    else ""
                                ),

                            "monto":
                                ui.clp(
                                    cuota.get(
                                        "monto_cuota"
                                    )
                                    or 0
                                ),

                            "pagado":
                                ui.clp(
                                    cuota.get(
                                        "monto_pagado"
                                    )
                                    or 0
                                ),

                            "saldo":
                                ui.clp(
                                    cuota.get(
                                        "saldo_cuota"
                                    )
                                    or 0
                                ),

                            "estado":
                                cuota.get(
                                    "estado_calculado"
                                )
                                or "",
                        }
                    )


                ui.tabla(
                    filas_cuotas,
                    {
                        "acuerdo":
                            "Acuerdo",

                        "numero":
                            "Cuota",

                        "vencimiento":
                            "Vencimiento",

                        "monto":
                            "Monto",

                        "pagado":
                            "Pagado",

                        "saldo":
                            "Saldo",

                        "estado":
                            "Estado",
                    },
                    vacio=(
                        "Este cliente no tiene "
                        "cuotas registradas."
                    )
                )


            # =================================================
            # 4. PAGOS
            # =================================================

            with st.expander(
                (
                    f"4. Pagos "
                    f"({len(pagos)} movimientos)"
                ),
                expanded=True
            ):

                st.metric(
                    "Total pagado registrado",
                    ui.clp(
                        total_pagado
                    )
                )


                ui.tabla(
                    [
                        {
                            **pago,

                            "fecha_ingreso":
                                ui.fecha_corta(
                                    pago[
                                        "fecha_ingreso"
                                    ]
                                ),

                            "monto":
                                ui.clp(
                                    pago[
                                        "monto"
                                    ]
                                ),
                        }

                        for pago in pagos
                    ],
                    {
                        "fecha_ingreso":
                            "Fecha",

                        "concepto":
                            "Concepto",

                        "materia":
                            "Materia",

                        "monto":
                            "Monto",

                        "medio_pago":
                            "Medio de pago",

                        "observaciones":
                            "Observaciones",
                    },
                    vacio=(
                        "Sin pagos registrados."
                    )
                )


            # =================================================
            # 5. SEGUIMIENTO
            # =================================================

            with st.expander(
                (
                    f"5. Seguimiento "
                    f"({len(seguimientos)} registros)"
                ),
                expanded=False
            ):

                st.markdown(
                    "**Agregar registro al expediente**"
                )


                with st.form(
                    "nuevo_seg",
                    clear_on_submit=True
                ):

                    c1, c2, c3 = st.columns(
                        3
                    )


                    tipo = c1.selectbox(
                        "Tipo *",
                        TIPOS_SEGUIMIENTO,
                        format_func=lambda valor: (
                            valor
                            .replace(
                                "_",
                                " "
                            )
                            .capitalize()
                        )
                    )


                    fecha = c2.date_input(
                        "Fecha *",
                        date.today(),
                        format="DD-MM-YYYY"
                    )


                    casos_op = {
                        "(sin caso)":
                            None
                    }


                    casos_op.update(
                        {
                            caso[
                                "rol_causa"
                            ]:
                                caso[
                                    "id_caso"
                                ]

                            for caso in casos
                        }
                    )


                    caso_seleccionado = (
                        c3.selectbox(
                            "Caso",
                            list(
                                casos_op
                            )
                        )
                    )


                    detalle = st.text_area(
                        "Detalle *"
                    )


                    agregar_seg = (
                        st.form_submit_button(
                            "Agregar al expediente",
                            type="primary"
                        )
                    )


                if agregar_seg:

                    if not detalle.strip():

                        ui.errores(
                            [
                                (
                                    "Detalle",
                                    (
                                        "El detalle no puede "
                                        "quedar vacío"
                                    ),
                                )
                            ]
                        )

                    else:

                        try:

                            db.insertar(
                                "seguimiento",
                                {
                                    "id_cliente":
                                        idc,

                                    "id_caso":
                                        casos_op[
                                            caso_seleccionado
                                        ],

                                    "id_usuario":
                                        u[
                                            "id"
                                        ],

                                    "tipo":
                                        tipo,

                                    "fecha":
                                        fecha,

                                    "detalle":
                                        detalle.strip(),
                                }
                            )


                            st.success(
                                "Registro agregado."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


                st.write("")


                st.markdown(
                    "**Historial**"
                )


                ui.tabla(
                    [
                        {
                            "fecha":
                                ui.fecha_corta(
                                    seguimiento[
                                        "fecha"
                                    ]
                                ),

                            "tipo":
                                seguimiento[
                                    "tipo"
                                ].replace(
                                    "_",
                                    " "
                                ),

                            "caso":
                                (
                                    seguimiento.get(
                                        "caso"
                                    )
                                    or {}
                                ).get(
                                    "rol_causa"
                                ),

                            "detalle":
                                seguimiento[
                                    "detalle"
                                ],
                        }

                        for seguimiento
                        in seguimientos
                    ],
                    {
                        "fecha":
                            "Fecha",

                        "tipo":
                            "Tipo",

                        "caso":
                            "Caso",

                        "detalle":
                            "Detalle",
                    },
                    vacio=(
                        "Sin registros de "
                        "seguimiento aún."
                    )
                )


            # =================================================
            # 6. TAREAS
            # =================================================

            with st.expander(
                (
                    f"6. Tareas "
                    f"({len(tareas_pendientes)} pendientes)"
                ),
                expanded=False
            ):

                st.markdown(
                    "**Agregar tarea**"
                )


                with st.form(
                    "nueva_tarea",
                    clear_on_submit=True
                ):

                    c1, c2 = st.columns(
                        [3, 1]
                    )


                    descripcion_tarea = (
                        c1.text_input(
                            "Tarea *"
                        )
                    )


                    limite = c2.date_input(
                        "Fecha límite",
                        None,
                        format="DD-MM-YYYY"
                    )


                    agregar_tarea = (
                        st.form_submit_button(
                            "Agregar tarea",
                            type="primary"
                        )
                    )


                if agregar_tarea:

                    if not descripcion_tarea.strip():

                        ui.errores(
                            [
                                (
                                    "Tarea",
                                    "Describa la tarea"
                                )
                            ]
                        )

                    else:

                        try:

                            db.insertar(
                                "tarea",
                                {
                                    "id_cliente":
                                        idc,

                                    "descripcion":
                                        descripcion_tarea.strip(),

                                    "fecha_limite":
                                        limite,
                                }
                            )


                            st.success(
                                "Tarea agregada."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


                st.write("")


                if tareas:

                    editado = st.data_editor(
                        pd.DataFrame(
                            [
                                {
                                    "Hecha":
                                        (
                                            tarea[
                                                "estado"
                                            ]
                                            == "hecha"
                                        ),

                                    "Tarea":
                                        tarea[
                                            "descripcion"
                                        ],

                                    "Límite":
                                        (
                                            ui.fecha_corta(
                                                tarea[
                                                    "fecha_limite"
                                                ]
                                            )
                                            if tarea.get(
                                                "fecha_limite"
                                            )
                                            else ""
                                        ),
                                }

                                for tarea in tareas
                            ]
                        ),
                        disabled=[
                            "Tarea",
                            "Límite",
                        ],
                        hide_index=True,
                        key="ed_tareas"
                    )


                    if st.button(
                        "Guardar tareas",
                        type="primary",
                        key="guardar_tareas_cliente"
                    ):

                        try:

                            for original, hecha in zip(
                                tareas,
                                editado[
                                    "Hecha"
                                ].tolist()
                            ):

                                nuevo_estado = (
                                    "hecha"
                                    if hecha
                                    else "pendiente"
                                )


                                if (
                                    nuevo_estado
                                    != original[
                                        "estado"
                                    ]
                                ):

                                    db.actualizar(
                                        "tarea",
                                        "id_tarea",
                                        original[
                                            "id_tarea"
                                        ],
                                        {
                                            "estado":
                                                nuevo_estado
                                        }
                                    )


                            st.success(
                                "Tareas actualizadas."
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
                        "Sin tareas registradas."
                    )


# ============================================================
# REGISTRAR CLIENTE
# ============================================================

with t_nuevo:

    with st.container(
        key="card_nuevo"
    ):

        st.markdown(
            """
            <div class="card-title">
                Registrar cliente
            </div>

            <div class="card-subtitle">
                Utilice este formulario para clientes que llegan
                directamente al estudio. Los clientes que reservan
                en línea se crean automáticamente.
            </div>
            """,
            unsafe_allow_html=True
        )


        with st.form(
            "nuevo_cliente",
            clear_on_submit=True
        ):

            c1, c2 = st.columns(
                2
            )


            rut = c1.text_input(
                "RUT *",
                placeholder=(
                    "12345678-9"
                )
            )


            nombre = c2.text_input(
                "Nombre completo *"
            )


            tel = c1.text_input(
                "Teléfono *",
                placeholder=(
                    "+56 9 1234 5678"
                )
            )


            email = c2.text_input(
                "Correo *"
            )


            direccion = st.text_input(
                "Dirección (opcional)"
            )


            motivo = st.text_input(
                "Motivo inicial (opcional)"
            )


            guardar_cliente = (
                st.form_submit_button(
                    "Guardar cliente",
                    type="primary"
                )
            )


        if guardar_cliente:

            datos_nuevo = {
                "rut":
                    normalizar_rut(
                        rut
                    ),

                "nombre_completo":
                    nombre.strip(),

                "telefono":
                    tel.strip(),

                "email":
                    email.strip(),

                "direccion":
                    (
                        direccion.strip()
                        or None
                    ),

                "motivo_inicial":
                    (
                        motivo.strip()
                        or None
                    ),
            }


            errores = validar_cliente(
                datos_nuevo
            )


            if errores:

                ui.errores(
                    errores
                )

            else:

                try:

                    db.insertar(
                        "cliente",
                        datos_nuevo
                    )


                    st.success(
                        (
                            f"Cliente "
                            f"{datos_nuevo['nombre_completo']} "
                            f"registrado correctamente."
                        )
                    )


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )
