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
   KPI
   ========================================================= */

.cuota-kpi {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 20px;
    box-shadow:
        0 4px 14px rgba(16,24,40,0.03);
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


/* =========================================================
   TARJETAS
   ========================================================= */

.st-key-card_control_cuotas,
.st-key-card_nuevo_acuerdo {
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


/* =========================================================
   EXPANDERS
   ========================================================= */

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
        Acuerdos y cuotas
    </div>

    <div class="page-description">
        Controla los acuerdos de pago, cuotas canceladas,
        saldos pendientes y vencimientos de los clientes.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# DATOS
# ============================================================
acuerdos = db.leer(
    "acuerdo_pago",
    "*,cliente(nombre_completo),caso(rol_causa)",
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
    int(a.get("monto_acordado") or 0)
    for a in acuerdos
)


pagado_total = 0
vencidas_total = 0


for cuota in cuotas:

    monto_cuota = int(
        cuota.get("monto_cuota")
        or 0
    )

    monto_pagado = int(
        cuota.get("monto_pagado")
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
    monto_total - pagado_total,
    0
)


# ============================================================
# KPIs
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
        unsafe_allow_html=True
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
        unsafe_allow_html=True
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
        unsafe_allow_html=True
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
        unsafe_allow_html=True
    )


# ============================================================
# PESTAÑAS
# ============================================================
t_ctrl, t_nuevo = st.tabs(
    [
        "Control de cuotas",
        "Nuevo acuerdo",
    ]
)


# ============================================================
# CONTROL DE CUOTAS
# ============================================================
with t_ctrl:

    with st.container(
        key="card_control_cuotas"
    ):

        st.markdown(
            """
            <div class="card-title">
                Control de cuotas
            </div>

            <div class="card-subtitle">
                Revisa el avance de pago de cada acuerdo
                y las cuotas pendientes o vencidas.
            </div>
            """,
            unsafe_allow_html=True
        )


        st.markdown(
            (
                '<div class="cuotas-note">'
                'El estado de cada cuota se calcula automáticamente '
                'considerando los pagos registrados y su fecha '
                'de vencimiento.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        if vencidas_total:

            st.markdown(
                (
                    '<div class="cuotas-danger">'
                    f'Actualmente existen '
                    f'<b>{vencidas_total} cuota'
                    f'{"s" if vencidas_total != 1 else ""} vencida'
                    f'{"s" if vencidas_total != 1 else ""}</b>. '
                    'Revisa los acuerdos destacados a continuación.'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


        if not acuerdos:

            st.info(
                "No hay acuerdos de pago registrados."
            )


    # ========================================================
    # CADA ACUERDO
    # ========================================================
    for acuerdo in acuerdos:

        id_acuerdo = acuerdo[
            "id_acuerdo"
        ]


        cuotas_acuerdo = [
            c
            for c in cuotas
            if c.get(
                "id_acuerdo"
            ) == id_acuerdo
        ]


        cuotas_acuerdo = sorted(
            cuotas_acuerdo,
            key=lambda c: (
                c.get(
                    "numero_cuota"
                )
                or 0
            )
        )


        # ====================================================
        # CÁLCULOS
        # ====================================================
        pagado = sum(
            min(
                int(
                    c.get(
                        "monto_pagado"
                    )
                    or 0
                ),
                int(
                    c.get(
                        "monto_cuota"
                    )
                    or 0
                ),
            )
            for c in cuotas_acuerdo
        )


        pagadas = sum(
            str(
                c.get(
                    "estado_calculado",
                    ""
                )
            ).lower()
            == "pagada"

            for c in cuotas_acuerdo
        )


        vencidas = sum(
            str(
                c.get(
                    "estado_calculado",
                    ""
                )
            ).lower()
            == "vencida"

            for c in cuotas_acuerdo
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


        # ====================================================
        # TÍTULO
        # ====================================================
        titulo = (
            f"{id_acuerdo} · "
            f"{cliente_nombre} · "
            f"{pagadas}/{total_cuotas} pagadas"
        )


        if vencidas:

            titulo += (
                f" · {vencidas} vencida"
                f"{'s' if vencidas != 1 else ''}"
            )


        # ====================================================
        # EXPANDER
        # ====================================================
        with st.expander(
            titulo,
            expanded=(
                len(acuerdos) == 1
                or vencidas > 0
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


            # =================================================
            # PROGRESO
            # =================================================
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


            st.caption(
                f"{porcentaje}% del acuerdo pagado"
            )


            # =================================================
            # INFORMACIÓN
            # =================================================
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


            estado_acuerdo = (
                acuerdo.get(
                    "estado"
                )
                or ""
            )


            texto_info = (
                f"Caso: {rol_causa}"
                f" · Estado del acuerdo: "
                f"{estado_acuerdo}"
            )


            if acuerdo.get(
                "observaciones"
            ):

                texto_info += (
                    f" · "
                    f"{acuerdo['observaciones']}"
                )


            st.caption(
                texto_info
            )


            # =================================================
            # TABLA DE CUOTAS
            # =================================================
            dataframe = pd.DataFrame(
                cuotas_acuerdo
            )


            if not dataframe.empty:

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
                                valor or 0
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
                            "numero_cuota": "N°",
                            "fecha_vencimiento": "Vencimiento",
                            "monto_cuota": "Monto",
                            "monto_pagado": "Pagado",
                            "saldo_cuota": "Saldo",
                            "estado_calculado": "Estado",
                        }
                    ),
                    hide_index=True,
                    width="stretch"
                )


            else:

                st.info(
                    "Este acuerdo aún no tiene cuotas registradas."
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
                Define el monto, cantidad de cuotas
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
                "Primero debe registrar un cliente "
                "en «Clientes y expedientes»."
            )


        else:

            ids = {
                a["id_acuerdo"]
                for a in acuerdos
            }


            sugerido = next(
                (
                    f"AC_{n:03d}"
                    for n in range(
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
                    'Al crear el acuerdo, el sistema generará '
                    'automáticamente todas las cuotas según '
                    'el monto y cantidad seleccionados.'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


            with st.form(
                "nuevo_acuerdo"
            ):

                # =================================================
                # CLIENTE
                # =================================================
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


                # =================================================
                # DATOS PRINCIPALES
                # =================================================
                c1, c2, c3 = st.columns(
                    3
                )


                codigo = c1.text_input(
                    "Código del acuerdo *",
                    sugerido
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


                # =================================================
                # FECHAS Y CASO
                # =================================================
                f_acuerdo = c1.date_input(
                    "Fecha del acuerdo *",
                    hoy,
                    format="DD-MM-YYYY"
                )


                primera = c2.date_input(
                    "Vence la primera cuota *",
                    hoy,
                    format="DD-MM-YYYY"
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
                        "Información adicional del acuerdo"
                    )
                )


                crear = (
                    st.form_submit_button(
                        "Crear acuerdo y cuotas",
                        type="primary"
                    )
                )


            # =================================================
            # GUARDAR
            # =================================================
            if crear:

                errores = []


                codigo_limpio = (
                    codigo
                    .strip()
                    .upper()
                )


                # ---------------------------------------------
                # CLIENTE
                # ---------------------------------------------
                if not cliente:

                    errores.append(
                        (
                            "Cliente",
                            "Seleccione el cliente."
                        )
                    )


                # ---------------------------------------------
                # CÓDIGO
                # ---------------------------------------------
                if not codigo_limpio:

                    errores.append(
                        (
                            "Código",
                            "Indique el código del acuerdo."
                        )
                    )


                elif (
                    codigo_limpio
                    in ids
                ):

                    errores.append(
                        (
                            "Código",
                            "Ya existe un acuerdo con ese código."
                        )
                    )


                # ---------------------------------------------
                # MONTO
                # ---------------------------------------------
                if not monto:

                    errores.append(
                        (
                            "Monto",
                            (
                                "El monto acordado debe "
                                "ser mayor que 0."
                            )
                        )
                    )


                elif monto < n:

                    errores.append(
                        (
                            "Cuotas",
                            (
                                "El monto no alcanza para "
                                "ese número de cuotas."
                            )
                        )
                    )


                # ---------------------------------------------
                # FECHAS
                # ---------------------------------------------
                if primera < f_acuerdo:

                    errores.append(
                        (
                            "Vencimiento",
                            (
                                "La primera cuota no puede "
                                "vencer antes de la fecha "
                                "del acuerdo."
                            )
                        )
                    )


                # ---------------------------------------------
                # CASO
                # ---------------------------------------------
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
                        rol_causa=rol_limpio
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
                        caso[0][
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
                            caso[0][
                                "id_caso"
                            ]
                        )


                # =================================================
                # MOSTRAR ERRORES
                # =================================================
                if errores:

                    ui.errores(
                        errores
                    )


                # =================================================
                # INSERTAR
                # =================================================
                else:

                    try:

                        db.insertar(
                            "acuerdo_pago",
                            {
                                "id_acuerdo": (
                                    codigo_limpio
                                ),

                                "id_cliente": (
                                    clientes[
                                        cliente
                                    ]
                                ),

                                "id_caso": (
                                    id_caso
                                ),

                                "monto_acordado": (
                                    int(
                                        monto
                                    )
                                ),

                                "total_cuotas": (
                                    int(
                                        n
                                    )
                                ),

                                "fecha_acuerdo": (
                                    f_acuerdo
                                ),

                                "estado": (
                                    "Activo"
                                ),

                                "observaciones": (
                                    obs.strip()
                                    or None
                                ),
                            }
                        )


                        nuevas_cuotas = [
                            {
                                "id_acuerdo": (
                                    codigo_limpio
                                ),
                                **cuota,
                                "estado": (
                                    "Pendiente"
                                ),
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
