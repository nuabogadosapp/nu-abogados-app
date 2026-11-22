from datetime import date
from html import escape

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

.st-key-card_filtros_casos,
.st-key-card_detalle_caso,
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
   RESUMEN
   ========================================================= */

.case-kpi {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 18px;
}

.case-kpi-label {
    color: #667085;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.6px;
    margin-bottom: 5px;
}

.case-kpi-value {
    color: #12263F;
    font-size: 25px;
    font-weight: 800;
}


/* =========================================================
   FICHA DEL CASO
   ========================================================= */

.case-header {
    background: #F8FAFC;
    border: 1px solid #EAECF0;
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 18px;
}

.case-rol {
    color: #12263F;
    font-size: 23px;
    font-weight: 800;
    margin-bottom: 5px;
}

.case-client {
    color: #344054;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 5px;
}

.case-meta {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
}


/* =========================================================
   AVISO
   ========================================================= */

.case-note {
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

div[data-testid="stSelectbox"] > div > div,
div[data-testid="stMultiSelect"] > div > div {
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
        GESTIÓN JURÍDICA
    </div>

    <div class="page-title">
        Casos
    </div>

    <div class="page-description">
        Administra las causas y asuntos de los clientes del estudio,
        su estado y las próximas fechas importantes.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# CARGAR CASOS
# ============================================================
casos = db.leer(
    "caso",
    "*,cliente(nombre_completo,rut)",
    orden="fecha_inicio",
    desc=True
)


# ============================================================
# CARGAR EVENTOS
# ============================================================
eventos = db.leer(
    "evento_legal",
    "id_caso,tipo_evento,fecha,hora,estado",
    orden="fecha"
)


# ============================================================
# PRÓXIMO EVENTO POR CASO
# ============================================================
proximo_evento = {}


for evento in eventos:

    id_caso_evento = evento.get(
        "id_caso"
    )

    if not id_caso_evento:
        continue


    if evento.get(
        "estado"
    ) != "pendiente":
        continue


    fecha_evento = ui.a_date(
        evento["fecha"]
    )


    if fecha_evento < hoy:
        continue


    if id_caso_evento not in proximo_evento:

        proximo_evento[
            id_caso_evento
        ] = evento

    else:

        fecha_actual = ui.a_date(
            proximo_evento[
                id_caso_evento
            ][
                "fecha"
            ]
        )


        if fecha_evento < fecha_actual:

            proximo_evento[
                id_caso_evento
            ] = evento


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
# LISTADO DE CASOS
# ============================================================
with t_lista:

    # ========================================================
    # RESUMEN
    # ========================================================
    total = len(
        casos
    )


    activos = len(
        [
            caso
            for caso in casos
            if caso.get(
                "estado"
            ) == "activo"
        ]
    )


    suspendidos = len(
        [
            caso
            for caso in casos
            if caso.get(
                "estado"
            ) == "suspendido"
        ]
    )


    cerrados = len(
        [
            caso
            for caso in casos
            if caso.get(
                "estado"
            ) == "cerrado"
        ]
    )


    k1, k2, k3, k4 = st.columns(
        4
    )


    with k1:

        st.markdown(
            (
                '<div class="case-kpi">'
                '<div class="case-kpi-label">'
                'TOTAL DE CASOS'
                '</div>'
                f'<div class="case-kpi-value">{total}</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    with k2:

        st.markdown(
            (
                '<div class="case-kpi">'
                '<div class="case-kpi-label">'
                'ACTIVOS'
                '</div>'
                f'<div class="case-kpi-value">{activos}</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    with k3:

        st.markdown(
            (
                '<div class="case-kpi">'
                '<div class="case-kpi-label">'
                'SUSPENDIDOS'
                '</div>'
                f'<div class="case-kpi-value">{suspendidos}</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    with k4:

        st.markdown(
            (
                '<div class="case-kpi">'
                '<div class="case-kpi-label">'
                'CERRADOS'
                '</div>'
                f'<div class="case-kpi-value">{cerrados}</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    # ========================================================
    # FILTROS
    # ========================================================
    with st.container(
        key="card_filtros_casos"
    ):

        st.markdown(
            """
            <div class="card-title">
                Buscar casos
            </div>

            <div class="card-subtitle">
                Busca por ROL, nombre del cliente o tribunal.
            </div>
            """,
            unsafe_allow_html=True
        )


        c1, c2, c3 = st.columns(
            [2, 1, 1]
        )


        buscar = c1.text_input(
            "Buscar",
            placeholder="ROL, cliente o tribunal"
        )


        # ====================================================
        # ESTADO:
        # Todos por defecto para que los casos no desaparezcan
        # al cambiar su estado.
        # ====================================================
        estado_filtro = c2.selectbox(
            "Estado",
            ["Todos"] + list(
                ESTADOS_CASO
            ),
            index=0,
            key="filtro_estado_casos"
        )


        materia_filtro = c3.selectbox(
            "Materia",
            ["Todas"] + list(
                MATERIAS
            ),
            index=0,
            key="filtro_materia_casos"
        )


        # ====================================================
        # APLICAR FILTROS
        # ====================================================
        vis = []


        for caso in casos:

            # -----------------------------------------------
            # ESTADO
            # -----------------------------------------------
            if estado_filtro != "Todos":

                if caso.get(
                    "estado"
                ) != estado_filtro:

                    continue


            # -----------------------------------------------
            # MATERIA
            # -----------------------------------------------
            if materia_filtro != "Todas":

                if caso.get(
                    "materia"
                ) != materia_filtro:

                    continue


            # -----------------------------------------------
            # BÚSQUEDA
            # -----------------------------------------------
            if buscar:

                texto = (
                    buscar
                    .strip()
                    .lower()
                )


                rol = str(
                    caso.get(
                        "rol_causa",
                        ""
                    )
                ).lower()


                cliente = str(
                    (
                        caso.get(
                            "cliente"
                        )
                        or {}
                    ).get(
                        "nombre_completo",
                        ""
                    )
                ).lower()


                tribunal = str(
                    caso.get(
                        "tribunal",
                        ""
                    )
                    or ""
                ).lower()


                if not (
                    texto in rol
                    or texto in cliente
                    or texto in tribunal
                ):

                    continue


            vis.append(
                caso
            )


        # ====================================================
        # CONTADOR
        # ====================================================
        if buscar:

            st.caption(
                (
                    f"{len(vis)} caso"
                    f"{'s' if len(vis) != 1 else ''} "
                    f"encontrado"
                    f"{'s' if len(vis) != 1 else ''} "
                    f"para «{buscar}»"
                )
            )


        # ====================================================
        # TABLA
        # ====================================================
        filas = []


        for caso in vis:

            evento = proximo_evento.get(
                caso["id_caso"]
            )


            if evento:

                proxima = (
                    f"{ui.fecha_corta(evento['fecha'])}"
                    f" · "
                    f"{evento['tipo_evento'].replace('_', ' ').capitalize()}"
                )

            else:

                proxima = "—"


            filas.append(
                {
                    "rol": (
                        caso[
                            "rol_causa"
                        ]
                    ),

                    "cliente": (
                        (
                            caso.get(
                                "cliente"
                            )
                            or {}
                        ).get(
                            "nombre_completo",
                            ""
                        )
                    ),

                    "materia": (
                        caso.get(
                            "materia"
                        )
                    ),

                    "tribunal": (
                        caso.get(
                            "tribunal"
                        )
                        or "Por confirmar"
                    ),

                    "inicio": (
                        ui.fecha_corta(
                            caso[
                                "fecha_inicio"
                            ]
                        )
                    ),

                    "estado": (
                        caso.get(
                            "estado"
                        )
                    ),

                    "proxima": (
                        proxima
                    ),
                }
            )


        if vis:

            ui.tabla(
                filas,
                {
                    "rol": "ROL",
                    "cliente": "Cliente",
                    "materia": "Materia",
                    "tribunal": "Tribunal",
                    "inicio": "Inicio",
                    "estado": "Estado",
                    "proxima": "Próxima fecha",
                },
                vacio="No hay casos con esos filtros."
            )

        else:

            # =================================================
            # CORREGIDO:
            # HTML completo en una sola cadena para evitar
            # que Streamlit lo muestre como texto.
            # =================================================
            st.markdown(
                (
                    '<div class="no-results">'
                    '<div class="no-results-title">'
                    'No se encontraron casos'
                    '</div>'
                    '<div class="no-results-text">'
                    'Cambie los filtros o busque por ROL, cliente o tribunal.'
                    '</div>'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


    # ========================================================
    # FICHA DEL CASO
    # ========================================================
    if vis:

        etiquetas = {
            (
                f"{caso['rol_causa']} · "
                f"{caso['cliente']['nombre_completo']}"
            ): caso

            for caso in vis
        }


        elegido = st.selectbox(
            "Abrir ficha de",
            list(
                etiquetas
            ),
            key="abrir_ficha_caso"
        )


        caso = etiquetas[
            elegido
        ]


        id_caso = caso[
            "id_caso"
        ]


        # ====================================================
        # DETALLE
        # ====================================================
        with st.container(
            key="card_detalle_caso"
        ):

            cliente_nombre = escape(
                str(
                    caso[
                        "cliente"
                    ][
                        "nombre_completo"
                    ]
                )
            )


            cliente_rut = escape(
                str(
                    caso[
                        "cliente"
                    ][
                        "rut"
                    ]
                )
            )


            rol_seguro = escape(
                str(
                    caso[
                        "rol_causa"
                    ]
                )
            )


            materia_segura = escape(
                str(
                    caso.get(
                        "materia"
                    )
                    or ""
                )
            )


            tribunal_seguro = escape(
                str(
                    caso.get(
                        "tribunal"
                    )
                    or "Por confirmar"
                )
            )


            estado_seguro = escape(
                str(
                    caso.get(
                        "estado"
                    )
                    or ""
                )
            )


            st.markdown(
                (
                    '<div class="case-header">'

                    '<div class="case-rol">'
                    f'{rol_seguro}'
                    '</div>'

                    '<div class="case-client">'
                    f'{cliente_nombre}'
                    '</div>'

                    '<div class="case-meta">'
                    f'RUT: {cliente_rut}'
                    f' · Materia: {materia_segura}'
                    f' · Tribunal: {tribunal_seguro}'
                    f' · Estado: {estado_seguro}'
                    '</div>'

                    '</div>'
                ),
                unsafe_allow_html=True
            )


            d1, d2, d3 = st.columns(
                3
            )


            d1.metric(
                "Fecha de inicio",
                ui.fecha_corta(
                    caso[
                        "fecha_inicio"
                    ]
                )
            )


            d2.metric(
                "Estado",
                str(
                    caso.get(
                        "estado"
                    )
                    or ""
                ).capitalize()
            )


            evento = proximo_evento.get(
                id_caso
            )


            if evento:

                proxima_fecha = ui.fecha_corta(
                    evento[
                        "fecha"
                    ]
                )


                tipo_proximo = (
                    evento[
                        "tipo_evento"
                    ]
                    .replace(
                        "_",
                        " "
                    )
                    .capitalize()
                )


                d3.metric(
                    "Próxima fecha",
                    proxima_fecha,
                    tipo_proximo
                )

            else:

                d3.metric(
                    "Próxima fecha",
                    "Sin eventos"
                )


            if caso.get(
                "descripcion"
            ):

                st.markdown(
                    "**Descripción**"
                )

                st.write(
                    caso[
                        "descripcion"
                    ]
                )


            st.markdown(
                (
                    '<div class="case-note">'
                    'Las audiencias, plazos y fechas importantes '
                    'asociados a este caso se administran desde '
                    '«Audiencias y fechas».'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


        # ====================================================
        # ACTUALIZAR ESTADO
        # ====================================================
        with st.container(
            key="card_estado_caso"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Actualizar estado del caso
                </div>

                <div class="card-subtitle">
                    Cambia la situación actual de la causa.
                </div>
                """,
                unsafe_allow_html=True
            )


            with st.form(
                "estado_caso"
            ):

                estado_actual = (
                    caso.get(
                        "estado"
                    )
                )


                if estado_actual in ESTADOS_CASO:

                    indice_estado = (
                        ESTADOS_CASO.index(
                            estado_actual
                        )
                    )

                else:

                    indice_estado = 0


                nuevo = st.selectbox(
                    "Nuevo estado",
                    ESTADOS_CASO,
                    index=indice_estado
                )


                cambiar_estado = (
                    st.form_submit_button(
                        "Guardar estado",
                        type="primary"
                    )
                )


            if cambiar_estado:

                try:

                    db.actualizar(
                        "caso",
                        "id_caso",
                        id_caso,
                        {
                            "estado": nuevo
                        }
                    )


                    st.success(
                        "Estado del caso actualizado."
                    )


                    st.rerun()

                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )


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
                Asocia una nueva causa o asunto jurídico
                a la ficha de un cliente.
            </div>
            """,
            unsafe_allow_html=True
        )


        clientes = ui.opciones_clientes()


        if not clientes:

            st.info(
                "Primero debe registrar un cliente "
                "en «Clientes y expedientes»."
            )

        else:

            with st.form(
                "nuevo_caso",
                clear_on_submit=True
            ):

                cliente = st.selectbox(
                    "Cliente *",
                    list(
                        clientes
                    ),
                    index=None,
                    placeholder="Seleccione un cliente"
                )


                c1, c2 = st.columns(
                    2
                )


                rol = c1.text_input(
                    "ROL de la causa *",
                    placeholder="C-1234-2026"
                )


                materia = c2.selectbox(
                    "Materia *",
                    MATERIAS,
                    index=None,
                    placeholder="Seleccione"
                )


                tribunal = c1.text_input(
                    "Tribunal",
                    placeholder="Ej.: Juzgado de Familia"
                )


                inicio = c2.date_input(
                    "Fecha de inicio *",
                    date.today(),
                    format="DD-MM-YYYY"
                )


                # =================================================
                # ESTADO INICIAL
                # =================================================
                estado_inicial = st.selectbox(
                    "Estado *",
                    ESTADOS_CASO,
                    index=(
                        ESTADOS_CASO.index(
                            "activo"
                        )
                        if "activo" in ESTADOS_CASO
                        else 0
                    )
                )


                desc = st.text_area(
                    "Descripción",
                    placeholder=(
                        "Antecedentes generales "
                        "o información relevante del caso..."
                    )
                )


                crear = st.form_submit_button(
                    "Crear caso",
                    type="primary"
                )


            if crear:

                d = {
                    "id_cliente": (
                        clientes.get(
                            cliente
                        )
                    ),

                    "rol_causa": (
                        rol.strip().upper()
                    ),

                    "materia": (
                        materia
                    ),

                    "tribunal": (
                        tribunal.strip()
                        or None
                    ),

                    "fecha_inicio": (
                        inicio
                    ),

                    "estado": (
                        estado_inicial
                    ),

                    "descripcion": (
                        desc.strip()
                        or None
                    ),
                }


                roles_existentes = {
                    str(
                        caso[
                            "rol_causa"
                        ]
                    ).upper()

                    for caso in casos
                }


                errs = validar_caso(
                    d,
                    roles_existentes
                )


                if errs:

                    ui.errores(
                        errs
                    )

                else:

                    try:

                        db.insertar(
                            "caso",
                            d
                        )


                        st.success(
                            (
                                f"Caso "
                                f"{d['rol_causa']} "
                                f"creado correctamente."
                            )
                        )


                        st.rerun()

                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )
