from datetime import date

import pandas as pd
import streamlit as st

from lib import db, ui
from lib.validaciones import cuotas_de_acuerdo


# ============================================================
# USUARIO Y FECHA
# ============================================================

ui.requiere_abogado()

hoy = date.today()


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def entero(valor) -> int:
    try:
        return int(valor or 0)
    except Exception:
        return 0


def obtener_fecha(valor):
    if not valor:
        return None

    try:
        return ui.a_date(valor)
    except Exception:
        return None


# ============================================================
# ESTILOS
# ============================================================

st.markdown(
    """
<style>

@import url(
    'https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap'
);

html,
body,
[class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: #F5F7FA;
}


/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #12263F;
    border-right: none;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] a {
    color: #DCE6F0 !important;
}


/* CONTENIDO */

.block-container {
    max-width: 1500px;
    padding-top: 65px;
    padding-bottom: 50px;
    padding-left: 38px;
    padding-right: 38px;
}


/* CABECERA */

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


/* KPI */

.cuota-kpi {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 20px;
    box-shadow: 0 4px 14px rgba(16,24,40,0.03);
}

.cuota-kpi-label {
    color: #667085;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .5px;
    margin-bottom: 5px;
}

.cuota-kpi-value {
    color: #12263F;
    font-size: 25px;
    font-weight: 800;
}

.cuota-kpi-danger {
    color: #B42318;
}


/* TARJETAS */

.st-key-card_control_cuotas,
.st-key-card_nuevo_acuerdo {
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
    margin-bottom: 16px;
}


/* AVISOS */

.cuotas-note {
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

.cuotas-danger {
    background: #FFF4F2;
    border: 1px solid #FECDCA;
    border-left: 4px solid #D92D20;
    border-radius: 12px;
    padding: 13px 15px;
    color: #B42318;
    font-size: 13px;
    line-height: 1.6;
    margin-bottom: 18px;
}


/* FORMULARIOS */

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


/* BOTONES */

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


/* EXPANDERS */

div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 12px;
}

div[data-testid="stExpander"] details summary {
    font-weight: 700;
}


/* TABLAS */

[data-testid="stDataFrame"] {
    border: 1px solid #EAECF0;
    border-radius: 11px;
    overflow: hidden;
}


/* RESPONSIVE */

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
        Acuerdos y cuotas
    </div>

    <div class="page-description">
        Controla los acuerdos de pago, cuotas canceladas,
        saldos pendientes y vencimientos de los clientes.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATOS
# ============================================================

try:

    acuerdos = db.leer(
        "acuerdo_pago",
        (
            "*,"
            "cliente(nombre_completo),"
            "caso(rol_causa,fecha_inicio)"
        ),
        orden="fecha_acuerdo",
        desc=True,
    )

except Exception as e:

    st.error(
        db.mensaje_error(e)
    )

    acuerdos = []


try:

    cuotas = db.leer(
        "v_control_cuotas",
        "*",
        orden="numero_cuota",
    )

except Exception as e:

    st.error(
        db.mensaje_error(e)
    )

    cuotas = []


# ============================================================
# RESUMEN GENERAL
# ============================================================

monto_total = sum(
    entero(
        a.get(
            "monto_acordado"
        )
    )
    for a in acuerdos
)


# La vista es la única fuente para pagos y saldos.
# Los valores total_pagado_acuerdo y saldo_acuerdo
# se repiten en cada cuota, por eso guardamos uno por acuerdo.

pagos_por_acuerdo = {}
saldos_por_acuerdo = {}

vencidas_total = 0


for cuota in cuotas:

    id_acuerdo = cuota.get(
        "id_acuerdo"
    )

    if id_acuerdo:

        pagos_por_acuerdo[
            id_acuerdo
        ] = entero(
            cuota.get(
                "total_pagado_acuerdo"
            )
        )

        saldos_por_acuerdo[
            id_acuerdo
        ] = max(
            entero(
                cuota.get(
                    "saldo_acuerdo"
                )
            ),
            0,
        )


    estado_cuota = str(
        cuota.get(
            "estado_calculado"
        )
        or ""
    ).lower()


    if estado_cuota == "vencida":

        vencidas_total += 1


pagado_total = sum(
    pagos_por_acuerdo.values()
)


# Para acuerdos que todavía no tengan cuotas,
# también mantenemos visible el saldo completo.

saldo_total = 0


for acuerdo in acuerdos:

    id_acuerdo = acuerdo.get(
        "id_acuerdo"
    )

    if id_acuerdo in saldos_por_acuerdo:

        saldo_total += (
            saldos_por_acuerdo[
                id_acuerdo
            ]
        )

    else:

        saldo_total += entero(
            acuerdo.get(
                "monto_acordado"
            )
        )


# ============================================================
# KPI
# ============================================================

k1, k2, k3, k4 = st.columns(
    4
)


with k1:

    st.markdown(
        (
            '<div class="cuota-kpi">'
            '<div class="cuota-kpi-label">'
            'ACUERDOS'
            '</div>'
            '<div class="cuota-kpi-value">'
            f'{len(acuerdos)}'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


with k2:

    st.markdown(
        (
            '<div class="cuota-kpi">'
            '<div class="cuota-kpi-label">'
            'MONTO ACORDADO'
            '</div>'
            '<div class="cuota-kpi-value">'
            f'{ui.clp(monto_total)}'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


with k3:

    st.markdown(
        (
            '<div class="cuota-kpi">'
            '<div class="cuota-kpi-label">'
            'SALDO PENDIENTE'
            '</div>'
            '<div class="cuota-kpi-value">'
            f'{ui.clp(saldo_total)}'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


with k4:

    clase_vencidas = (
        "cuota-kpi-value cuota-kpi-danger"
        if vencidas_total
        else "cuota-kpi-value"
    )

    st.markdown(
        (
            '<div class="cuota-kpi">'
            '<div class="cuota-kpi-label">'
            'CUOTAS VENCIDAS'
            '</div>'
            f'<div class="{clase_vencidas}">'
            f'{vencidas_total}'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


# ============================================================
# RESUMEN POR ACUERDO
# ============================================================

def resumen_acuerdo(
    acuerdo: dict
) -> dict:

    id_acuerdo = acuerdo.get(
        "id_acuerdo"
    )


    cuotas_acuerdo = [
        cuota
        for cuota in cuotas
        if cuota.get(
            "id_acuerdo"
        )
        == id_acuerdo
    ]


    cuotas_acuerdo = sorted(
        cuotas_acuerdo,
        key=lambda cuota: entero(
            cuota.get(
                "numero_cuota"
            )
        ),
    )


    monto_acordado = entero(
        acuerdo.get(
            "monto_acordado"
        )
    )


    # --------------------------------------------------------
    # PAGADO Y SALDO
    # --------------------------------------------------------

    if cuotas_acuerdo:

        pagado = entero(
            cuotas_acuerdo[
                0
            ].get(
                "total_pagado_acuerdo"
            )
        )


        saldo = max(
            entero(
                cuotas_acuerdo[
                    0
                ].get(
                    "saldo_acuerdo"
                )
            ),
            0,
        )

    else:

        pagado = 0

        saldo = monto_acordado


    # --------------------------------------------------------
    # CUOTAS PAGADAS Y VENCIDAS
    # --------------------------------------------------------

    pagadas = sum(
        1
        for cuota in cuotas_acuerdo
        if str(
            cuota.get(
                "estado_calculado"
            )
            or ""
        ).lower()
        == "pagada"
    )


    vencidas = sum(
        1
        for cuota in cuotas_acuerdo
        if str(
            cuota.get(
                "estado_calculado"
            )
            or ""
        ).lower()
        == "vencida"
    )


    total_cuotas = entero(
        acuerdo.get(
            "total_cuotas"
        )
    )


    if not total_cuotas:

        total_cuotas = len(
            cuotas_acuerdo
        )


    completamente_pagado = (
        bool(
            cuotas_acuerdo
        )
        and total_cuotas > 0
        and pagadas >= total_cuotas
        and saldo == 0
    )


    return {

        "acuerdo":
            acuerdo,

        "id_acuerdo":
            id_acuerdo,

        "cuotas":
            cuotas_acuerdo,

        "pagado":
            pagado,

        "pagadas":
            pagadas,

        "vencidas":
            vencidas,

        "monto_acordado":
            monto_acordado,

        "saldo":
            saldo,

        "total_cuotas":
            total_cuotas,

        "completamente_pagado":
            completamente_pagado,
    }


resumenes_acuerdos = [
    resumen_acuerdo(
        acuerdo
    )
    for acuerdo in acuerdos
]


acuerdos_activos = [
    resumen
    for resumen in resumenes_acuerdos
    if not resumen[
        "completamente_pagado"
    ]
]


acuerdos_pagados = [
    resumen
    for resumen in resumenes_acuerdos
    if resumen[
        "completamente_pagado"
    ]
]


# ============================================================
# MOSTRAR ACUERDOS
# ============================================================

def mostrar_acuerdos(
    resumenes,
    vacio,
    expandir_vencidas=False,
):

    if not resumenes:

        st.info(
            vacio
        )

        return


    for resumen in resumenes:

        acuerdo = resumen[
            "acuerdo"
        ]

        id_acuerdo = resumen[
            "id_acuerdo"
        ]

        cuotas_acuerdo = resumen[
            "cuotas"
        ]

        pagado = resumen[
            "pagado"
        ]

        pagadas = resumen[
            "pagadas"
        ]

        vencidas = resumen[
            "vencidas"
        ]

        monto_acordado = resumen[
            "monto_acordado"
        ]

        saldo = resumen[
            "saldo"
        ]

        total_cuotas = resumen[
            "total_cuotas"
        ]

        completamente_pagado = resumen[
            "completamente_pagado"
        ]


        cliente_data = (
            acuerdo.get(
                "cliente"
            )
            or {}
        )


        cliente_nombre = (
            cliente_data.get(
                "nombre_completo"
            )
            or "Cliente sin nombre"
        )


        titulo = (
            f"{id_acuerdo} · "
            f"{cliente_nombre} · "
            f"{pagadas}/{total_cuotas} pagadas"
        )


        if completamente_pagado:

            titulo += (
                " · Pagado"
            )

        elif vencidas:

            titulo += (
                f" · {vencidas} vencida"
                f"{'s' if vencidas != 1 else ''}"
            )


        with st.expander(
            titulo,
            expanded=(
                len(
                    resumenes
                ) == 1
                or (
                    expandir_vencidas
                    and vencidas > 0
                )
            ),
        ):

            c1, c2, c3 = st.columns(
                3
            )


            c1.metric(
                "Monto acordado",
                ui.clp(
                    monto_acordado
                ),
            )


            c2.metric(
                "Pagado",
                ui.clp(
                    pagado
                ),
            )


            c3.metric(
                "Saldo pendiente",
                ui.clp(
                    saldo
                ),
            )


            if monto_acordado:

                progreso = min(
                    pagado
                    / monto_acordado,
                    1.0,
                )

            else:

                progreso = 0


            st.progress(
                progreso
            )


            porcentaje = round(
                progreso
                * 100
            )


            if completamente_pagado:

                st.caption(
                    (
                        "100% del acuerdo pagado · "
                        "Acuerdo finalizado"
                    )
                )

            else:

                st.caption(
                    (
                        f"{porcentaje}% "
                        "del acuerdo pagado"
                    )
                )


            caso_data = (
                acuerdo.get(
                    "caso"
                )
                or {}
            )


            rol_causa = (
                caso_data.get(
                    "rol_causa"
                )
                or "Sin caso asociado"
            )


            estado_visual = (
                "Pagado"
                if completamente_pagado
                else "Activo"
            )


            texto_info = (
                f"Caso: {rol_causa}"
                f" · Estado: {estado_visual}"
            )


            if acuerdo.get(
                "observaciones"
            ):

                texto_info += (
                    " · "
                    + str(
                        acuerdo.get(
                            "observaciones"
                        )
                    )
                )


            st.caption(
                texto_info
            )


            dataframe = pd.DataFrame(
                cuotas_acuerdo
            )


            if dataframe.empty:

                st.info(
                    (
                        "Este acuerdo aún no tiene "
                        "cuotas registradas."
                    )
                )

                continue


            dataframe[
                "fecha_vencimiento"
            ] = dataframe[
                "fecha_vencimiento"
            ].map(
                ui.fecha_corta
            )


            for columna in (
                "monto_cuota",
                "monto_pagado",
                "saldo_cuota",
            ):

                dataframe[
                    columna
                ] = dataframe[
                    columna
                ].map(
                    lambda valor:
                        ui.clp(
                            entero(
                                valor
                            )
                        )
                )


            dataframe[
                "estado_calculado"
            ] = dataframe[
                "estado_calculado"
            ].map(
                lambda estado:
                    str(
                        estado
                        or ""
                    ).capitalize()
            )


            st.dataframe(
                dataframe[
                    [
                        "numero_cuota",
                        "fecha_vencimiento",
                        "monto_cuota",
                        "monto_pagado",
                        "saldo_cuota",
                        "estado_calculado",
                    ]
                ].rename(
                    columns={
                        "numero_cuota":
                            "N°",

                        "fecha_vencimiento":
                            "Vencimiento",

                        "monto_cuota":
                            "Monto",

                        "monto_pagado":
                            "Pagado",

                        "saldo_cuota":
                            "Saldo",

                        "estado_calculado":
                            "Estado",
                    }
                ),
                hide_index=True,
                use_container_width=True,
            )


# ============================================================
# PESTAÑAS
# ============================================================

t_activos, t_pagados, t_nuevo = st.tabs(
    [
        (
            f"Acuerdos activos "
            f"({len(acuerdos_activos)})"
        ),

        (
            f"Acuerdos pagados "
            f"({len(acuerdos_pagados)})"
        ),

        "Nuevo acuerdo",
    ]
)


# ============================================================
# ACUERDOS ACTIVOS
# ============================================================

with t_activos:

    with st.container(
        key="card_control_cuotas"
    ):

        st.markdown(
            """
            <div class="card-title">
                Acuerdos activos
            </div>

            <div class="card-subtitle">
                Acuerdos que todavía tienen saldo pendiente,
                cuotas por vencer o cuotas vencidas.
            </div>
            """,
            unsafe_allow_html=True,
        )


        st.markdown(
            """
            <div class="cuotas-note">
                Los pagos se imputan automáticamente desde la
                cuota más antigua a la más reciente. De esta forma
                ninguna cuota puede presentar saldo negativo.
            </div>
            """,
            unsafe_allow_html=True,
        )


        if vencidas_total:

            st.markdown(
                (
                    '<div class="cuotas-danger">'
                    'Actualmente existen '
                    f'<b>{vencidas_total} cuota'
                    f'{"s" if vencidas_total != 1 else ""} vencida'
                    f'{"s" if vencidas_total != 1 else ""}</b>. '
                    'Revisa los acuerdos destacados a continuación.'
                    '</div>'
                ),
                unsafe_allow_html=True,
            )


    mostrar_acuerdos(
        acuerdos_activos,
        vacio=(
            "No hay acuerdos activos. "
            "Todos los acuerdos registrados están pagados."
        ),
        expandir_vencidas=True,
    )


# ============================================================
# ACUERDOS PAGADOS
# ============================================================

with t_pagados:

    st.markdown(
        """
        <div class="card-title">
            Acuerdos pagados
        </div>

        <div class="card-subtitle">
            Historial de acuerdos completamente cancelados.
            Se mantienen visibles para conservar la trazabilidad.
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown(
        """
        <div class="cuotas-note">
            Un acuerdo aparece aquí cuando todas sus cuotas
            están pagadas y su saldo pendiente es $0.
        </div>
        """,
        unsafe_allow_html=True,
    )


    mostrar_acuerdos(
        acuerdos_pagados,
        vacio=(
            "Todavía no hay acuerdos completamente pagados."
        ),
    )


# ============================================================
# NUEVO ACUERDO
# ============================================================

with t_nuevo:

    with st.container(
        key="card_nuevo_acuerdo"
    ):

        st.markdown(
            """
            <div class="card-title">
                Nuevo acuerdo de pago
            </div>

            <div class="card-subtitle">
                Selecciona el cliente y, si corresponde,
                uno de sus casos.
            </div>
            """,
            unsafe_allow_html=True,
        )


        clientes = ui.opciones_clientes()


        if not clientes:

            st.info(
                (
                    "Primero debe registrar un cliente "
                    "en «Clientes y expedientes»."
                )
            )

            st.stop()


        # ----------------------------------------------------
        # MENSAJE DE GUARDADO
        # ----------------------------------------------------

        mensaje_guardado = st.session_state.pop(
            "acuerdo_guardado_mensaje",
            None,
        )


        if mensaje_guardado:

            st.success(
                mensaje_guardado,
                icon=":material/check_circle:",
            )


        # ----------------------------------------------------
        # LIMPIAR CLIENTE
        # ----------------------------------------------------

        if st.session_state.pop(
            "reset_nuevo_acuerdo",
            False,
        ):

            st.session_state.pop(
                "nuevo_acuerdo_cliente",
                None,
            )


        # ----------------------------------------------------
        # CÓDIGO AUTOMÁTICO
        # ----------------------------------------------------

        ids_acuerdos = {
            str(
                acuerdo.get(
                    "id_acuerdo"
                )
            )
            for acuerdo in acuerdos
            if acuerdo.get(
                "id_acuerdo"
            )
        }


        codigo_sugerido = next(
            (
                f"AC_{numero:03d}"

                for numero in range(
                    1,
                    1000,
                )

                if (
                    f"AC_{numero:03d}"
                    not in ids_acuerdos
                )
            ),
            "AC_001",
        )


        # ----------------------------------------------------
        # CLIENTE
        # ----------------------------------------------------

        cliente = st.selectbox(
            "Cliente *",
            list(
                clientes
            ),
            index=None,
            placeholder=(
                "Seleccione un cliente"
            ),
            key="nuevo_acuerdo_cliente",
        )


        id_cliente = (
            clientes.get(
                cliente
            )
            if cliente
            else None
        )


        # ----------------------------------------------------
        # CASOS DEL CLIENTE
        # ----------------------------------------------------

        casos_cliente = []


        if id_cliente:

            try:

                casos_cliente = db.leer(
                    "caso",
                    (
                        "id_caso,"
                        "id_cliente,"
                        "rol_causa,"
                        "materia,"
                        "tribunal,"
                        "estado,"
                        "fecha_inicio"
                    ),
                    id_cliente=id_cliente,
                )

            except Exception:

                casos_cliente = []


        opciones_casos = {
            "Sin caso asociado":
                None
        }


        casos_por_id = {}


        for caso in casos_cliente:

            id_caso = caso.get(
                "id_caso"
            )


            casos_por_id[
                id_caso
            ] = caso


            rol = (
                caso.get(
                    "rol_causa"
                )
                or "Sin rol"
            )


            materia = (
                caso.get(
                    "materia"
                )
                or "Sin materia"
            )


            tribunal = (
                caso.get(
                    "tribunal"
                )
                or "Sin tribunal"
            )


            etiqueta = (
                f"{rol} · "
                f"{materia} · "
                f"{tribunal}"
            )


            opciones_casos[
                etiqueta
            ] = id_caso


        if id_cliente:

            if casos_cliente:

                st.caption(
                    (
                        f"Se encontraron "
                        f"{len(casos_cliente)} "
                        f"caso"
                        f"{'s' if len(casos_cliente) != 1 else ''} "
                        "para este cliente."
                    )
                )

            else:

                st.caption(
                    (
                        "Este cliente aún no tiene casos registrados. "
                        "El acuerdo puede registrarse sin caso asociado."
                    )
                )


        # ----------------------------------------------------
        # FORMULARIO
        # ----------------------------------------------------

        with st.form(
            "nuevo_acuerdo",
            clear_on_submit=True,
        ):

            codigo = st.text_input(
                "Código del acuerdo",
                value=codigo_sugerido,
                disabled=True,
            )


            caso_seleccionado = st.selectbox(
                "Caso asociado",
                list(
                    opciones_casos
                ),
                index=0,
            )


            c1, c2 = st.columns(
                2
            )


            monto = c1.number_input(
                "Monto acordado *",
                min_value=0,
                step=10000,
                format="%d",
            )


            n_cuotas = c2.number_input(
                "N° de cuotas *",
                min_value=1,
                max_value=60,
                value=1,
                step=1,
            )


            c3, c4 = st.columns(
                2
            )


            fecha_acuerdo = c3.date_input(
                "Fecha del acuerdo *",
                value=hoy,
                format="DD-MM-YYYY",
            )


            primer_vencimiento = c4.date_input(
                "Vence la primera cuota *",
                value=hoy,
                format="DD-MM-YYYY",
            )


            observaciones = st.text_input(
                "Observaciones",
                placeholder=(
                    "Información adicional"
                ),
            )


            crear = st.form_submit_button(
                "Crear acuerdo y cuotas",
                type="primary",
                use_container_width=True,
            )


        # ====================================================
        # GUARDAR
        # ====================================================

        if crear:

            errores = []


            codigo_limpio = (
                codigo.strip().upper()
            )


            id_caso = opciones_casos.get(
                caso_seleccionado
            )


            # ------------------------------------------------
            # CLIENTE
            # ------------------------------------------------

            if not id_cliente:

                errores.append(
                    (
                        "Cliente",
                        "Seleccione un cliente.",
                    )
                )


            # ------------------------------------------------
            # CÓDIGO
            # ------------------------------------------------

            if not codigo_limpio:

                errores.append(
                    (
                        "Código",
                        (
                            "No se pudo generar "
                            "el código del acuerdo."
                        ),
                    )
                )


            elif (
                codigo_limpio
                in ids_acuerdos
            ):

                errores.append(
                    (
                        "Código",
                        (
                            "Ya existe un acuerdo "
                            "con ese código."
                        ),
                    )
                )


            # ------------------------------------------------
            # MONTO
            # ------------------------------------------------

            if monto <= 0:

                errores.append(
                    (
                        "Monto",
                        (
                            "El monto acordado debe "
                            "ser mayor que $0."
                        ),
                    )
                )


            elif monto < n_cuotas:

                errores.append(
                    (
                        "Cuotas",
                        (
                            "El monto no alcanza para "
                            "ese número de cuotas."
                        ),
                    )
                )


            # ------------------------------------------------
            # FECHA DEL ACUERDO
            # ------------------------------------------------

            if fecha_acuerdo > hoy:

                errores.append(
                    (
                        "Fecha del acuerdo",
                        (
                            "La fecha del acuerdo no puede "
                            "ser posterior a hoy."
                        ),
                    )
                )


            # ------------------------------------------------
            # CASO Y FECHA DE INICIO
            # ------------------------------------------------

            if id_caso:

                caso = casos_por_id.get(
                    id_caso
                )


                if not caso:

                    errores.append(
                        (
                            "Caso",
                            (
                                "El caso seleccionado "
                                "ya no existe."
                            ),
                        )
                    )


                else:

                    if (
                        caso.get(
                            "id_cliente"
                        )
                        != id_cliente
                    ):

                        errores.append(
                            (
                                "Caso",
                                (
                                    "El caso seleccionado "
                                    "pertenece a otro cliente."
                                ),
                            )
                        )


                    fecha_inicio_caso = obtener_fecha(
                        caso.get(
                            "fecha_inicio"
                        )
                    )


                    if (
                        fecha_inicio_caso
                        and fecha_acuerdo
                        < fecha_inicio_caso
                    ):

                        errores.append(
                            (
                                "Fecha del acuerdo",
                                (
                                    "La fecha del acuerdo no puede "
                                    "ser anterior al inicio del caso "
                                    f"({ui.fecha_corta(fecha_inicio_caso)})."
                                ),
                            )
                        )


            # ------------------------------------------------
            # PRIMER VENCIMIENTO
            # ------------------------------------------------

            if (
                primer_vencimiento
                < fecha_acuerdo
            ):

                errores.append(
                    (
                        "Vencimiento",
                        (
                            "La primera cuota no puede "
                            "vencer antes de la fecha "
                            "del acuerdo."
                        ),
                    )
                )


            # ------------------------------------------------
            # MOSTRAR ERRORES
            # ------------------------------------------------

            if errores:

                ui.errores(
                    errores
                )


            # ------------------------------------------------
            # GUARDAR
            # ------------------------------------------------

            else:

                try:

                    db.insertar(
                        "acuerdo_pago",
                        {
                            "id_acuerdo":
                                codigo_limpio,

                            "id_cliente":
                                id_cliente,

                            "id_caso":
                                id_caso,

                            "monto_acordado":
                                int(
                                    monto
                                ),

                            "total_cuotas":
                                int(
                                    n_cuotas
                                ),

                            "fecha_acuerdo":
                                fecha_acuerdo,

                            "estado":
                                "Activo",

                            "observaciones":
                                (
                                    observaciones.strip()
                                    or None
                                ),
                        },
                    )


                    nuevas_cuotas = [
                        {
                            "id_acuerdo":
                                codigo_limpio,

                            **cuota,

                            "estado":
                                "Pendiente",
                        }

                        for cuota
                        in cuotas_de_acuerdo(
                            int(
                                monto
                            ),
                            int(
                                n_cuotas
                            ),
                            primer_vencimiento,
                        )
                    ]


                    db.insertar(
                        "cuota",
                        nuevas_cuotas,
                    )


                    st.session_state[
                        "acuerdo_guardado_mensaje"
                    ] = (
                        f"Acuerdo {codigo_limpio} "
                        "creado correctamente con "
                        f"{int(n_cuotas)} cuota"
                        f"{'s' if int(n_cuotas) != 1 else ''}."
                    )


                    st.session_state[
                        "reset_nuevo_acuerdo"
                    ] = True


                    st.rerun()


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )
