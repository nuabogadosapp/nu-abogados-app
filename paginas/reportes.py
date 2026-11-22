"""Reportes:
filtros → indicadores → gráficos → detalle → descarga Excel.
"""

from datetime import date

import streamlit as st

from lib import db, ui
from lib.reporte import (
    detalle_mes,
    excel_reporte,
    rango_mes,
    resumen_por,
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

.st-key-card_filtros_reportes,
.st-key-card_graficos_reportes,
.st-key-card_detalle_reportes,
.st-key-card_descarga_reportes {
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
    margin-bottom: 17px;
}


/* =========================================================
   KPI
   ========================================================= */

.report-kpi {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 17px 18px;
    margin-bottom: 20px;
    box-shadow:
        0 4px 14px rgba(16,24,40,0.03);
}

.report-kpi-label {
    color: #667085;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .5px;
    margin-bottom: 6px;
}

.report-kpi-value {
    color: #12263F;
    font-size: 25px;
    font-weight: 800;
}

.report-kpi-extra {
    color: #667085;
    font-size: 11px;
    margin-top: 5px;
}

.report-kpi-danger {
    color: #B42318;
}


/* =========================================================
   AVISOS
   ========================================================= */

.report-note {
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


/* =========================================================
   REPORTE LISTO
   ========================================================= */

.report-ready {
    background: #ECFDF3;
    border: 1px solid #ABEFC6;
    border-left: 4px solid #17B26A;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 17px;
}

.report-ready-title {
    color: #067647;
    font-size: 15px;
    font-weight: 800;
    margin-bottom: 5px;
}

.report-ready-text {
    color: #067647;
    font-size: 13px;
    line-height: 1.6;
}

.report-file {
    background: #F8FAFC;
    border: 1px solid #E4E7EC;
    border-radius: 10px;
    padding: 12px 14px;
    color: #344054;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 15px;
}


/* =========================================================
   SIN RESULTADOS
   ========================================================= */

.no-results {
    background: #FFFFFF;
    border: 1px dashed #D0D5DD;
    border-radius: 16px;
    padding: 38px 28px;
    text-align: center;
    margin-top: 10px;
}

.no-results-title {
    color: #344054;
    font-size: 18px;
    font-weight: 800;
    margin-bottom: 7px;
}

.no-results-text {
    color: #98A2B3;
    font-size: 13px;
    line-height: 1.6;
}


/* =========================================================
   FORMULARIOS
   ========================================================= */

div[data-testid="stSelectbox"] > div > div,
div[data-testid="stMultiSelect"] > div > div {
    border-radius: 10px !important;
}


/* =========================================================
   BOTONES
   ========================================================= */

div[data-testid="stDownloadButton"] button {
    background: #12263F !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 44px;
    font-weight: 700 !important;
}

div[data-testid="stDownloadButton"] button:hover {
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
        ANÁLISIS FINANCIERO
    </div>

    <div class="page-title">
        Reportes
    </div>

    <div class="page-description">
        Analiza los ingresos del estudio, aplica filtros
        y descarga un reporte consolidado en Excel.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# CARGAR INFORMACIÓN
# ============================================================
ingresos = db.leer(
    "ingreso",
    "*,cliente(nombre_completo,rut),caso(rol_causa)"
)


cuotas = db.leer(
    "v_control_cuotas",
    "*",
    orden="fecha_vencimiento"
)


# ============================================================
# MESES DISPONIBLES
# ============================================================
meses_ingresos = {
    (
        int(i["fecha_ingreso"][:4]),
        int(i["fecha_ingreso"][5:7])
    )
    for i in ingresos
    if i.get("fecha_ingreso")
}


meses = sorted(
    meses_ingresos
    | {
        (
            hoy.year,
            hoy.month
        )
    },
    reverse=True
)


# ============================================================
# FILTROS
# ============================================================
with st.container(
    key="card_filtros_reportes"
):

    st.markdown(
        """
        <div class="card-title">
            Generar reporte
        </div>

        <div class="card-subtitle">
            Selecciona el período y, si lo necesitas,
            limita los resultados por materia o concepto.
        </div>
        """,
        unsafe_allow_html=True
    )


    st.markdown(
        (
            '<div class="sensitive-note">'
            '<b>Información financiera sensible.</b> '
            'Los reportes contienen datos de clientes, '
            'ingresos y estado de cuotas. '
            'Descárgalos solo cuando sea necesario.'
            '</div>'
        ),
        unsafe_allow_html=True
    )


    c1, c2, c3 = st.columns(
        3
    )


    anio, mes = c1.selectbox(
        "Mes",
        meses,
        format_func=lambda am: (
            f"{ui.MESES[am[1] - 1].capitalize()} "
            f"{am[0]}"
        )
    )


    # ========================================================
    # RANGO DEL MES
    # ========================================================
    desde, hasta = rango_mes(
        anio,
        mes
    )


    # ========================================================
    # DATOS BASE DEL MES
    # ========================================================
    d_base = detalle_mes(
        ingresos,
        desde,
        hasta
    )


    # ========================================================
    # OPCIONES DE FILTRO
    # ========================================================
    materias_disponibles = (
        sorted(
            d_base[
                "materia"
            ]
            .dropna()
            .unique()
        )
        if (
            not d_base.empty
            and "materia" in d_base.columns
        )
        else []
    )


    conceptos_disponibles = (
        sorted(
            d_base[
                "concepto"
            ]
            .dropna()
            .unique()
        )
        if (
            not d_base.empty
            and "concepto" in d_base.columns
        )
        else []
    )


    materias = c2.multiselect(
        "Materia",
        materias_disponibles,
        placeholder="Todas"
    )


    conceptos = c3.multiselect(
        "Concepto",
        conceptos_disponibles,
        placeholder="Todos"
    )


    st.markdown(
        (
            '<div class="report-note">'
            f'Período seleccionado: '
            f'<b>{ui.fecha_corta(desde)} '
            f'al {ui.fecha_corta(hasta)}</b>. '
            'El archivo descargado incluirá solamente '
            'los ingresos que cumplan estos filtros.'
            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# APLICAR FILTROS AL MES
# ============================================================
d = d_base.copy()


if materias:

    d = d[
        d[
            "materia"
        ].isin(
            materias
        )
    ]


if conceptos:

    d = d[
        d[
            "concepto"
        ].isin(
            conceptos
        )
    ]


# ============================================================
# SIN RESULTADOS
# ============================================================
if d.empty:

    st.markdown(
        (
            '<div class="no-results">'
            '<div class="no-results-title">'
            'No hay resultados para estos filtros'
            '</div>'
            '<div class="no-results-text">'
            'No se encontraron ingresos registrados '
            'para el período, materia y concepto seleccionados.'
            '<br>'
            'Prueba con otro mes o elimina alguno de los filtros.'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# CON RESULTADOS
# ============================================================
else:

    # ========================================================
    # MES ANTERIOR
    # ========================================================
    if mes == 1:

        anio_anterior = (
            anio - 1
        )

        mes_anterior = 12

    else:

        anio_anterior = anio
        mes_anterior = mes - 1


    ant_desde, ant_hasta = rango_mes(
        anio_anterior,
        mes_anterior
    )


    d_anterior = detalle_mes(
        ingresos,
        ant_desde,
        ant_hasta
    )


    # ========================================================
    # APLICAR MISMOS FILTROS AL MES ANTERIOR
    # ========================================================
    if materias and not d_anterior.empty:

        d_anterior = d_anterior[
            d_anterior[
                "materia"
            ].isin(
                materias
            )
        ]


    if conceptos and not d_anterior.empty:

        d_anterior = d_anterior[
            d_anterior[
                "concepto"
            ].isin(
                conceptos
            )
        ]


    # ========================================================
    # INDICADORES
    # ========================================================
    total = int(
        d[
            "monto"
        ].sum()
    )


    total_ant = (
        int(
            d_anterior[
                "monto"
            ].sum()
        )
        if not d_anterior.empty
        else 0
    )


    cantidad = len(
        d
    )


    ticket_promedio = (
        total
        / cantidad
        if cantidad
        else 0
    )


    vencidas = [
        c
        for c in cuotas
        if (
            str(
                c.get(
                    "estado_calculado",
                    ""
                )
            ).lower()
            == "vencida"
        )
    ]


    saldo_vencido = sum(
        int(
            c.get(
                "saldo_cuota"
            )
            or 0
        )
        for c in vencidas
    )


    diferencia = (
        total
        - total_ant
    )


    # ========================================================
    # KPI 1
    # ========================================================
    k1, k2, k3, k4 = st.columns(
        4
    )


    with k1:

        extra_total = ""


        if total_ant:

            signo = (
                "+"
                if diferencia > 0
                else ""
            )


            extra_total = (
                f'{signo}{ui.clp(diferencia)} '
                'vs. mes anterior'
            )


        st.markdown(
            (
                '<div class="report-kpi">'
                '<div class="report-kpi-label">'
                'TOTAL DEL PERÍODO'
                '</div>'
                '<div class="report-kpi-value">'
                f'{ui.clp(total)}'
                '</div>'
                '<div class="report-kpi-extra">'
                f'{extra_total}'
                '</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    # ========================================================
    # KPI 2
    # ========================================================
    with k2:

        st.markdown(
            (
                '<div class="report-kpi">'
                '<div class="report-kpi-label">'
                'INGRESOS REGISTRADOS'
                '</div>'
                '<div class="report-kpi-value">'
                f'{cantidad}'
                '</div>'
                '<div class="report-kpi-extra">'
                'movimientos'
                '</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    # ========================================================
    # KPI 3
    # ========================================================
    with k3:

        st.markdown(
            (
                '<div class="report-kpi">'
                '<div class="report-kpi-label">'
                'TICKET PROMEDIO'
                '</div>'
                '<div class="report-kpi-value">'
                f'{ui.clp(ticket_promedio)}'
                '</div>'
                '<div class="report-kpi-extra">'
                'por ingreso'
                '</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    # ========================================================
    # KPI 4
    # ========================================================
    with k4:

        clase_saldo = (
            "report-kpi-value "
            "report-kpi-danger"
            if saldo_vencido > 0
            else "report-kpi-value"
        )


        st.markdown(
            (
                '<div class="report-kpi">'
                '<div class="report-kpi-label">'
                'SALDO VENCIDO EN CUOTAS'
                '</div>'
                f'<div class="{clase_saldo}">'
                f'{ui.clp(saldo_vencido)}'
                '</div>'
                '<div class="report-kpi-extra">'
                f'{len(vencidas)} cuota'
                f'{"s" if len(vencidas) != 1 else ""} vencida'
                f'{"s" if len(vencidas) != 1 else ""}'
                '</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


    # ========================================================
    # GRÁFICOS
    # ========================================================
    with st.container(
        key="card_graficos_reportes"
    ):

        st.markdown(
            """
            <div class="card-title">
                Distribución de ingresos
            </div>

            <div class="card-subtitle">
                Comparación del monto recibido por concepto
                y por materia jurídica.
            </div>
            """,
            unsafe_allow_html=True
        )


        g1, g2 = st.columns(
            2,
            gap="large"
        )


        # ====================================================
        # CONCEPTO
        # ====================================================
        with g1:

            st.markdown(
                "**Ingresos por concepto**"
            )


            resumen_concepto = resumen_por(
                d,
                "concepto"
            )


            if not resumen_concepto.empty:

                st.bar_chart(
                    resumen_concepto,
                    x="concepto",
                    y="monto",
                    horizontal=True,
                    x_label="Monto ($)",
                    y_label=""
                )


            else:

                st.caption(
                    "Sin datos por concepto."
                )


        # ====================================================
        # MATERIA
        # ====================================================
        with g2:

            st.markdown(
                "**Ingresos por materia**"
            )


            resumen_materia = resumen_por(
                d,
                "materia"
            )


            if not resumen_materia.empty:

                st.bar_chart(
                    resumen_materia,
                    x="materia",
                    y="monto",
                    horizontal=True,
                    x_label="Monto ($)",
                    y_label=""
                )


            else:

                st.caption(
                    "Sin datos por materia."
                )


    # ========================================================
    # DETALLE
    # ========================================================
    with st.container(
        key="card_detalle_reportes"
    ):

        st.markdown(
            """
            <div class="card-title">
                Detalle del período
            </div>

            <div class="card-subtitle">
                Movimientos incluidos en el reporte
                según los filtros seleccionados.
            </div>
            """,
            unsafe_allow_html=True
        )


        vista = d.copy()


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
            ui.clp
        )


        # ====================================================
        # SOLO COLUMNAS DISPONIBLES
        # ====================================================
        columnas = [
            "fecha_ingreso",
            "nombre_completo",
            "rut_cliente",
            "rol_causa",
            "materia",
            "tipo_gestion",
            "concepto",
            "medio_pago",
            "monto",
            "origen",
        ]


        columnas_existentes = [
            columna
            for columna in columnas
            if columna in vista.columns
        ]


        vista_final = vista[
            columnas_existentes
        ].rename(
            columns={
                "fecha_ingreso": "Fecha",
                "nombre_completo": "Cliente",
                "rut_cliente": "RUT",
                "rol_causa": "Rol",
                "materia": "Materia",
                "tipo_gestion": "Gestión",
                "concepto": "Concepto",
                "medio_pago": "Medio de pago",
                "monto": "Monto",
                "origen": "Origen",
            }
        )


        st.dataframe(
            vista_final,
            hide_index=True,
            width="stretch"
        )


    # ========================================================
    # GENERAR ARCHIVO
    # ========================================================
    nombre_archivo = (
        f"reporte_ingresos_"
        f"{anio}-{mes:02d}.xlsx"
    )


    archivo_excel = excel_reporte(
        d,
        cuotas,
        desde,
        hasta
    )


    # ========================================================
    # DESCARGA
    # ========================================================
    with st.container(
        key="card_descarga_reportes"
    ):

        st.markdown(
            """
            <div class="card-title">
                Descargar reporte
            </div>

            <div class="card-subtitle">
                El archivo está listo con la información
                correspondiente a los filtros seleccionados.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="report-ready">'
                '<div class="report-ready-title">'
                'Reporte listo'
                '</div>'
                '<div class="report-ready-text">'
                f'Se encontraron <b>{cantidad} ingresos</b> '
                f'por un total de <b>{ui.clp(total)}</b>. '
                'El archivo Excel ya puede descargarse.'
                '</div>'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="report-file">'
                'Archivo: '
                f'{nombre_archivo}'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        st.download_button(
            "Descargar reporte (.xlsx)",
            archivo_excel,
            nombre_archivo,
            type="primary",
            icon=":material/download:"
        )


        st.markdown(
            (
                '<div class="report-note">'
                '<b>El archivo contiene 3 hojas:</b><br>'
                '1. <b>Resumen:</b> indicadores y totales '
                'por concepto, materia y medio de pago.<br>'
                '2. <b>Detalle:</b> cada ingreso incluido '
                'en el período.<br>'
                '3. <b>Cuotas:</b> estado y saldo '
                'de las cuotas registradas.'
                '</div>'
            ),
            unsafe_allow_html=True
        )
