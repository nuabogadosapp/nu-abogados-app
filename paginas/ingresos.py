"""Carga y gestión de ingresos:
planilla → vista previa → validación → acuerdos/cuotas → guardar ingresos.
"""

from datetime import date
from io import BytesIO

import pandas as pd
import streamlit as st

from lib import db, ui
from lib.validaciones import (
    COLUMNAS_PLANILLA,
    CONCEPTOS,
    MATERIAS,
    MEDIOS_PAGO,
    TIPOS_GESTION,
    validar_planilla,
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

.st-key-card_carga_ingresos,
.st-key-card_preview_ingresos,
.st-key-card_errores_ingresos,
.st-key-card_manual_ingresos,
.st-key-card_historial_ingresos {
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
    margin-bottom: 4px;
}

.card-subtitle {
    color: #98A2B3;
    font-size: 12px;
    line-height: 1.5;
    margin-bottom: 17px;
}


/* =========================================================
   KPI
   ========================================================= */

.ingreso-kpi {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 18px;
}

.ingreso-kpi-label {
    color: #667085;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .5px;
    margin-bottom: 5px;
}

.ingreso-kpi-value {
    color: #12263F;
    font-size: 24px;
    font-weight: 800;
}

.ingreso-kpi-error {
    color: #B42318;
}


/* =========================================================
   AVISOS
   ========================================================= */

.info-note {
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

.sensitive-note {
    background: #FFF9ED;
    border: 1px solid #F2D59C;
    border-radius: 12px;
    padding: 13px 15px;
    color: #694F20;
    font-size: 13px;
    line-height: 1.6;
    margin-bottom: 18px;
}

.success-box {
    background: #ECFDF3;
    border: 1px solid #ABEFC6;
    border-left: 4px solid #17B26A;
    border-radius: 12px;
    padding: 14px 16px;
    color: #067647;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.6;
    margin-top: 14px;
    margin-bottom: 15px;
}


/* =========================================================
   FORMULARIOS
   ========================================================= */

div[data-testid="stForm"] {
    border: none;
    padding: 0;
}

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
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
}

div[data-testid="stButton"] button {
    border-radius: 10px !important;
}

div[data-testid="stDownloadButton"] button {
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
        FINANZAS
    </div>

    <div class="page-title">
        Ingresos
    </div>

    <div class="page-description">
        Registra los pagos del estudio mediante carga de planilla
        o ingreso manual y consulta el historial de movimientos.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# FUNCIONES
# ============================================================

def leer_planilla(
    archivo
) -> tuple[list[dict] | None, str | None]:
    """
    Lee la hoja ingresos del Excel descargado desde Google Sheets.
    """

    try:

        libro = pd.ExcelFile(
            archivo,
            engine="openpyxl"
        )

    except Exception:

        return (
            None,
            (
                "No se pudo abrir el archivo. "
                "Debe ser un Excel (.xlsx) descargado "
                "de la planilla de ingresos."
            ),
        )


    hoja = (
        "ingresos"
        if "ingresos" in libro.sheet_names
        else libro.sheet_names[0]
    )


    datos = libro.parse(
        hoja
    )


    # --------------------------------------------------------
    # NORMALIZAR ENCABEZADOS
    #
    # Fecha Ingreso    -> fecha_ingreso
    # Rut cliente      -> rut_cliente
    # Tipo gestion     -> tipo_gestion
    # Monto acordado   -> monto_acordado
    # --------------------------------------------------------

    datos.columns = [
        str(c)
        .strip()
        .lower()
        .replace(" ", "_")
        for c in datos.columns
    ]


    faltan = [
        c
        for c in COLUMNAS_PLANILLA
        if c not in datos.columns
    ]


    if faltan:

        return (
            None,
            (
                f"A la hoja «{hoja}» le faltan columnas: "
                f"{', '.join(faltan)}."
            )
        )


    # --------------------------------------------------------
    # CONSERVAR LAS 16 COLUMNAS DE LA PLANILLA ACTUAL
    # --------------------------------------------------------

    datos = datos[
        COLUMNAS_PLANILLA
    ].astype(object)


    datos = datos.where(
        pd.notna(datos),
        None
    )


    return (
        datos.to_dict(
            "records"
        ),
        None
    )


def a_excel(
    hojas: dict[str, pd.DataFrame]
) -> bytes:

    buf = BytesIO()


    with pd.ExcelWriter(
        buf,
        engine="openpyxl"
    ) as writer:

        for nombre, dataframe in hojas.items():

            dataframe.to_excel(
                writer,
                sheet_name=nombre,
                index=False
            )


    return buf.getvalue()


def datos_ingreso_bd(
    fila: dict,
    *,
    id_cuota=None,
    origen=None
) -> dict:
    """
    Devuelve exclusivamente las columnas reales
    de public.ingreso.

    Los campos internos que comienzan con _
    nunca se envían a Supabase.
    """

    return {
        "id_cliente":
            fila.get(
                "id_cliente"
            ),

        "id_caso":
            fila.get(
                "id_caso"
            ),

        "id_cuota":
            (
                id_cuota
                if id_cuota is not None
                else fila.get(
                    "id_cuota"
                )
            ),

        "fecha_ingreso":
            fila.get(
                "fecha_ingreso"
            ),

        "concepto":
            fila.get(
                "concepto"
            ),

        "monto":
            fila.get(
                "monto"
            ),

        "origen":
            (
                origen
                or fila.get(
                    "origen"
                )
                or "google_sheets"
            ),

        "medio_pago":
            fila.get(
                "medio_pago"
            ),

        "observaciones":
            fila.get(
                "observaciones"
            ),

        "tipo_gestion":
            fila.get(
                "tipo_gestion"
            ),

        "materia":
            fila.get(
                "materia"
            ),
    }


def preparar_ingresos_planilla(
    validas: list[dict]
) -> tuple[list[dict], list[str], int]:
    """
    Prepara las filas para guardar.

    Si encuentra un acuerdo nuevo:
    1. crea acuerdo_pago;
    2. crea todas las cuotas;
    3. recupera el id_cuota correspondiente;
    4. prepara el ingreso.

    Devuelve:
    - ingresos listos para INSERT
    - ids de cuotas afectadas
    - cantidad de acuerdos nuevos creados
    """

    ingresos_bd = []
    ids_cuota = []

    acuerdos_creados = set()


    for fila in validas:

        id_cuota = fila.get(
            "id_cuota"
        )


        # ====================================================
        # ACUERDO NUEVO
        # ====================================================

        if fila.get(
            "_nuevo_acuerdo"
        ):

            resultado = (
                db.crear_acuerdo_desde_planilla(
                    id_acuerdo=fila[
                        "_id_acuerdo"
                    ],

                    id_cliente=fila[
                        "id_cliente"
                    ],

                    id_caso=fila.get(
                        "id_caso"
                    ),

                    monto_acordado=fila[
                        "_monto_acordado"
                    ],

                    total_cuotas=fila[
                        "_total_cuotas"
                    ],

                    monto_cuota=fila[
                        "_monto_cuota"
                    ],

                    primer_vencimiento=fila[
                        "_primer_vencimiento"
                    ],

                    numero_cuota=fila[
                        "_numero_cuota"
                    ],

                    observaciones=fila.get(
                        "observaciones"
                    ),
                )
            )


            id_cuota = (
                resultado[
                    "id_cuota"
                ]
            )


            if (
                resultado.get(
                    "cuotas_creadas",
                    0
                )
                > 0
            ):

                acuerdos_creados.add(
                    resultado[
                        "id_acuerdo"
                    ]
                )


        # ====================================================
        # ACUERDO EXISTENTE
        # ====================================================

        elif (
            fila.get(
                "_id_acuerdo"
            )
            and fila.get(
                "_numero_cuota"
            )
            and not id_cuota
        ):

            cuota = db.obtener_cuota(
                fila[
                    "_id_acuerdo"
                ],
                fila[
                    "_numero_cuota"
                ]
            )


            if not cuota:

                raise RuntimeError(
                    (
                        "No se encontró la cuota "
                        f"{fila['_numero_cuota']} "
                        "del acuerdo "
                        f"{fila['_id_acuerdo']}."
                    )
                )


            id_cuota = (
                cuota[
                    "id_cuota"
                ]
            )


        # ====================================================
        # PREPARAR INGRESO REAL
        # ====================================================

        ingreso = datos_ingreso_bd(
            fila,
            id_cuota=id_cuota,
            origen="google_sheets"
        )


        ingresos_bd.append(
            ingreso
        )


        if id_cuota:

            ids_cuota.append(
                id_cuota
            )


    return (
        ingresos_bd,
        ids_cuota,
        len(
            acuerdos_creados
        )
    )


# ============================================================
# PESTAÑAS
# ============================================================

t_carga, t_manual, t_hist = st.tabs(
    [
        "Cargar planilla",
        "Registro manual",
        "Historial",
    ]
)


# ============================================================
# CARGA DE PLANILLA
# ============================================================

with t_carga:

    with st.container(
        key="card_carga_ingresos"
    ):

        st.markdown(
            """
            <div class="card-title">
                Sincronizar planilla de ingresos
            </div>

            <div class="card-subtitle">
                Cada fila es revisada antes de incorporarse
                a la base de datos.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="sensitive-note">'
                '<b>Información financiera sensible.</b> '
                'Nada se guarda automáticamente. '
                'Primero se revisan y validan todas las filas '
                'y luego debes confirmar la incorporación.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="info-note">'
                'Descarga la hoja «ingresos» como archivo Excel '
                '(.xlsx) y súbela aquí. '
                'Si la planilla contiene un acuerdo nuevo con '
                'todos sus datos, el sistema creará automáticamente '
                'el acuerdo y sus cuotas al confirmar la carga.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        # ====================================================
        # DESCARGAR PLANTILLA
        # ====================================================

        try:

            with open(
                "plantilla/plantilla_ingresos.xlsx",
                "rb"
            ) as f:

                plantilla = f.read()


            st.download_button(
                "Descargar plantilla vacía",
                plantilla,
                "plantilla_ingresos.xlsx",
                icon=":material/download:"
            )

        except FileNotFoundError:

            st.warning(
                (
                    "No se encontró la plantilla de ingresos "
                    "en la carpeta «plantilla»."
                )
            )


        # ====================================================
        # ARCHIVO
        # ====================================================

        archivo = st.file_uploader(
            "Planilla de ingresos (.xlsx)",
            type=[
                "xlsx"
            ],
            help=(
                "La planilla actual utiliza 16 columnas, "
                "incluidos los datos opcionales para crear "
                "un acuerdo de pago nuevo."
            )
        )


    # ========================================================
    # PROCESAR ARCHIVO
    # ========================================================

    if archivo is not None:

        # v3 fuerza una nueva validación aunque el usuario
        # vuelva a subir el mismo archivo luego de actualizar
        # el código.

        clave = (
            f"v3-{archivo.name}-{archivo.size}"
        )


        if (
            st.session_state.get(
                "carga_clave"
            )
            != clave
        ):

            filas, problema = (
                leer_planilla(
                    archivo
                )
            )


            st.session_state.carga_clave = (
                clave
            )


            st.session_state.carga_guardada = (
                False
            )


            if problema:

                st.session_state.carga = {
                    "problema":
                        problema
                }

            else:

                # ============================================
                # REFERENCIAS REALES DESDE SUPABASE
                # ============================================

                ref = (
                    db.referencias_planilla()
                )


                # Refuerzo: clientes directamente desde
                # public.cliente como fuente de verdad.

                clientes_supabase = db.leer(
                    "cliente",
                    "id_cliente,rut,nombre_completo"
                )


                ref["clientes"] = {

                    str(c["rut"])
                    .strip()
                    .upper():
                        c["id_cliente"]

                    for c in clientes_supabase

                    if (
                        c.get(
                            "rut"
                        )
                        and c.get(
                            "id_cliente"
                        )
                    )
                }


                ref["nombres"] = {

                    c["id_cliente"]:
                        c.get(
                            "nombre_completo",
                            ""
                        )

                    for c in clientes_supabase

                    if c.get(
                        "id_cliente"
                    )
                }


                validas, errores, resumen = (
                    validar_planilla(
                        filas,
                        ref,
                        hoy
                    )
                )


                for fila in resumen:

                    fila[
                        "cliente"
                    ] = (
                        ref[
                            "nombres"
                        ].get(
                            ref[
                                "clientes"
                            ].get(
                                fila[
                                    "rut_cliente"
                                ]
                            ),
                            ""
                        )
                    )


                st.session_state.carga = {
                    "validas":
                        validas,

                    "errores":
                        errores,

                    "resumen":
                        resumen,
                }


        carga = st.session_state.get(
            "carga",
            {}
        )


        # ====================================================
        # PROBLEMA ARCHIVO
        # ====================================================

        if "problema" in carga:

            st.error(
                carga[
                    "problema"
                ]
            )


        # ====================================================
        # PLANILLA VACÍA
        # ====================================================

        elif not carga.get(
            "resumen"
        ):

            st.warning(
                "La planilla no tiene filas con datos."
            )


        else:

            validas = carga[
                "validas"
            ]

            errores = carga[
                "errores"
            ]

            resumen = carga[
                "resumen"
            ]


            total_errores = (
                len(
                    resumen
                )
                - len(
                    validas
                )
            )


            monto_valido = sum(
                v[
                    "monto"
                ]
                for v in validas
            )


            nuevos_acuerdos = len(
                {
                    v.get(
                        "_id_acuerdo"
                    )

                    for v in validas

                    if v.get(
                        "_nuevo_acuerdo"
                    )
                }
            )


            # =================================================
            # KPIs
            # =================================================

            c1, c2, c3, c4 = (
                st.columns(
                    4
                )
            )


            with c1:

                st.markdown(
                    (
                        '<div class="ingreso-kpi">'
                        '<div class="ingreso-kpi-label">'
                        'FILAS LEÍDAS'
                        '</div>'
                        '<div class="ingreso-kpi-value">'
                        f'{len(resumen)}'
                        '</div>'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


            with c2:

                st.markdown(
                    (
                        '<div class="ingreso-kpi">'
                        '<div class="ingreso-kpi-label">'
                        'VÁLIDAS'
                        '</div>'
                        '<div class="ingreso-kpi-value">'
                        f'{len(validas)}'
                        '</div>'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


            with c3:

                clase_error = (
                    "ingreso-kpi-value "
                    "ingreso-kpi-error"
                    if total_errores
                    else "ingreso-kpi-value"
                )


                st.markdown(
                    (
                        '<div class="ingreso-kpi">'
                        '<div class="ingreso-kpi-label">'
                        'CON ERROR'
                        '</div>'
                        f'<div class="{clase_error}">'
                        f'{total_errores}'
                        '</div>'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


            with c4:

                st.markdown(
                    (
                        '<div class="ingreso-kpi">'
                        '<div class="ingreso-kpi-label">'
                        'MONTO VÁLIDO'
                        '</div>'
                        '<div class="ingreso-kpi-value">'
                        f'{ui.clp(monto_valido)}'
                        '</div>'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


            if nuevos_acuerdos:

                st.info(
                    (
                        f"La carga contiene "
                        f"{nuevos_acuerdos} acuerdo"
                        f"{'s' if nuevos_acuerdos != 1 else ''} "
                        "nuevo"
                        f"{'s' if nuevos_acuerdos != 1 else ''}. "
                        "Se crearán automáticamente junto con "
                        "sus cuotas al confirmar."
                    )
                )


            # =================================================
            # VISTA PREVIA
            # =================================================

            with st.container(
                key="card_preview_ingresos"
            ):

                st.markdown(
                    """
                    <div class="card-title">
                        Vista previa
                    </div>

                    <div class="card-subtitle">
                        Revisa el resultado antes de guardar.
                        Las filas con error no serán incorporadas.
                    </div>
                    """,
                    unsafe_allow_html=True
                )


                vista = pd.DataFrame(
                    resumen
                )


                vista[
                    "fecha_ingreso"
                ] = vista[
                    "fecha_ingreso"
                ].map(
                    ui.fecha_corta
                )


                vista[
                    "monto"
                ] = vista[
                    "monto"
                ].map(
                    lambda monto: (
                        ui.clp(
                            monto
                        )
                        if monto
                        else ""
                    )
                )


                st.dataframe(
                    vista[
                        [
                            "fila",
                            "fecha_ingreso",
                            "rut_cliente",
                            "cliente",
                            "monto",
                            "estado",
                            "detalle",
                        ]
                    ].rename(
                        columns={
                            "fila":
                                "Fila",

                            "fecha_ingreso":
                                "Fecha",

                            "rut_cliente":
                                "RUT",

                            "cliente":
                                "Cliente",

                            "monto":
                                "Monto",

                            "estado":
                                "Resultado",

                            "detalle":
                                "Detalle",
                        }
                    ),
                    hide_index=True,
                    width="stretch"
                )


            # =================================================
            # ERRORES
            # =================================================

            if errores:

                with st.container(
                    key="card_errores_ingresos"
                ):

                    st.markdown(
                        """
                        <div class="card-title">
                            Reporte de errores
                        </div>

                        <div class="card-subtitle">
                            Estas filas no serán guardadas.
                            Corrígelas en la planilla y vuelve a cargarla.
                        </div>
                        """,
                        unsafe_allow_html=True
                    )


                    rep = pd.DataFrame(
                        errores
                    ).rename(
                        columns={
                            "fila":
                                "Fila",

                            "columna":
                                "Columna",

                            "valor":
                                "Valor",

                            "mensaje":
                                "Mensaje",
                        }
                    )


                    st.dataframe(
                        rep,
                        hide_index=True,
                        width="stretch"
                    )


                    st.download_button(
                        "Descargar reporte de errores",
                        a_excel(
                            {
                                "errores":
                                    rep
                            }
                        ),
                        (
                            "reporte_errores_"
                            f"{hoy.isoformat()}.xlsx"
                        ),
                        icon=":material/download:"
                    )


                    st.caption(
                        (
                            "Al volver a cargar la planilla, "
                            "las filas ya incorporadas se detectan "
                            "como duplicadas para evitar registros "
                            "repetidos."
                        )
                    )


            # =================================================
            # CONFIRMACIÓN
            # =================================================

            if st.session_state.get(
                "carga_guardada",
                False
            ):

                st.markdown(
                    (
                        '<div class="success-box">'
                        f'{len(validas)} ingresos fueron '
                        'incorporados correctamente. '
                        f'{total_errores} fila'
                        f'{"s" if total_errores != 1 else ""} '
                        'quedaron fuera por errores.'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


            elif validas:

                if st.button(
                    (
                        f"Incorporar "
                        f"{len(validas)} filas válidas"
                    ),
                    type="primary",
                    icon=":material/check_circle:"
                ):

                    try:

                        # =====================================
                        # 1. CREAR ACUERDOS/CUOTAS NUEVOS
                        # 2. OBTENER ID_CUOTA
                        # 3. LIMPIAR CAMPOS INTERNOS
                        # =====================================

                        (
                            ingresos_bd,
                            ids_cuota,
                            acuerdos_creados,
                        ) = preparar_ingresos_planilla(
                            validas
                        )


                        # =====================================
                        # GUARDAR INGRESOS
                        # =====================================

                        db.insertar(
                            "ingreso",
                            ingresos_bd
                        )


                        # =====================================
                        # ACTUALIZAR ESTADOS DE CUOTAS
                        # =====================================

                        db.sincronizar_estado_cuotas(
                            ids_cuota
                        )


                    except Exception as e:

                        st.error(
                            (
                                db.mensaje_error(
                                    e
                                )
                                + " La carga no pudo completarse."
                            )
                        )


                    else:

                        st.session_state.carga_guardada = (
                            True
                        )


                        mensaje = (
                            f"Se guardaron "
                            f"{len(validas)} ingresos "
                            f"por {ui.clp(monto_valido)}."
                        )


                        if acuerdos_creados:

                            mensaje += (
                                f" Se crearon "
                                f"{acuerdos_creados} acuerdo"
                                f"{'s' if acuerdos_creados != 1 else ''} "
                                "de pago con sus cuotas."
                            )


                        if errores:

                            mensaje += (
                                f" {total_errores} fila"
                                f"{'s' if total_errores != 1 else ''} "
                                "quedaron fuera por errores."
                            )


                        st.success(
                            mensaje
                        )


                        st.rerun()


            else:

                st.warning(
                    "No hay filas válidas para guardar."
                )


# ============================================================
# REGISTRO MANUAL
# ============================================================

with t_manual:

    with st.container(
        key="card_manual_ingresos"
    ):

        st.markdown(
            """
            <div class="card-title">
                Registrar ingreso manual
            </div>

            <div class="card-subtitle">
                Para pagos individuales que no requieren
                utilizar una planilla.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="info-note">'
                'El registro manual utiliza las mismas reglas '
                'de validación que la carga de Excel. '
                'Para crear un acuerdo nuevo utiliza la planilla '
                'de ingresos.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        ref = (
            db.referencias_planilla()
        )


        ruts = {

            (
                f"{ref['nombres'][id_cliente]} · {rut}"
            ):
                rut

            for rut, id_cliente
            in ref[
                "clientes"
            ].items()
        }


        with st.form(
            "ingreso_manual",
            clear_on_submit=True
        ):

            cliente = st.selectbox(
                "Cliente *",
                sorted(
                    ruts
                ),
                index=None,
                placeholder="Seleccione un cliente"
            )


            c1, c2, c3 = (
                st.columns(
                    3
                )
            )


            fecha = c1.date_input(
                "Fecha *",
                hoy,
                max_value=hoy,
                format="DD-MM-YYYY"
            )


            monto = c2.number_input(
                "Monto *",
                min_value=1,
                step=1000,
                value=None,
                placeholder="100000"
            )


            medio = c3.selectbox(
                "Medio de pago *",
                MEDIOS_PAGO,
                index=None,
                placeholder="Seleccione"
            )


            materia = c1.selectbox(
                "Materia *",
                MATERIAS,
                index=None,
                placeholder="Seleccione"
            )


            gestion = c2.selectbox(
                "Tipo de gestión *",
                TIPOS_GESTION,
                index=None,
                placeholder="Seleccione"
            )


            concepto = c3.selectbox(
                "Concepto *",
                CONCEPTOS,
                index=None,
                placeholder="Seleccione"
            )


            rol = c1.text_input(
                "Rol de la causa",
                placeholder="Opcional"
            )


            acuerdo = c2.text_input(
                "Acuerdo de pago",
                placeholder="Opcional · AC_001"
            )


            ncuota = c3.number_input(
                "N° de cuota",
                min_value=1,
                step=1,
                value=None,
                placeholder="Opcional"
            )


            obs = st.text_input(
                "Observaciones",
                placeholder="Información adicional"
            )


            guardar_manual = (
                st.form_submit_button(
                    "Guardar ingreso",
                    type="primary"
                )
            )


        if guardar_manual:

            fila = {
                "fecha_ingreso":
                    fecha,

                "rut_cliente":
                    ruts.get(
                        cliente
                    ),

                "materia":
                    materia,

                "tipo_gestion":
                    gestion,

                "tribunal":
                    None,

                "rol_causa":
                    rol,

                "concepto":
                    concepto,

                "monto":
                    monto,

                "id_acuerdo":
                    acuerdo,

                "numero_cuota":
                    ncuota,

                "medio_pago":
                    medio,

                "observaciones":
                    obs,

                # Campos para acuerdo nuevo.
                # En registro manual se dejan vacíos.
                "monto_acordado":
                    None,

                "total_cuotas":
                    None,

                "monto_cuota":
                    None,

                "primer_vencimiento":
                    None,
            }


            validas, errores, _ = (
                validar_planilla(
                    [
                        fila
                    ],
                    ref,
                    hoy
                )
            )


            if errores:

                ui.errores(
                    [
                        (
                            e[
                                "columna"
                            ],
                            e[
                                "mensaje"
                            ]
                        )

                        for e in errores
                    ]
                )


            else:

                try:

                    datos = datos_ingreso_bd(
                        validas[
                            0
                        ],
                        origen="manual"
                    )


                    db.insertar(
                        "ingreso",
                        [
                            datos
                        ]
                    )


                    if datos.get(
                        "id_cuota"
                    ):

                        db.sincronizar_estado_cuotas(
                            [
                                datos[
                                    "id_cuota"
                                ]
                            ]
                        )


                    st.success(
                        (
                            f"Ingreso de "
                            f"{ui.clp(monto)} "
                            "guardado correctamente."
                        )
                    )


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )


# ============================================================
# HISTORIAL
# ============================================================

with t_hist:

    with st.container(
        key="card_historial_ingresos"
    ):

        st.markdown(
            """
            <div class="card-title">
                Historial de ingresos
            </div>

            <div class="card-subtitle">
                Consulta los movimientos registrados
                dentro de un período.
            </div>
            """,
            unsafe_allow_html=True
        )


        ingresos = db.leer(
            "ingreso",
            (
                "*,"
                "cliente(nombre_completo,rut),"
                "caso(rol_causa)"
            ),
            orden="fecha_ingreso",
            desc=True
        )


        c1, c2 = (
            st.columns(
                2
            )
        )


        desde = c1.date_input(
            "Desde",
            hoy.replace(
                day=1
            ),
            format="DD-MM-YYYY",
            key="h_desde"
        )


        hasta = c2.date_input(
            "Hasta",
            hoy,
            format="DD-MM-YYYY",
            key="h_hasta"
        )


        if hasta < desde:

            st.error(
                (
                    "La fecha final no puede ser anterior "
                    "a la fecha inicial."
                )
            )


        else:

            vis = [
                ingreso

                for ingreso in ingresos

                if (
                    desde
                    <= ui.a_date(
                        ingreso[
                            "fecha_ingreso"
                        ]
                    )
                    <= hasta
                )
            ]


            total_periodo = sum(
                ingreso[
                    "monto"
                ]

                for ingreso in vis
            )


            c1, c2 = (
                st.columns(
                    2
                )
            )


            c1.metric(
                "Total del período",
                ui.clp(
                    total_periodo
                )
            )


            c2.metric(
                "Ingresos registrados",
                len(
                    vis
                )
            )


            filas_historial = []


            for ingreso in vis:

                cliente_data = (
                    ingreso.get(
                        "cliente"
                    )
                    or {}
                )


                caso_data = (
                    ingreso.get(
                        "caso"
                    )
                    or {}
                )


                filas_historial.append(
                    {
                        "fecha":
                            ui.fecha_corta(
                                ingreso[
                                    "fecha_ingreso"
                                ]
                            ),

                        "cliente":
                            cliente_data.get(
                                "nombre_completo",
                                ""
                            ),

                        "rol":
                            (
                                caso_data.get(
                                    "rol_causa"
                                )
                                or "—"
                            ),

                        "materia":
                            ingreso[
                                "materia"
                            ],

                        "gestion":
                            ingreso[
                                "tipo_gestion"
                            ],

                        "concepto":
                            ingreso[
                                "concepto"
                            ],

                        "monto":
                            ui.clp(
                                ingreso[
                                    "monto"
                                ]
                            ),

                        "medio":
                            ingreso[
                                "medio_pago"
                            ],

                        "origen":
                            ingreso[
                                "origen"
                            ],
                    }
                )


            ui.tabla(
                filas_historial,
                {
                    "fecha":
                        "Fecha",

                    "cliente":
                        "Cliente",

                    "rol":
                        "Rol",

                    "materia":
                        "Materia",

                    "gestion":
                        "Gestión",

                    "concepto":
                        "Concepto",

                    "monto":
                        "Monto",

                    "medio":
                        "Medio de pago",

                    "origen":
                        "Origen",
                },
                vacio=(
                    "Sin ingresos en el período."
                )
            )
