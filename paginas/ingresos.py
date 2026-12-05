"""Gestión de ingresos:
planilla → validación → vista previa → guardar ingresos nuevos.
"""

from datetime import date
from io import BytesIO
import unicodedata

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

.ingreso-kpi-existing {
    color: #B7791F;
}

.ingreso-kpi-new {
    color: #067647;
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
# NOMBRES AMIGABLES
# ============================================================

NOMBRES_COLUMNAS = {

    "fecha_ingreso":
        "Fecha de ingreso",

    "rut_cliente":
        "RUT cliente",

    "materia":
        "Materia",

    "tipo_gestion":
        "Tipo de gestión",

    "tribunal":
        "Tribunal",

    "rol_causa":
        "Rol de causa",

    "concepto":
        "Concepto",

    "monto":
        "Monto",

    "id_acuerdo":
        "ID de acuerdo",

    "numero_cuota":
        "Número de cuota",

    "medio_pago":
        "Medio de pago",

    "observaciones":
        "Observaciones",
}


# ============================================================
# NORMALIZAR ENCABEZADOS
# ============================================================

def normalizar_nombre_columna(
    nombre: str
) -> str:

    valor = unicodedata.normalize(
        "NFKD",
        str(nombre)
    )

    valor = "".join(
        caracter
        for caracter in valor
        if not unicodedata.combining(
            caracter
        )
    )

    return " ".join(
        valor
        .strip()
        .lower()
        .split()
    )


MAPA_COLUMNAS_EXCEL = {

    "fecha de ingreso":
        "fecha_ingreso",

    "fecha ingreso":
        "fecha_ingreso",

    "rut cliente":
        "rut_cliente",

    "materia":
        "materia",

    "tipo de gestion":
        "tipo_gestion",

    "tipo gestion":
        "tipo_gestion",

    "tribunal":
        "tribunal",

    "rol de causa":
        "rol_causa",

    "rol causa":
        "rol_causa",

    "concepto":
        "concepto",

    "monto":
        "monto",

    "id de acuerdo":
        "id_acuerdo",

    "id acuerdo":
        "id_acuerdo",

    "numero de cuota":
        "numero_cuota",

    "numero cuota":
        "numero_cuota",

    "medio de pago":
        "medio_pago",

    "medio pago":
        "medio_pago",

    "observaciones":
        "observaciones",
}


# ============================================================
# LEER PLANILLA
# ============================================================

def leer_planilla(
    archivo
) -> tuple[
    list[dict] | None,
    str | None
]:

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
                "Debe utilizar un archivo Excel (.xlsx)."
            ),
        )

    hoja = (
        "ingresos"
        if "ingresos"
        in libro.sheet_names
        else libro.sheet_names[0]
    )

    datos = libro.parse(
        hoja
    )

    columnas = []

    for columna in datos.columns:

        nombre = (
            normalizar_nombre_columna(
                columna
            )
        )

        nombre_interno = (
            MAPA_COLUMNAS_EXCEL.get(
                nombre,
                nombre.replace(
                    " ",
                    "_"
                )
            )
        )

        columnas.append(
            nombre_interno
        )

    datos.columns = columnas

    faltan = [
        columna
        for columna
        in COLUMNAS_PLANILLA
        if columna
        not in datos.columns
    ]

    if faltan:

        nombres_faltantes = [
            NOMBRES_COLUMNAS.get(
                columna,
                columna
            )
            for columna
            in faltan
        ]

        return (
            None,
            (
                "A la hoja «"
                f"{hoja}"
                "» le faltan las columnas: "
                f"{', '.join(nombres_faltantes)}."
            ),
        )

    datos = datos[
        COLUMNAS_PLANILLA
    ].astype(
        object
    )

    datos = datos.where(
        pd.notna(
            datos
        ),
        None
    )

    return (
        datos.to_dict(
            "records"
        ),
        None,
    )


# ============================================================
# CREAR EXCEL
# ============================================================

def a_excel(
    hojas: dict[
        str,
        pd.DataFrame
    ]
) -> bytes:

    buffer = BytesIO()

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl"
    ) as writer:

        for nombre, dataframe in hojas.items():

            dataframe.to_excel(
                writer,
                sheet_name=nombre,
                index=False,
            )

    return (
        buffer.getvalue()
    )


# ============================================================
# DATOS PARA SUPABASE
# ============================================================

def datos_ingreso_bd(
    fila: dict,
    *,
    id_cuota=None,
    origen=None
) -> dict:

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


# ============================================================
# PREPARAR INGRESOS
# ============================================================

def preparar_ingresos_planilla(
    validas: list[dict]
) -> tuple[
    list[dict],
    list
]:

    ingresos_bd = []
    ids_cuota = []

    for fila in validas:

        id_cuota = (
            fila.get(
                "id_cuota"
            )
        )

        if (
            fila.get(
                "_id_acuerdo"
            )
            and fila.get(
                "_numero_cuota"
            )
            and not id_cuota
        ):

            cuota = (
                db.obtener_cuota(
                    fila[
                        "_id_acuerdo"
                    ],
                    fila[
                        "_numero_cuota"
                    ],
                )
            )

            if not cuota:

                raise RuntimeError(
                    (
                        "No se encontró la cuota "
                        f"{fila['_numero_cuota']} "
                        "del acuerdo "
                        f"{fila['_id_acuerdo']}. "
                        "Créela primero en "
                        "«Acuerdos y cuotas»."
                    )
                )

            id_cuota = (
                cuota[
                    "id_cuota"
                ]
            )

        ingreso = datos_ingreso_bd(
            fila,
            id_cuota=id_cuota,
            origen="google_sheets",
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
# CARGAR PLANILLA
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
                Revisa los movimientos antes de incorporarlos
                a la base de datos.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="sensitive-note">
                <b>Información financiera sensible.</b>
                Nada se guarda automáticamente.
                Primero se revisa la planilla y después
                debes confirmar los ingresos nuevos.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="info-note">
                Las filas que ya se encuentran registradas
                se omiten automáticamente.
                Solo los ingresos nuevos se guardarán
                cuando confirmes la carga.
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:

            with open(
                "plantilla/plantilla_ingresos.xlsx",
                "rb"
            ) as archivo_plantilla:

                plantilla = (
                    archivo_plantilla.read()
                )

            st.download_button(
                "Descargar plantilla vacía",
                plantilla,
                "plantilla_ingresos.xlsx",
                icon=":material/download:",
            )

        except FileNotFoundError:

            st.warning(
                (
                    "No se encontró "
                    "«plantilla/plantilla_ingresos.xlsx»."
                )
            )

        archivo = st.file_uploader(
            "Planilla de ingresos (.xlsx)",
            type=[
                "xlsx"
            ],
            help=(
                "La planilla oficial utiliza 12 columnas. "
                "Los acuerdos y cuotas deben existir "
                "previamente en la app."
            ),
        )

    # ========================================================
    # PROCESAR ARCHIVO
    # ========================================================

    if archivo is not None:

        clave = (
            f"v7-{archivo.name}-{archivo.size}"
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

            st.session_state[
                "carga_clave"
            ] = clave

            st.session_state[
                "carga_guardada"
            ] = False

            if problema:

                st.session_state[
                    "carga"
                ] = {
                    "problema":
                        problema
                }

            else:

                ref = (
                    db.referencias_planilla()
                )

                # --------------------------------------------
                # CLIENTES ACTUALES
                # --------------------------------------------

                clientes_supabase = (
                    db.leer(
                        "cliente",
                        (
                            "id_cliente,"
                            "rut,"
                            "nombre_completo"
                        )
                    )
                )

                ref[
                    "clientes"
                ] = {

                    str(
                        cliente[
                            "rut"
                        ]
                    )
                    .strip()
                    .upper():
                        cliente[
                            "id_cliente"
                        ]

                    for cliente
                    in clientes_supabase

                    if (
                        cliente.get(
                            "rut"
                        )
                        and cliente.get(
                            "id_cliente"
                        )
                    )
                }

                ref[
                    "nombres"
                ] = {

                    cliente[
                        "id_cliente"
                    ]:
                        cliente.get(
                            "nombre_completo",
                            ""
                        )

                    for cliente
                    in clientes_supabase

                    if cliente.get(
                        "id_cliente"
                    )
                }

                # --------------------------------------------
                # VALIDAR
                # --------------------------------------------

                (
                    validas,
                    errores,
                    resumen,
                ) = validar_planilla(
                    filas,
                    ref,
                    hoy,
                )

                # --------------------------------------------
                # AGREGAR NOMBRE CLIENTE AL RESUMEN
                # --------------------------------------------

                for fila in resumen:

                    id_cliente = (
                        ref[
                            "clientes"
                        ].get(
                            fila[
                                "rut_cliente"
                            ]
                        )
                    )

                    fila[
                        "cliente"
                    ] = (
                        ref[
                            "nombres"
                        ].get(
                            id_cliente,
                            ""
                        )
                    )

                st.session_state[
                    "carga"
                ] = {

                    "validas":
                        validas,

                    "errores":
                        errores,

                    "resumen":
                        resumen,
                }

        carga = (
            st.session_state.get(
                "carga",
                {}
            )
        )

        # ====================================================
        # ERROR DEL ARCHIVO
        # ====================================================

        if "problema" in carga:

            st.error(
                carga[
                    "problema"
                ]
            )

        # ====================================================
        # SIN DATOS
        # ====================================================

        elif not carga.get(
            "resumen"
        ):

            st.warning(
                (
                    "La planilla no contiene "
                    "filas con información."
                )
            )

        # ====================================================
        # RESULTADOS
        # ====================================================

        else:

            validas = (
                carga[
                    "validas"
                ]
            )

            errores = (
                carga[
                    "errores"
                ]
            )

            resumen = (
                carga[
                    "resumen"
                ]
            )

            total_nuevas = (
                len(
                    validas
                )
            )

            total_registradas = sum(
                1
                for fila
                in resumen
                if fila.get(
                    "estado"
                )
                == "Ya registrada"
            )

            total_errores = sum(
                1
                for fila
                in resumen
                if fila.get(
                    "estado"
                )
                == "Con error"
            )

            monto_nuevo = sum(
                fila[
                    "monto"
                ]
                for fila
                in validas
            )

            # =================================================
            # KPI
            # =================================================

            c1, c2, c3, c4 = (
                st.columns(
                    4
                )
            )

            with c1:

                st.markdown(
                    f"""
                    <div class="ingreso-kpi">
                        <div class="ingreso-kpi-label">
                            FILAS LEÍDAS
                        </div>

                        <div class="ingreso-kpi-value">
                            {len(resumen)}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with c2:

                st.markdown(
                    f"""
                    <div class="ingreso-kpi">
                        <div class="ingreso-kpi-label">
                            NUEVAS
                        </div>

                        <div class="ingreso-kpi-value ingreso-kpi-new">
                            {total_nuevas}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with c3:

                st.markdown(
                    f"""
                    <div class="ingreso-kpi">
                        <div class="ingreso-kpi-label">
                            YA REGISTRADAS
                        </div>

                        <div class="ingreso-kpi-value ingreso-kpi-existing">
                            {total_registradas}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with c4:

                clase_error = (
                    "ingreso-kpi-value ingreso-kpi-error"
                    if total_errores
                    else "ingreso-kpi-value"
                )

                st.markdown(
                    f"""
                    <div class="ingreso-kpi">
                        <div class="ingreso-kpi-label">
                            CON ERROR
                        </div>

                        <div class="{clase_error}">
                            {total_errores}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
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
                        Nueva = se puede guardar ·
                        Ya registrada = se omite ·
                        Con error = requiere corrección.
                    </div>
                    """,
                    unsafe_allow_html=True,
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

                # ---------------------------------------------
                # NO MOSTRAMOS DETALLE
                # ---------------------------------------------

                st.dataframe(
                    vista[
                        [
                            "fila",
                            "fecha_ingreso",
                            "rut_cliente",
                            "cliente",
                            "monto",
                            "estado",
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
                        }
                    ),
                    hide_index=True,
                    width="stretch",
                )

            # =================================================
            # REPORTE DE ERRORES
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
                            Aquí aparecen solamente las filas
                            que necesitan corrección.
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    reporte = pd.DataFrame(
                        errores
                    )

                    # -----------------------------------------
                    # NOMBRES AMIGABLES DE COLUMNAS
                    # -----------------------------------------

                    reporte[
                        "columna"
                    ] = reporte[
                        "columna"
                    ].map(
                        lambda columna: (
                            NOMBRES_COLUMNAS.get(
                                columna,
                                columna
                            )
                        )
                    )

                    reporte = (
                        reporte.rename(
                            columns={
                                "fila":
                                    "Fila",

                                "columna":
                                    "Campo",

                                "valor":
                                    "Valor",

                                "mensaje":
                                    "Problema",
                            }
                        )
                    )

                    st.dataframe(
                        reporte,
                        hide_index=True,
                        width="stretch",
                    )

                    st.download_button(
                        "Descargar reporte de errores",
                        a_excel(
                            {
                                "errores":
                                    reporte
                            }
                        ),
                        (
                            "reporte_errores_"
                            f"{hoy.isoformat()}.xlsx"
                        ),
                        icon=":material/download:",
                    )

            # =================================================
            # CARGA YA REALIZADA
            # =================================================

            if st.session_state.get(
                "carga_guardada",
                False
            ):

                st.markdown(
                    f"""
                    <div class="success-box">
                        {total_nuevas} ingreso{
                            "s" if total_nuevas != 1 else ""
                        } nuevo{
                            "s" if total_nuevas != 1 else ""
                        } fueron incorporados correctamente.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # =================================================
            # HAY INGRESOS NUEVOS
            # =================================================

            elif validas:

                if st.button(
                    (
                        f"Guardar "
                        f"{total_nuevas} "
                        f"ingreso"
                        f"{'s' if total_nuevas != 1 else ''} "
                        f"nuevo"
                        f"{'s' if total_nuevas != 1 else ''}"
                    ),
                    type="primary",
                    icon=":material/check_circle:",
                ):

                    try:

                        (
                            ingresos_bd,
                            ids_cuota,
                        ) = (
                            preparar_ingresos_planilla(
                                validas
                            )
                        )

                        # -------------------------------------
                        # GUARDAR
                        # -------------------------------------

                        db.insertar(
                            "ingreso",
                            ingresos_bd
                        )

                        # -------------------------------------
                        # ACTUALIZAR CUOTAS
                        # -------------------------------------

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

                        st.session_state[
                            "carga_guardada"
                        ] = True

                        mensaje = (
                            f"Se guardaron "
                            f"{total_nuevas} ingresos nuevos "
                            f"por {ui.clp(monto_nuevo)}."
                        )

                        if total_registradas:

                            mensaje += (
                                f" {total_registradas} "
                                f"fila"
                                f"{'s' if total_registradas != 1 else ''} "
                                "ya estaban registradas "
                                "y fueron omitidas."
                            )

                        if total_errores:

                            mensaje += (
                                f" {total_errores} "
                                f"fila"
                                f"{'s' if total_errores != 1 else ''} "
                                "quedaron pendientes "
                                "por errores."
                            )

                        st.success(
                            mensaje
                        )

                        st.rerun()

            # =================================================
            # TODO YA ESTÁ REGISTRADO
            # =================================================

            elif (
                total_registradas > 0
                and total_errores == 0
            ):

                st.info(
                    (
                        "Todos los ingresos de esta planilla "
                        "ya están registrados. "
                        "No hay movimientos nuevos "
                        "por incorporar."
                    ),
                    icon=":material/check_circle:",
                )

            # =================================================
            # SOLO HAY ERRORES
            # =================================================

            elif total_errores > 0:

                st.warning(
                    (
                        "No hay ingresos nuevos listos "
                        "para guardar. Corrige los errores "
                        "indicados y vuelve a cargar la planilla."
                    ),
                    icon=":material/warning:",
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
                Registra un pago individual sin utilizar
                la planilla de ingresos.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="info-note">
                Los acuerdos y cuotas se crean únicamente
                desde «Acuerdos y cuotas».
                Aquí solo se registra el pago.
            </div>
            """,
            unsafe_allow_html=True,
        )

        ref = (
            db.referencias_planilla()
        )

        opciones_clientes = {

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
            clear_on_submit=True,
        ):

            cliente = st.selectbox(
                "Cliente *",
                sorted(
                    opciones_clientes
                ),
                index=None,
                placeholder=(
                    "Seleccione un cliente"
                ),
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
                format="DD-MM-YYYY",
            )

            monto = c2.number_input(
                "Monto *",
                min_value=1,
                step=1000,
                value=None,
                placeholder="100000",
            )

            medio = c3.selectbox(
                "Medio de pago *",
                MEDIOS_PAGO,
                index=None,
                placeholder="Seleccione",
            )

            materia = c1.selectbox(
                "Materia *",
                MATERIAS,
                index=None,
                placeholder="Seleccione",
            )

            gestion = c2.selectbox(
                "Tipo de gestión *",
                TIPOS_GESTION,
                index=None,
                placeholder="Seleccione",
            )

            concepto = c3.selectbox(
                "Concepto *",
                CONCEPTOS,
                index=None,
                placeholder="Seleccione",
            )

            rol = c1.text_input(
                "Rol de la causa",
                placeholder="Opcional",
            )

            acuerdo = c2.text_input(
                "ID de acuerdo",
                placeholder="Opcional · AC_001",
            )

            numero_cuota = (
                c3.number_input(
                    "Número de cuota",
                    min_value=1,
                    step=1,
                    value=None,
                    placeholder="Opcional",
                )
            )

            observaciones = (
                st.text_input(
                    "Observaciones",
                    placeholder=(
                        "Información adicional"
                    ),
                )
            )

            guardar_manual = (
                st.form_submit_button(
                    "Guardar ingreso",
                    type="primary",
                )
            )

        # ====================================================
        # GUARDAR MANUAL
        # ====================================================

        if guardar_manual:

            fila = {

                "fecha_ingreso":
                    fecha,

                "rut_cliente":
                    opciones_clientes.get(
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
                    numero_cuota,

                "medio_pago":
                    medio,

                "observaciones":
                    observaciones,
            }

            (
                validas,
                errores,
                resumen_manual,
            ) = validar_planilla(
                [
                    fila
                ],
                ref,
                hoy,
            )

            # -----------------------------------------------
            # ERROR REAL
            # -----------------------------------------------

            if errores:

                ui.errores(
                    [
                        (
                            NOMBRES_COLUMNAS.get(
                                error[
                                    "columna"
                                ],
                                error[
                                    "columna"
                                ],
                            ),
                            error[
                                "mensaje"
                            ],
                        )

                        for error
                        in errores
                    ]
                )

            # -----------------------------------------------
            # YA EXISTE
            # -----------------------------------------------

            elif not validas:

                st.info(
                    (
                        "Este ingreso ya está registrado. "
                        "No se guardará nuevamente."
                    ),
                    icon=":material/info:",
                )

            # -----------------------------------------------
            # NUEVO
            # -----------------------------------------------

            else:

                try:

                    datos = (
                        datos_ingreso_bd(
                            validas[
                                0
                            ],
                            origen="manual",
                        )
                    )

                    db.insertar(
                        "ingreso",
                        [
                            datos
                        ],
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
                        ),
                        icon=":material/check_circle:",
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
            unsafe_allow_html=True,
        )

        ingresos = db.leer(
            "ingreso",
            (
                "*,"
                "cliente(nombre_completo,rut),"
                "caso(rol_causa)"
            ),
            orden="fecha_ingreso",
            desc=True,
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
            key="h_desde",
        )

        hasta = c2.date_input(
            "Hasta",
            hoy,
            format="DD-MM-YYYY",
            key="h_hasta",
        )

        if hasta < desde:

            st.error(
                (
                    "La fecha final no puede "
                    "ser anterior a la fecha inicial."
                )
            )

        else:

            visibles = [
                ingreso
                for ingreso
                in ingresos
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
                for ingreso
                in visibles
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
                ),
            )

            c2.metric(
                "Ingresos registrados",
                len(
                    visibles
                ),
            )

            filas_historial = []

            for ingreso in visibles:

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
                            ingreso.get(
                                "materia",
                                ""
                            ),

                        "gestion":
                            ingreso.get(
                                "tipo_gestion",
                                ""
                            ),

                        "concepto":
                            ingreso.get(
                                "concepto",
                                ""
                            ),

                        "monto":
                            ui.clp(
                                ingreso.get(
                                    "monto",
                                    0
                                )
                            ),

                        "medio":
                            ingreso.get(
                                "medio_pago",
                                ""
                            ),

                        "origen":
                            ingreso.get(
                                "origen",
                                ""
                            ),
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
                ),
            )
