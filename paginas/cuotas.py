import json
import re
from datetime import date

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from lib import db, ui
from lib.validaciones import cuotas_de_acuerdo


# ============================================================
# USUARIO Y FECHA
# ============================================================

ui.requiere_abogado()

hoy = date.today()


# ============================================================
# COPIAR MENSAJES DE COBRO
# ============================================================

def boton_copiar(
    texto: str,
    clave: str
):
    texto_js = json.dumps(
        texto,
        ensure_ascii=False
    )

    clave_limpia = re.sub(
        r"[^A-Za-z0-9_]",
        "_",
        str(clave)
    )

    components.html(
        f"""
        <div style="
            display:flex;
            justify-content:center;
            align-items:center;
            height:42px;
        ">
            <button
                id="copy_{clave_limpia}"
                title="Copiar mensaje"
                aria-label="Copiar mensaje"
                onclick="copiar_{clave_limpia}()"
                style="
                    width:40px;
                    height:40px;
                    border:1px solid #E4E7EC;
                    border-radius:9px;
                    background:#FFFFFF;
                    cursor:pointer;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    box-shadow:0 1px 3px rgba(16,24,40,.08);
                    padding:0;
                "
            >
                <svg
                    width="20"
                    height="20"
                    viewBox="0 0 24 24"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                >
                    <rect
                        x="8"
                        y="8"
                        width="10"
                        height="11"
                        rx="2"
                        stroke="#667085"
                        stroke-width="1.7"
                    />

                    <path
                        d="M15 8V6C15 4.89543 14.1046 4 13 4H6C4.89543 4 4 4.89543 4 6V14C4 15.1046 4.89543 16 6 16H8"
                        stroke="#667085"
                        stroke-width="1.7"
                        stroke-linecap="round"
                    />
                </svg>
            </button>
        </div>

        <script>

            async function copiar_{clave_limpia}() {{

                const texto = {texto_js};

                try {{

                    await navigator.clipboard.writeText(
                        texto
                    );

                }} catch (error) {{

                    const area =
                        document.createElement(
                            "textarea"
                        );

                    area.value = texto;

                    area.style.position =
                        "fixed";

                    area.style.opacity =
                        "0";

                    document.body.appendChild(
                        area
                    );

                    area.focus();

                    area.select();

                    document.execCommand(
                        "copy"
                    );

                    document.body.removeChild(
                        area
                    );
                }}

                const boton =
                    document.getElementById(
                        "copy_{clave_limpia}"
                    );

                boton.style.background =
                    "#ECFDF3";

                boton.style.borderColor =
                    "#ABEFC6";

                setTimeout(
                    () => {{

                        boton.style.background =
                            "#FFFFFF";

                        boton.style.borderColor =
                            "#E4E7EC";

                    }},
                    900
                );
            }}

        </script>
        """,
        height=44,
        width=52
    )


def mensaje_cuota_cliente(
    *,
    cliente: str,
    acuerdo: str,
    numero_cuota: int,
    total_cuotas: int,
    monto_cuota: int,
    saldo: int,
    fecha_vencimiento,
    vencida: bool,
) -> str:

    fecha_texto = ui.fecha_corta(
        fecha_vencimiento
    )


    if vencida:

        encabezado = (
            "Le informamos que registra una cuota vencida "
            "correspondiente a su acuerdo de pago."
        )

        cierre = (
            "Agradecemos regularizar el pago "
            "a la brevedad."
        )

    else:

        encabezado = (
            "Le recordamos que tiene una cuota próxima a vencer "
            "correspondiente a su acuerdo de pago."
        )

        cierre = (
            "Agradecemos realizar el pago "
            "dentro de la fecha indicada."
        )


    return (
        f"Estimado/a {cliente}:\n\n"
        f"{encabezado}\n\n"
        f"Acuerdo: {acuerdo}\n"
        f"N° de cuota: "
        f"{numero_cuota} de {total_cuotas}\n"
        f"Monto de la cuota: "
        f"{ui.clp(monto_cuota)}\n"
        f"Saldo pendiente: "
        f"{ui.clp(saldo)}\n"
        f"Fecha de vencimiento: "
        f"{fecha_texto}\n\n"
        f"{cierre}\n\n"
        "Saludos,\n"
        "NU Abogados"
    )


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
    font-family:
        'Manrope',
        sans-serif;
}

.stApp {
    background:
        #F5F7FA;
}


/* =========================================================
   SIDEBAR
   ========================================================= */

section[data-testid="stSidebar"] {
    background:
        #12263F;

    border-right:
        none;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] a {
    color:
        #DCE6F0;

    font-family:
        'Manrope',
        sans-serif;
}

section[data-testid="stSidebar"] a:hover {
    background:
        rgba(
            255,
            255,
            255,
            .07
        );

    border-radius:
        10px;
}


/* =========================================================
   CONTENIDO
   ========================================================= */

.block-container {
    max-width:
        1500px;

    padding:
        65px
        38px
        50px;
}


/* =========================================================
   CABECERA
   ========================================================= */

.page-eyebrow {
    color:
        #667085;

    font-size:
        12px;

    font-weight:
        700;

    letter-spacing:
        1.2px;

    margin-bottom:
        7px;
}

.page-title {
    color:
        #101828;

    font-size:
        36px;

    line-height:
        1.15;

    font-weight:
        800;

    margin-bottom:
        7px;
}

.page-description {
    color:
        #667085;

    font-size:
        14px;

    line-height:
        1.6;

    margin-bottom:
        24px;
}


/* =========================================================
   KPI
   ========================================================= */

.cuota-kpi {
    background:
        #FFFFFF;

    border:
        1px solid #E4E7EC;

    border-radius:
        14px;

    padding:
        16px 18px;

    margin-bottom:
        20px;

    box-shadow:
        0
        4px
        14px
        rgba(
            16,
            24,
            40,
            .03
        );
}

.cuota-kpi-label {
    color:
        #667085;

    font-size:
        11px;

    font-weight:
        700;

    letter-spacing:
        .5px;

    margin-bottom:
        5px;
}

.cuota-kpi-value {
    color:
        #12263F;

    font-size:
        25px;

    font-weight:
        800;
}

.cuota-kpi-danger {
    color:
        #B42318;
}


/* =========================================================
   TARJETAS
   ========================================================= */

.st-key-card_control_cuotas,
.st-key-card_nuevo_acuerdo {
    background:
        #FFFFFF;

    border:
        1px solid #E4E7EC;

    border-radius:
        16px;

    padding:
        22px 24px;

    box-shadow:
        0
        4px
        14px
        rgba(
            16,
            24,
            40,
            .035
        );

    margin-bottom:
        20px;
}

.card-title {
    color:
        #101828;

    font-size:
        18px;

    font-weight:
        800;

    margin-bottom:
        4px;
}

.card-subtitle {
    color:
        #98A2B3;

    font-size:
        12px;

    line-height:
        1.5;

    margin-bottom:
        16px;
}


/* =========================================================
   AVISOS
   ========================================================= */

.cuotas-note {
    background:
        #F7F9FC;

    border:
        1px solid #E4E7EC;

    border-left:
        4px solid #D4AF6A;

    border-radius:
        12px;

    padding:
        13px 15px;

    color:
        #667085;

    font-size:
        13px;

    line-height:
        1.6;

    margin-bottom:
        18px;
}

.cuotas-danger {
    background:
        #FFF4F2;

    border:
        1px solid #FECDCA;

    border-left:
        4px solid #D92D20;

    border-radius:
        12px;

    padding:
        13px 15px;

    color:
        #B42318;

    font-size:
        13px;

    line-height:
        1.6;

    margin-bottom:
        18px;
}


/* =========================================================
   FORMULARIOS
   ========================================================= */

div[data-testid="stForm"] {
    border:
        none;

    padding:
        0;
}

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input {
    border-radius:
        10px !important;

    border:
        1px solid
        #D0D5DD !important;
}

div[data-testid="stSelectbox"]
> div
> div {
    border-radius:
        10px !important;
}


/* =========================================================
   BOTONES
   ========================================================= */

div[data-testid="stFormSubmitButton"]
button {
    background:
        #12263F !important;

    color:
        #FFFFFF !important;

    border:
        none !important;

    border-radius:
        10px !important;

    min-height:
        44px;

    font-weight:
        700 !important;
}

div[data-testid="stFormSubmitButton"]
button:hover {
    background:
        #1A385C !important;
}


/* =========================================================
   EXPANDERS
   ========================================================= */

div[data-testid="stExpander"] {
    background:
        #FFFFFF;

    border:
        1px solid #E4E7EC;

    border-radius:
        14px;

    overflow:
        hidden;

    margin-bottom:
        12px;
}

div[data-testid="stExpander"]
details summary {
    font-weight:
        700;
}


/* =========================================================
   TABLAS
   ========================================================= */

[data-testid="stDataFrame"] {
    border:
        1px solid #EAECF0;

    border-radius:
        11px;

    overflow:
        hidden;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (
    max-width:
        900px
) {

    .block-container {
        padding:
            55px
            18px
            50px;
    }

    .page-title {
        font-size:
            30px;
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
        Controla los acuerdos de pago,
        cuotas canceladas,
        saldos pendientes
        y vencimientos de los clientes.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# DATOS
# ============================================================

acuerdos = db.leer(
    "acuerdo_pago",
    (
        "*,"
        "cliente(nombre_completo),"
        "caso(rol_causa)"
    ),
    orden="fecha_acuerdo",
    desc=True
)


cuotas = db.leer(
    "v_control_cuotas",
    "*",
    orden="numero_cuota"
)


# ============================================================
# RESUMEN GENERAL
# ============================================================

monto_total = sum(
    int(
        acuerdo.get(
            "monto_acordado"
        )
        or 0
    )
    for acuerdo
    in acuerdos
)


pagado_total = 0
vencidas_total = 0


for cuota in cuotas:

    monto_cuota = int(
        cuota.get(
            "monto_cuota"
        )
        or 0
    )

    monto_pagado = int(
        cuota.get(
            "monto_pagado"
        )
        or 0
    )

    pagado_total += min(
        monto_pagado,
        monto_cuota
    )


    if (
        str(
            cuota.get(
                "estado_calculado",
                ""
            )
        ).lower()
        == "vencida"
    ):

        vencidas_total += 1


saldo_total = max(
    monto_total
    - pagado_total,
    0
)


# ============================================================
# KPI
# ============================================================

k1, k2, k3, k4 = st.columns(
    4
)


datos_kpi = [
    (
        k1,
        "ACUERDOS",
        len(
            acuerdos
        ),
        False,
    ),
    (
        k2,
        "MONTO ACORDADO",
        ui.clp(
            monto_total
        ),
        False,
    ),
    (
        k3,
        "SALDO PENDIENTE",
        ui.clp(
            saldo_total
        ),
        False,
    ),
    (
        k4,
        "CUOTAS VENCIDAS",
        vencidas_total,
        vencidas_total > 0,
    ),
]


for (
    columna,
    titulo,
    valor,
    peligro,
) in datos_kpi:

    clase = (
        "cuota-kpi-value "
        "cuota-kpi-danger"
        if peligro
        else
        "cuota-kpi-value"
    )


    with columna:

        st.markdown(
            (
                '<div class="cuota-kpi">'

                '<div class="cuota-kpi-label">'
                f'{titulo}'
                '</div>'

                f'<div class="{clase}">'
                f'{valor}'
                '</div>'

                '</div>'
            ),
            unsafe_allow_html=True
        )


# ============================================================
# CLASIFICACIÓN DE ACUERDOS
# ============================================================

def resumen_acuerdo(
    acuerdo: dict
) -> dict:

    id_acuerdo = acuerdo[
        "id_acuerdo"
    ]


    cuotas_acuerdo = sorted(
        [
            cuota
            for cuota
            in cuotas
            if cuota.get(
                "id_acuerdo"
            ) == id_acuerdo
        ],
        key=lambda cuota: (
            cuota.get(
                "numero_cuota"
            )
            or 0
        )
    )


    pagado = sum(
        min(
            int(
                cuota.get(
                    "monto_pagado"
                )
                or 0
            ),
            int(
                cuota.get(
                    "monto_cuota"
                )
                or 0
            ),
        )
        for cuota
        in cuotas_acuerdo
    )


    pagadas = sum(
        str(
            cuota.get(
                "estado_calculado",
                ""
            )
        ).lower()
        == "pagada"

        for cuota
        in cuotas_acuerdo
    )


    vencidas = sum(
        str(
            cuota.get(
                "estado_calculado",
                ""
            )
        ).lower()
        == "vencida"

        for cuota
        in cuotas_acuerdo
    )


    monto_acordado = int(
        acuerdo.get(
            "monto_acordado"
        )
        or 0
    )


    saldo = max(
        monto_acordado
        - pagado,
        0
    )


    total_cuotas = int(
        acuerdo.get(
            "total_cuotas"
        )
        or len(
            cuotas_acuerdo
        )
    )


    completamente_pagado = (
        bool(
            cuotas_acuerdo
        )
        and total_cuotas > 0
        and pagadas
        >= total_cuotas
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
    for acuerdo
    in acuerdos
]


acuerdos_activos = [
    resumen
    for resumen
    in resumenes_acuerdos
    if not resumen[
        "completamente_pagado"
    ]
]


acuerdos_pagados = [
    resumen
    for resumen
    in resumenes_acuerdos
    if resumen[
        "completamente_pagado"
    ]
]


# ============================================================
# MOSTRAR ACUERDOS
# ============================================================

def mostrar_acuerdos(
    resumenes: list[dict],
    *,
    vacio: str,
    expandir_vencidas: bool = False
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


        cliente_nombre = (
            (
                acuerdo.get(
                    "cliente"
                )
                or {}
            ).get(
                "nombre_completo"
            )
            or "Cliente sin nombre"
        )


        titulo = (
            f"{id_acuerdo} · "
            f"{cliente_nombre} · "
            f"{pagadas}/"
            f"{total_cuotas} pagadas"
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
            )
        ):

            c1, c2, c3 = st.columns(
                3
            )


            c1.metric(
                "Monto acordado",
                ui.clp(
                    monto_acordado
                )
            )


            c2.metric(
                "Pagado",
                ui.clp(
                    pagado
                )
            )


            c3.metric(
                "Saldo pendiente",
                ui.clp(
                    saldo
                )
            )


            progreso = (
                min(
                    pagado
                    / monto_acordado,
                    1.0
                )
                if monto_acordado
                else 0
            )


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


            rol_causa = (
                (
                    acuerdo.get(
                        "caso"
                    )
                    or {}
                ).get(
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
                f" · Estado: "
                f"{estado_visual}"
            )


            if acuerdo.get(
                "observaciones"
            ):

                texto_info += (
                    " · "
                    f"{acuerdo['observaciones']}"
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
                    lambda valor: (
                        ui.clp(
                            valor
                            or 0
                        )
                    )
                )


            dataframe[
                "estado_calculado"
            ] = dataframe[
                "estado_calculado"
            ].map(
                lambda estado: (
                    str(
                        estado
                        or ""
                    ).capitalize()
                )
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
                width="stretch"
            )


            # =================================================
            # RECORDATORIOS
            # =================================================

            cuotas_recordatorio = []


            for cuota in cuotas_acuerdo:

                saldo_cuota = int(
                    cuota.get(
                        "saldo_cuota"
                    )
                    or 0
                )


                if saldo_cuota <= 0:

                    continue


                fecha_vencimiento = (
                    ui.a_date(
                        cuota.get(
                            "fecha_vencimiento"
                        )
                    )
                )


                if not fecha_vencimiento:

                    continue


                dias = (
                    fecha_vencimiento
                    - hoy
                ).days


                estado_cuota = (
                    str(
                        cuota.get(
                            "estado_calculado",
                            ""
                        )
                    )
                    .strip()
                    .lower()
                )


                es_vencida = (
                    estado_cuota
                    == "vencida"
                    or dias < 0
                )


                proxima_vencer = (
                    0
                    <= dias
                    <= 5
                )


                if (
                    es_vencida
                    or proxima_vencer
                ):

                    cuotas_recordatorio.append(
                        (
                            cuota,
                            es_vencida,
                            dias,
                        )
                    )


            if cuotas_recordatorio:

                st.caption(
                    "Recordatorios de pago"
                )


                for (
                    cuota,
                    es_vencida,
                    dias,
                ) in cuotas_recordatorio:

                    numero = int(
                        cuota.get(
                            "numero_cuota"
                        )
                        or 0
                    )


                    monto = int(
                        cuota.get(
                            "monto_cuota"
                        )
                        or 0
                    )


                    saldo_cuota = int(
                        cuota.get(
                            "saldo_cuota"
                        )
                        or 0
                    )


                    fecha_vencimiento = (
                        cuota.get(
                            "fecha_vencimiento"
                        )
                    )


                    if es_vencida:

                        estado_texto = (
                            "Vencida"
                        )

                    elif dias == 0:

                        estado_texto = (
                            "Vence hoy"
                        )

                    elif dias == 1:

                        estado_texto = (
                            "Vence mañana"
                        )

                    else:

                        estado_texto = (
                            f"Vence en "
                            f"{dias} días"
                        )


                    (
                        col_recordatorio,
                        col_copiar,
                    ) = st.columns(
                        [
                            12,
                            1,
                        ],
                        vertical_alignment=
                            "center"
                    )


                    with col_recordatorio:

                        st.caption(
                            (
                                f"Cuota {numero} · "
                                f"{ui.fecha_corta(fecha_vencimiento)} · "
                                f"{ui.clp(saldo_cuota)} · "
                                f"{estado_texto}"
                            )
                        )


                    with col_copiar:

                        mensaje = (
                            mensaje_cuota_cliente(
                                cliente=
                                    cliente_nombre,

                                acuerdo=
                                    id_acuerdo,

                                numero_cuota=
                                    numero,

                                total_cuotas=
                                    total_cuotas,

                                monto_cuota=
                                    monto,

                                saldo=
                                    saldo_cuota,

                                fecha_vencimiento=
                                    fecha_vencimiento,

                                vencida=
                                    es_vencida,
                            )
                        )


                        boton_copiar(
                            mensaje,
                            (
                                f"cuota_"
                                f"{id_acuerdo}_"
                                f"{numero}"
                            )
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
                Acuerdos que todavía tienen
                saldo pendiente,
                cuotas por vencer
                o cuotas vencidas.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="cuotas-note">'

                'Cuando todas las cuotas '
                'de un acuerdo queden pagadas '
                'y su saldo llegue a $0, '
                'el acuerdo pasará '
                'automáticamente a '
                '«Acuerdos pagados». '

                'No se elimina ningún registro.'

                '</div>'
            ),
            unsafe_allow_html=True
        )


        if vencidas_total:

            plural = (
                "s"
                if vencidas_total != 1
                else ""
            )


            st.markdown(
                (
                    '<div class="cuotas-danger">'

                    'Actualmente existen '

                    f'<b>'
                    f'{vencidas_total} '
                    f'cuota{plural} '
                    f'vencida{plural}'
                    f'</b>. '

                    'Revisa los acuerdos '
                    'destacados a continuación.'

                    '</div>'
                ),
                unsafe_allow_html=True
            )


    mostrar_acuerdos(
        acuerdos_activos,
        vacio=(
            "No hay acuerdos activos. "
            "Todos los acuerdos registrados "
            "están pagados."
        ),
        expandir_vencidas=True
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
            Historial de acuerdos
            completamente cancelados.
            Se mantienen visibles
            para conservar la trazabilidad.
        </div>
        """,
        unsafe_allow_html=True
    )


    st.markdown(
        (
            '<div class="cuotas-note">'

            'Un acuerdo aparece aquí '
            'cuando todas sus cuotas '
            'están pagadas '
            'y el saldo total es $0.'

            '</div>'
        ),
        unsafe_allow_html=True
    )


    mostrar_acuerdos(
        acuerdos_pagados,
        vacio=(
            "Todavía no hay acuerdos "
            "completamente pagados."
        )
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
                Define el monto,
                cantidad de cuotas
                y fecha del primer vencimiento.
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
                    "Primero debe registrar "
                    "un cliente en "
                    "«Clientes y expedientes»."
                )
            )


        else:

            ids = {
                acuerdo[
                    "id_acuerdo"
                ]
                for acuerdo
                in acuerdos
            }


            # ================================================
            # CÓDIGO AUTOMÁTICO
            # ================================================

            sugerido = next(
                (
                    f"AC_{n:03d}"
                    for n
                    in range(
                        1,
                        1000
                    )
                    if (
                        f"AC_{n:03d}"
                        not in ids
                    )
                ),
                "AC_001"
            )


            st.markdown(
                (
                    '<div class="cuotas-note">'

                    'El código del acuerdo '
                    'se genera automáticamente. '

                    'Al guardar, '
                    'el sistema también creará '
                    'todas las cuotas '
                    'según el monto, '
                    'cantidad '
                    'y primer vencimiento.'

                    '</div>'
                ),
                unsafe_allow_html=True
            )


            with st.form(
                "nuevo_acuerdo"
            ):

                cliente = st.selectbox(
                    "Cliente *",
                    list(
                        clientes
                    ),
                    index=None,
                    placeholder=(
                        "Seleccione un cliente"
                    )
                )


                c1, c2, c3 = st.columns(
                    3
                )


                # ============================================
                # NO EDITABLE
                # ============================================

                c1.text_input(
                    "Código del acuerdo",
                    value=sugerido,
                    disabled=True,
                    help=(
                        "El sistema asigna "
                        "automáticamente "
                        "el siguiente código disponible."
                    )
                )


                monto = c2.number_input(
                    "Monto acordado *",
                    min_value=1,
                    step=10000,
                    value=None,
                    placeholder="500000"
                )


                n = c3.number_input(
                    "N° de cuotas *",
                    min_value=1,
                    max_value=60,
                    value=1,
                    step=1
                )


                f_acuerdo = (
                    c1.date_input(
                        "Fecha del acuerdo *",
                        hoy,
                        format="DD-MM-YYYY"
                    )
                )


                primera = (
                    c2.date_input(
                        "Vence la primera cuota *",
                        hoy,
                        format="DD-MM-YYYY"
                    )
                )


                rol = c3.text_input(
                    "Rol de la causa",
                    placeholder=(
                        "Opcional · C-1234-2026"
                    )
                )


                obs = st.text_input(
                    "Observaciones",
                    placeholder=(
                        "Información adicional "
                        "del acuerdo"
                    )
                )


                crear = (
                    st.form_submit_button(
                        "Crear acuerdo y cuotas",
                        type="primary"
                    )
                )


            # ================================================
            # GUARDAR
            # ================================================

            if crear:

                errores = []


                # El usuario NO escribe el código.
                codigo_limpio = sugerido


                if not cliente:

                    errores.append(
                        (
                            "Cliente",
                            "Seleccione el cliente."
                        )
                    )


                # Protección extra.
                if codigo_limpio in ids:

                    errores.append(
                        (
                            "Código",
                            (
                                "El código automático "
                                "ya está en uso. "
                                "Recargue la página "
                                "e intente nuevamente."
                            )
                        )
                    )


                if not monto:

                    errores.append(
                        (
                            "Monto",
                            (
                                "El monto acordado "
                                "debe ser mayor que 0."
                            )
                        )
                    )


                elif monto < n:

                    errores.append(
                        (
                            "Cuotas",
                            (
                                "El monto no alcanza "
                                "para ese número de cuotas."
                            )
                        )
                    )


                if primera < f_acuerdo:

                    errores.append(
                        (
                            "Vencimiento",
                            (
                                "La primera cuota "
                                "no puede vencer antes "
                                "de la fecha del acuerdo."
                            )
                        )
                    )


                # ============================================
                # CASO OPCIONAL
                # ============================================

                id_caso = None


                if rol.strip():

                    rol_limpio = (
                        rol
                        .strip()
                        .upper()
                    )


                    caso = db.leer(
                        "caso",
                        "id_caso,id_cliente",
                        rol_causa=
                            rol_limpio
                    )


                    if not caso:

                        errores.append(
                            (
                                "Rol",
                                (
                                    "No existe un caso "
                                    "con ese rol."
                                )
                            )
                        )


                    elif (
                        caso[
                            0
                        ][
                            "id_cliente"
                        ]
                        != clientes.get(
                            cliente
                        )
                    ):

                        errores.append(
                            (
                                "Rol",
                                (
                                    "El caso pertenece "
                                    "a otro cliente."
                                )
                            )
                        )


                    else:

                        id_caso = (
                            caso[
                                0
                            ][
                                "id_caso"
                            ]
                        )


                # ============================================
                # ERRORES
                # ============================================

                if errores:

                    ui.errores(
                        errores
                    )


                # ============================================
                # INSERTAR
                # ============================================

                else:

                    try:

                        db.insertar(
                            "acuerdo_pago",
                            {
                                "id_acuerdo":
                                    codigo_limpio,

                                "id_cliente":
                                    clientes[
                                        cliente
                                    ],

                                "id_caso":
                                    id_caso,

                                "monto_acordado":
                                    int(
                                        monto
                                    ),

                                "total_cuotas":
                                    int(
                                        n
                                    ),

                                "fecha_acuerdo":
                                    f_acuerdo,

                                "estado":
                                    "Activo",

                                "observaciones":
                                    (
                                        obs.strip()
                                        or None
                                    ),
                            }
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
                                    n
                                ),
                                primera
                            )
                        ]


                        db.insertar(
                            "cuota",
                            nuevas_cuotas
                        )


                        st.success(
                            (
                                f"Acuerdo "
                                f"{codigo_limpio} "
                                f"creado correctamente "
                                f"con {int(n)} cuota"
                                f"{'s' if int(n) != 1 else ''}."
                            )
                        )


                        st.rerun()


                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )
