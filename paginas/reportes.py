"""Reportes:
filtros → indicadores → acuerdos → gráficos → detalle → descarga Excel.
"""

from datetime import date

import pandas as pd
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
# FUNCIONES AUXILIARES
# ============================================================

def a_entero(valor):
    try:
        return int(valor or 0)
    except (TypeError, ValueError):
        return 0


def estado_es_pagado(estado):
    return str(
        estado or ""
    ).strip().lower() in {
        "pagada",
        "pagado",
    }


def estado_es_vencido(estado):
    return str(
        estado or ""
    ).strip().lower() in {
        "vencida",
        "vencido",
    }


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

    font-style: normal !important;
    font-weight: normal !important;
    line-height: 1 !important;

    letter-spacing: normal !important;
    text-transform: none !important;

    white-space: nowrap !important;

    -webkit-font-feature-settings:
        'liga' !important;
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
.st-key-card_estado_acuerdos,
.st-key-card_graficos_reportes,
.st-key-card_detalle_reportes,
.st-key-card_descarga_reportes,
.st-key-card_evolucion_anual,
.st-key-card_cuotas_vencidas {

    background: #FFFFFF;

    border:
        1px solid #E4E7EC;

    border-radius: 16px;

    padding:
        22px 24px;

    box-shadow:
        0 4px 14px
        rgba(
            16,
            24,
            40,
            0.035
        );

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

    border:
        1px solid #E4E7EC;

    border-radius: 14px;

    padding:
        17px 18px;

    margin-bottom: 20px;

    min-height: 125px;

    box-shadow:
        0 4px 14px
        rgba(
            16,
            24,
            40,
            0.03
        );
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

    font-size: 24px;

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

.report-kpi-pending {
    color: #B54708;
}


/* =========================================================
   AVISOS
   ========================================================= */

.report-note {
    background: #F7F9FC;

    border:
        1px solid #E4E7EC;

    border-left:
        4px solid #D4AF6A;

    border-radius: 12px;

    padding:
        13px 15px;

    color: #667085;

    font-size: 13px;

    line-height: 1.6;

    margin-bottom: 18px;
}

.sensitive-note {
    background: #FFF9ED;

    border:
        1px solid #F2D59C;

    border-radius: 12px;

    padding:
        13px 15px;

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

    border:
        1px solid #ABEFC6;

    border-left:
        4px solid #17B26A;

    border-radius: 12px;

    padding:
        16px 18px;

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

    border:
        1px solid #E4E7EC;

    border-radius: 10px;

    padding:
        12px 14px;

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

    border:
        1px dashed #D0D5DD;

    border-radius: 16px;

    padding:
        38px 28px;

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

    border-radius:
        10px !important;
}


/* =========================================================
   BOTONES
   ========================================================= */

div[data-testid="stDownloadButton"] button {

    background:
        #12263F !important;

    color:
        #FFFFFF !important;

    border:
        none !important;

    border-radius:
        10px !important;

    min-height: 44px;

    font-weight:
        700 !important;
}

div[data-testid="stDownloadButton"] button:hover {

    background:
        #1A385C !important;

    color:
        #FFFFFF !important;
}


/* =========================================================
   TABLAS
   ========================================================= */

[data-testid="stDataFrame"] {

    border:
        1px solid #EAECF0;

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
        Analiza los ingresos, pagos pendientes y estado
        financiero de los acuerdos del estudio jurídico.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# CARGAR INFORMACIÓN
# ============================================================

ingresos = db.leer(
    "ingreso",
    (
        "*,"
        "cliente(nombre_completo,rut),"
        "caso(rol_causa,materia)"
    )
)


cuotas = db.leer(
    "v_control_cuotas",
    "*",
    orden="fecha_vencimiento"
)


acuerdos = db.leer(
    "acuerdo_pago",
    (
        "*,"
        "cliente(nombre_completo,rut),"
        "caso(rol_causa,materia)"
    ),
    orden="fecha_acuerdo",
    desc=True
)


# ============================================================
# MAPA DE CUOTAS POR ACUERDO
# ============================================================

cuotas_por_acuerdo = {}


for cuota in cuotas:

    id_acuerdo = str(
        cuota.get(
            "id_acuerdo"
        )
        or ""
    ).strip().upper()


    if not id_acuerdo:

        continue


    cuotas_por_acuerdo.setdefault(
        id_acuerdo,
        []
    ).append(
        cuota
    )


# ============================================================
# PAGOS REALES POR ACUERDO
# ============================================================

# Relaciona cada cuota con su acuerdo para sumar el monto REAL
# de los ingresos, incluso cuando un pago supera el valor
# de una cuota individual.

acuerdo_por_cuota = {}


for cuota in cuotas:

    id_cuota = str(
        cuota.get(
            "id_cuota"
        )
        or ""
    ).strip()

    id_acuerdo = str(
        cuota.get(
            "id_acuerdo"
        )
        or ""
    ).strip().upper()


    if id_cuota and id_acuerdo:

        acuerdo_por_cuota[
            id_cuota
        ] = id_acuerdo


pagado_real_por_acuerdo = {}


for ingreso in ingresos:

    id_cuota = str(
        ingreso.get(
            "id_cuota"
        )
        or ""
    ).strip()


    if not id_cuota:

        continue


    id_acuerdo = acuerdo_por_cuota.get(
        id_cuota
    )


    if not id_acuerdo:

        continue


    pagado_real_por_acuerdo[
        id_acuerdo
    ] = (
        pagado_real_por_acuerdo.get(
            id_acuerdo,
            0
        )
        + a_entero(
            ingreso.get(
                "monto"
            )
        )
    )


# ============================================================
# PERÍODOS DISPONIBLES
# ============================================================

meses_ingresos = {
    (
        int(
            i[
                "fecha_ingreso"
            ][:4]
        ),
        int(
            i[
                "fecha_ingreso"
            ][5:7]
        )
    )

    for i in ingresos

    if i.get(
        "fecha_ingreso"
    )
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


anios_ingresos = {
    int(
        i[
            "fecha_ingreso"
        ][:4]
    )

    for i in ingresos

    if i.get(
        "fecha_ingreso"
    )
}


anios = sorted(
    anios_ingresos
    | {
        hoy.year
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
            Selecciona un mes o año y aplica filtros
            por materia o concepto cuando sea necesario.
        </div>
        """,
        unsafe_allow_html=True
    )


    st.markdown(
        (
            '<div class="sensitive-note">'
            '<b>Información financiera sensible.</b> '
            'Los reportes contienen datos de clientes, '
            'ingresos, acuerdos y cuotas. '
            'Descárgalos solo cuando sea necesario.'
            '</div>'
        ),
        unsafe_allow_html=True
    )


    c1, c2, c3, c4 = st.columns(
        4
    )


    tipo_periodo = c1.selectbox(
        "Período",
        [
            "Mensual",
            "Anual",
        ]
    )


    # ========================================================
    # MENSUAL
    # ========================================================

    if tipo_periodo == "Mensual":

        anio, mes = c2.selectbox(
            "Mes",
            meses,
            format_func=lambda am: (
                f"{ui.MESES[am[1] - 1].capitalize()} "
                f"{am[0]}"
            )
        )


        desde, hasta = rango_mes(
            anio,
            mes
        )


        if mes == 1:

            anio_anterior = (
                anio - 1
            )

            mes_anterior = 12

        else:

            anio_anterior = (
                anio
            )

            mes_anterior = (
                mes - 1
            )


        ant_desde, ant_hasta = rango_mes(
            anio_anterior,
            mes_anterior
        )


        texto_comparacion = (
            "vs. mes anterior"
        )


    # ========================================================
    # ANUAL
    # ========================================================

    else:

        anio = c2.selectbox(
            "Año",
            anios
        )


        mes = None


        desde = date(
            anio,
            1,
            1
        )


        hasta = date(
            anio,
            12,
            31
        )


        ant_desde = date(
            anio - 1,
            1,
            1
        )


        ant_hasta = date(
            anio - 1,
            12,
            31
        )


        texto_comparacion = (
            "vs. año anterior"
        )


    # ========================================================
    # INGRESOS BASE
    # ========================================================

    d_base = detalle_mes(
        ingresos,
        desde,
        hasta
    )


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
            and "materia"
            in d_base.columns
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
            and "concepto"
            in d_base.columns
        )

        else []
    )


    materias = c3.multiselect(
        "Materia",
        materias_disponibles,
        placeholder="Todas"
    )


    conceptos = c4.multiselect(
        "Concepto",
        conceptos_disponibles,
        placeholder="Todos"
    )


    st.markdown(
        (
            '<div class="report-note">'
            f'Período seleccionado: '
            f'<b>{ui.fecha_corta(desde)} '
            f'al {ui.fecha_corta(hasta)}</b>.<br>'
            '<b>Ingresos:</b> corresponden al período seleccionado. '
            '<b>Saldo pendiente por cobrar:</b> muestra la cartera '
            'que todavía debe pagar el cliente en los acuerdos '
            'relacionados con los filtros. '
            '<b>Saldo vencido acumulado:</b> corresponde solamente '
            'a cuotas cuyo vencimiento ya pasó y continúan impagas.'
            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# APLICAR FILTROS A INGRESOS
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
# ACUERDOS RELACIONADOS CON FILTROS
# ============================================================

acuerdos_filtrados = []


# Si se seleccionó concepto, obtenemos los acuerdos
# presentes en los ingresos que pasaron el filtro.
ids_acuerdo_por_concepto = None


if conceptos:

    ids_acuerdo_por_concepto = set()


    if (
        not d.empty
        and "id_acuerdo"
        in d.columns
    ):

        for valor in (
            d[
                "id_acuerdo"
            ]
            .dropna()
            .tolist()
        ):

            codigo = str(
                valor
            ).strip().upper()


            if codigo:

                ids_acuerdo_por_concepto.add(
                    codigo
                )


for acuerdo in acuerdos:

    id_acuerdo = str(
        acuerdo.get(
            "id_acuerdo"
        )
        or ""
    ).strip().upper()


    if not id_acuerdo:

        continue


    caso = (
        acuerdo.get(
            "caso"
        )
        or {}
    )


    materia_acuerdo = (
        caso.get(
            "materia"
        )
    )


    # --------------------------------------------------------
    # FILTRO MATERIA
    # --------------------------------------------------------

    if materias:

        if materia_acuerdo not in materias:

            continue


    # --------------------------------------------------------
    # FILTRO CONCEPTO
    # --------------------------------------------------------

    if ids_acuerdo_por_concepto is not None:

        if id_acuerdo not in ids_acuerdo_por_concepto:

            continue


    acuerdos_filtrados.append(
        acuerdo
    )


# ============================================================
# RESUMEN DE ACUERDOS
# ============================================================

filas_acuerdos = []

saldo_pendiente_total = 0

total_acordado_filtrado = 0

total_pagado_acuerdos = 0


for acuerdo in acuerdos_filtrados:

    id_acuerdo = str(
        acuerdo.get(
            "id_acuerdo"
        )
        or ""
    ).strip().upper()


    monto_acordado = a_entero(
        acuerdo.get(
            "monto_acordado"
        )
    )


    cuotas_acuerdo = (
        cuotas_por_acuerdo.get(
            id_acuerdo,
            []
        )
    )


    pagado = min(
        pagado_real_por_acuerdo.get(
            id_acuerdo,
            0
        ),
        monto_acordado
    )


    cuotas_pagadas = 0

    cuotas_pendientes = 0

    proximos_vencimientos = []


    for cuota in cuotas_acuerdo:

        monto_cuota = a_entero(
            cuota.get(
                "monto_cuota"
            )
        )


        monto_pagado = a_entero(
            cuota.get(
                "monto_pagado"
            )
        )


        saldo_cuota = max(
            a_entero(
                cuota.get(
                    "saldo_cuota"
                )
            ),
            0
        )


        estado = (
            cuota.get(
                "estado_calculado"
            )
        )


        if (
            estado_es_pagado(
                estado
            )
            or saldo_cuota <= 0
        ):

            cuotas_pagadas += 1


        else:

            cuotas_pendientes += 1


            fecha_vencimiento = (
                cuota.get(
                    "fecha_vencimiento"
                )
            )


            if fecha_vencimiento:

                fecha_vencimiento = (
                    ui.a_date(
                        fecha_vencimiento
                    )
                )


                if fecha_vencimiento >= hoy:

                    proximos_vencimientos.append(
                        fecha_vencimiento
                    )


    saldo = max(
        monto_acordado
        - pagado,
        0
    )


    total_acordado_filtrado += (
        monto_acordado
    )


    total_pagado_acuerdos += (
        pagado
    )


    saldo_pendiente_total += (
        saldo
    )


    cliente = (
        acuerdo.get(
            "cliente"
        )
        or {}
    )


    caso = (
        acuerdo.get(
            "caso"
        )
        or {}
    )


    proximo_vencimiento = (
        min(
            proximos_vencimientos
        )

        if proximos_vencimientos

        else None
    )


    total_cuotas = (
        a_entero(
            acuerdo.get(
                "total_cuotas"
            )
        )
        or len(
            cuotas_acuerdo
        )
    )


    filas_acuerdos.append(
        {
            "ID acuerdo":
                id_acuerdo,

            "Cliente":
                cliente.get(
                    "nombre_completo"
                )
                or "",

            "RUT":
                cliente.get(
                    "rut"
                )
                or "",

            "Rol":
                caso.get(
                    "rol_causa"
                )
                or "Sin caso",

            "Materia":
                caso.get(
                    "materia"
                )
                or "",

            "Monto acordado":
                monto_acordado,

            "Pagado":
                pagado,

            "Saldo pendiente":
                saldo,

            "Cuotas pagadas":
                (
                    f"{cuotas_pagadas}"
                    f"/{total_cuotas}"
                ),

            "Próximo vencimiento":
                (
                    ui.fecha_corta(
                        proximo_vencimiento
                    )

                    if proximo_vencimiento

                    else "—"
                ),
        }
    )


# ============================================================
# CUOTAS VENCIDAS FILTRADAS
# ============================================================

ids_acuerdos_filtrados = {
    str(
        a.get(
            "id_acuerdo"
        )
        or ""
    ).strip().upper()

    for a in acuerdos_filtrados
}


vencidas = [
    c

    for c in cuotas

    if (
        str(
            c.get(
                "id_acuerdo"
            )
            or ""
        ).strip().upper()
        in ids_acuerdos_filtrados

        and estado_es_vencido(
            c.get(
                "estado_calculado"
            )
        )
    )
]


saldo_vencido = sum(
    max(
        a_entero(
            c.get(
                "saldo_cuota"
            )
        ),
        0
    )

    for c in vencidas
)


# ============================================================
# SIN INGRESOS
# ============================================================

if d.empty:

    st.markdown(
        (
            '<div class="no-results">'
            '<div class="no-results-title">'
            'No hay ingresos para estos filtros'
            '</div>'
            '<div class="no-results-text">'
            'No se encontraron ingresos registrados '
            'para el período, materia y concepto seleccionados.'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# CÁLCULOS DE INGRESOS
# ============================================================

total = (
    int(
        d[
            "monto"
        ].sum()
    )

    if not d.empty

    else 0
)


cantidad = len(
    d
)


ingreso_promedio = (
    total
    / cantidad

    if cantidad

    else 0
)


# ============================================================
# PERÍODO ANTERIOR
# ============================================================

d_anterior = detalle_mes(
    ingresos,
    ant_desde,
    ant_hasta
)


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


total_anterior = (
    int(
        d_anterior[
            "monto"
        ].sum()
    )

    if not d_anterior.empty

    else 0
)


diferencia = (
    total
    - total_anterior
)


# ============================================================
# KPIs
# ============================================================

k1, k2, k3, k4, k5 = st.columns(
    5
)


# ============================================================
# TOTAL DEL PERÍODO
# ============================================================

with k1:

    extra_total = ""


    if total_anterior:

        signo = (
            "+"
            if diferencia > 0
            else ""
        )


        extra_total = (
            f"{signo}"
            f"{ui.clp(diferencia)} "
            f"{texto_comparacion}"
        )


    elif total:

        extra_total = (
            f"$0 "
            f"{texto_comparacion}"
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


# ============================================================
# INGRESOS REGISTRADOS
# ============================================================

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


# ============================================================
# INGRESO PROMEDIO
# ============================================================

with k3:

    st.markdown(
        (
            '<div class="report-kpi">'

            '<div class="report-kpi-label">'
            'INGRESO PROMEDIO'
            '</div>'

            '<div class="report-kpi-value">'
            f'{ui.clp(ingreso_promedio)}'
            '</div>'

            '<div class="report-kpi-extra">'
            'promedio por ingreso'
            '</div>'

            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# SALDO PENDIENTE POR COBRAR
# ============================================================

with k4:

    clase_pendiente = (
        "report-kpi-value "
        "report-kpi-pending"

        if saldo_pendiente_total > 0

        else "report-kpi-value"
    )


    acuerdos_con_saldo = sum(
        1

        for fila in filas_acuerdos

        if fila[
            "Saldo pendiente"
        ] > 0
    )


    st.markdown(
        (
            '<div class="report-kpi">'

            '<div class="report-kpi-label">'
            'SALDO PENDIENTE POR COBRAR'
            '</div>'

            f'<div class="{clase_pendiente}">'
            f'{ui.clp(saldo_pendiente_total)}'
            '</div>'

            '<div class="report-kpi-extra">'
            f'{acuerdos_con_saldo} acuerdo'
            f'{"s" if acuerdos_con_saldo != 1 else ""} '
            'con saldo'
            '</div>'

            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# SALDO VENCIDO ACUMULADO
# ============================================================

with k5:

    clase_vencido = (
        "report-kpi-value "
        "report-kpi-danger"

        if saldo_vencido > 0

        else "report-kpi-value"
    )


    st.markdown(
        (
            '<div class="report-kpi">'

            '<div class="report-kpi-label">'
            'SALDO VENCIDO ACUMULADO'
            '</div>'

            f'<div class="{clase_vencido}">'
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


# ============================================================
# ESTADO DE ACUERDOS
# ============================================================

with st.container(
    key="card_estado_acuerdos"
):

    st.markdown(
        """
        <div class="card-title">
            Estado de acuerdos de pago
        </div>

        <div class="card-subtitle">
            Revisa cuánto se acordó, cuánto se ha pagado
            y cuánto queda pendiente por cobrar.
        </div>
        """,
        unsafe_allow_html=True
    )


    if filas_acuerdos:

        tabla_acuerdos = (
            pd.DataFrame(
                filas_acuerdos
            )
        )


        tabla_acuerdos[
            "Monto acordado"
        ] = tabla_acuerdos[
            "Monto acordado"
        ].map(
            ui.clp
        )


        tabla_acuerdos[
            "Pagado"
        ] = tabla_acuerdos[
            "Pagado"
        ].map(
            ui.clp
        )


        tabla_acuerdos[
            "Saldo pendiente"
        ] = tabla_acuerdos[
            "Saldo pendiente"
        ].map(
            ui.clp
        )


        st.dataframe(
            tabla_acuerdos,
            hide_index=True,
            width="stretch"
        )


    else:

        st.info(
            (
                "No hay acuerdos de pago asociados "
                "a los filtros seleccionados."
            )
        )


# ============================================================
# EVOLUCIÓN ANUAL
# ============================================================

if (
    tipo_periodo == "Anual"
    and not d.empty
):

    with st.container(
        key="card_evolucion_anual"
    ):

        st.markdown(
            """
            <div class="card-title">
                Evolución anual
            </div>

            <div class="card-subtitle">
                Total de ingresos registrados
                en cada mes del año seleccionado.
            </div>
            """,
            unsafe_allow_html=True
        )


        evolucion = (
            d.copy()
        )


        evolucion[
            "_fecha"
        ] = pd.to_datetime(
            evolucion[
                "fecha_ingreso"
            ],
            errors="coerce"
        )


        evolucion[
            "_mes"
        ] = evolucion[
            "_fecha"
        ].dt.month


        resumen_meses = (
            evolucion
            .dropna(
                subset=[
                    "_mes"
                ]
            )
            .groupby(
                "_mes",
                as_index=False
            )[
                "monto"
            ]
            .sum()
        )


        base_meses = pd.DataFrame(
            {
                "_mes":
                    list(
                        range(
                            1,
                            13
                        )
                    )
            }
        )


        resumen_meses = (
            base_meses
            .merge(
                resumen_meses,
                on="_mes",
                how="left"
            )
            .fillna(
                {
                    "monto":
                        0
                }
            )
        )


        resumen_meses[
            "Mes"
        ] = resumen_meses[
            "_mes"
        ].map(
            lambda numero: (
                ui.MESES[
                    int(
                        numero
                    ) - 1
                ].capitalize()
            )
        )


        resumen_meses[
            "monto"
        ] = resumen_meses[
            "monto"
        ].astype(
            int
        )


        st.bar_chart(
            resumen_meses,
            x="Mes",
            y="monto",
            x_label="Mes",
            y_label="Monto ($)",
            height=330
        )


        tabla_meses = (
            resumen_meses[
                [
                    "Mes",
                    "monto"
                ]
            ]
            .copy()
        )


        tabla_meses[
            "monto"
        ] = tabla_meses[
            "monto"
        ].map(
            ui.clp
        )


        tabla_meses = (
            tabla_meses.rename(
                columns={
                    "monto":
                        "Ingresos"
                }
            )
        )


        st.dataframe(
            tabla_meses,
            hide_index=True,
            width="stretch"
        )


# ============================================================
# GRÁFICOS
# ============================================================

if not d.empty:

    with st.container(
        key="card_graficos_reportes"
    ):

        st.markdown(
            """
            <div class="card-title">
                Distribución de ingresos
            </div>

            <div class="card-subtitle">
                Comparación del dinero recibido
                por concepto y materia jurídica.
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


# ============================================================
# DETALLE DE INGRESOS
# ============================================================

if not d.empty:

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


        vista = (
            d.copy()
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
            ui.clp
        )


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

            if columna
            in vista.columns
        ]


        vista_final = (
            vista[
                columnas_existentes
            ]
            .rename(
                columns={
                    "fecha_ingreso":
                        "Fecha",

                    "nombre_completo":
                        "Cliente",

                    "rut_cliente":
                        "RUT",

                    "rol_causa":
                        "Rol",

                    "materia":
                        "Materia",

                    "tipo_gestion":
                        "Gestión",

                    "concepto":
                        "Concepto",

                    "medio_pago":
                        "Medio de pago",

                    "monto":
                        "Monto",

                    "origen":
                        "Origen",
                }
            )
        )


        st.dataframe(
            vista_final,
            hide_index=True,
            width="stretch"
        )


# ============================================================
# CUOTAS VENCIDAS
# ============================================================

if vencidas:

    with st.container(
        key="card_cuotas_vencidas"
    ):

        st.markdown(
            """
            <div class="card-title">
                Cuotas vencidas pendientes
            </div>

            <div class="card-subtitle">
                Cuotas cuyo vencimiento ya pasó
                y que todavía tienen saldo por pagar.
            </div>
            """,
            unsafe_allow_html=True
        )


        filas_vencidas = []


        for cuota in vencidas:

            filas_vencidas.append(
                {
                    "Acuerdo":
                        cuota.get(
                            "id_acuerdo",
                            ""
                        ),

                    "Cuota":
                        cuota.get(
                            "numero_cuota",
                            ""
                        ),

                    "Vencimiento":
                        ui.fecha_corta(
                            cuota.get(
                                "fecha_vencimiento"
                            )
                        ),

                    "Monto":
                        ui.clp(
                            a_entero(
                                cuota.get(
                                    "monto_cuota"
                                )
                            )
                        ),

                    "Pagado":
                        ui.clp(
                            a_entero(
                                cuota.get(
                                    "monto_pagado"
                                )
                            )
                        ),

                    "Saldo vencido":
                        ui.clp(
                            a_entero(
                                cuota.get(
                                    "saldo_cuota"
                                )
                            )
                        ),
                }
            )


        st.dataframe(
            pd.DataFrame(
                filas_vencidas
            ),
            hide_index=True,
            width="stretch"
        )


# ============================================================
# GENERAR ARCHIVO
# ============================================================

if not d.empty:

    if tipo_periodo == "Mensual":

        nombre_archivo = (
            f"reporte_ingresos_"
            f"{anio}-{mes:02d}.xlsx"
        )


    else:

        nombre_archivo = (
            f"reporte_ingresos_"
            f"{anio}.xlsx"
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

                f'por un total de '
                f'<b>{ui.clp(total)}</b>. '

                f'El saldo pendiente por cobrar '
                f'en los acuerdos relacionados es de '

                f'<b>{ui.clp(saldo_pendiente_total)}</b>.'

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

                '<b>El archivo descargado mantiene '
                'el reporte financiero original:</b><br>'

                '1. <b>Resumen:</b> indicadores y totales.<br>'

                '2. <b>Detalle:</b> ingresos incluidos '
                'en el período.<br>'

                '3. <b>Cuotas:</b> estado y saldo '
                'de las cuotas registradas.<br><br>'

                'En la aplicación también puedes revisar '
                'el <b>Estado de acuerdos de pago</b>, '
                'con el total pagado y saldo pendiente '
                'por cada acuerdo.'

                '</div>'
            ),
            unsafe_allow_html=True
        )
