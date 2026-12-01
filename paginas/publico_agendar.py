"""
Reserva pública NU Abogados.

Utiliza únicamente:
- bloques_disponibles()
- agendar_reunion()

La página pública no consulta directamente
información privada de clientes.
"""

import calendar
from datetime import date, datetime, timedelta

import streamlit as st

from lib import db, ui
from lib.validaciones import MODALIDADES, normalizar_rut, validar_reserva


# ============================================================
# CONFIGURACIÓN
# ============================================================

VALOR_CONSULTA = "$30.000"
DIAS_DISPONIBILIDAD = 60

MESES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}

DIAS_SEMANA = [
    "Lun",
    "Mar",
    "Mié",
    "Jue",
    "Vie",
    "Sáb",
    "Dom",
]


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def convertir_fecha(valor):

    if isinstance(valor, datetime):
        return valor.date()

    if isinstance(valor, date):
        return valor

    return date.fromisoformat(
        str(valor)[:10]
    )


def primer_dia_mes(fecha):

    return date(
        fecha.year,
        fecha.month,
        1,
    )


def mes_anterior(fecha):

    if fecha.month == 1:

        return date(
            fecha.year - 1,
            12,
            1,
        )

    return date(
        fecha.year,
        fecha.month - 1,
        1,
    )


def mes_siguiente(fecha):

    if fecha.month == 12:

        return date(
            fecha.year + 1,
            1,
            1,
        )

    return date(
        fecha.year,
        fecha.month + 1,
        1,
    )


# ============================================================
# ESTILOS
# ============================================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');


html,
body,
[class*="css"] {
    font-family: 'Manrope', sans-serif;
}


/* =========================================================
   GENERAL
   ========================================================= */

.stApp {
    background:
        radial-gradient(
            circle at top right,
            rgba(212,175,106,.10),
            transparent 30%
        ),
        #F7F8FA;
}


section[data-testid="stSidebar"] {
    display: none;
}


[data-testid="stSidebarCollapsedControl"] {
    display: none;
}


header[data-testid="stHeader"] {
    background: transparent;
}


.block-container {
    max-width: 1380px;
    padding-top: 22px;
    padding-bottom: 55px;
    padding-left: 38px;
    padding-right: 38px;
}


/* =========================================================
   CABECERA
   ========================================================= */

.agenda-brand {
    font-size: 21px;
    font-weight: 800;
    color: #102A43;
    line-height: 1.1;
}


.agenda-brand span {
    color: #C59B52;
}


.agenda-sub {
    color: #8A94A6;
    font-size: 10px;
    margin-top: 4px;
    letter-spacing: .5px;
}


.agenda-step {
    text-align: right;
    color: #667085;
    font-size: 11px;
    line-height: 1.7;
    font-weight: 600;
}


.agenda-line {
    height: 1px;
    background: #E4E7EC;
    margin-top: 18px;
    margin-bottom: 30px;
}


/* =========================================================
   TÍTULOS
   ========================================================= */

.section-kicker {
    color: #B68C45;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.35px;
    margin-bottom: 7px;
}


.section-title {
    color: #101828;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 7px;
}


.section-text {
    color: #667085;
    font-size: 12px;
    line-height: 1.7;
    margin-bottom: 21px;
}


/* =========================================================
   CALENDARIO
   ========================================================= */

.calendar-month {
    color: #12263F;
    text-align: center;
    font-size: 19px;
    font-weight: 800;
    padding-top: 8px;
}


.calendar-day-name {
    color: #8A94A6;
    text-align: center;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: .6px;
    padding: 10px 0 7px 0;
}


.calendar-legend {
    color: #8A94A6;
    font-size: 10.5px;
    line-height: 1.6;
    margin-top: 15px;
}


.hours-heading {
    color: #12263F;
    font-size: 14px;
    font-weight: 800;
    margin-top: 22px;
    margin-bottom: 10px;
}


/* =========================================================
   BOTONES GENERALES
   ========================================================= */

div.stButton > button {
    border-radius: 10px !important;
    min-height: 42px;
    font-weight: 700 !important;
    transition: all .15s ease;
}


div.stButton > button:hover:not(:disabled) {
    transform: translateY(-1px);
}


/* Botón normal */
div.stButton > button[kind="secondary"] {
    background: #FFFFFF !important;
    border: 1px solid #D9DEE7 !important;
    color: #12263F !important;
}


div.stButton > button[kind="secondary"]:hover {
    background: #FFF9EC !important;
    border-color: #C59B52 !important;
    color: #9A742F !important;
}


/* Día u hora seleccionada */
div.stButton > button[kind="primary"] {
    background:
        linear-gradient(
            135deg,
            #B78C45 0%,
            #D4AF6A 100%
        ) !important;

    background-color: #C59B52 !important;
    border: 1px solid #C59B52 !important;
    color: #FFFFFF !important;
}


div.stButton > button[kind="primary"]:hover {
    background:
        linear-gradient(
            135deg,
            #A97F3B 0%,
            #C59B52 100%
        ) !important;

    border-color: #B78C45 !important;
    color: #FFFFFF !important;
}


/* Días sin horas */
div.stButton > button:disabled {
    background: #F7F8FA !important;
    border: 1px solid #EAECF0 !important;
    color: #B3BAC5 !important;
    opacity: 1 !important;
}


/* =========================================================
   PANEL SIN HORA SELECCIONADA
   ========================================================= */

.form-panel {
    background:
        linear-gradient(
            135deg,
            #12263F 0%,
            #183B5D 100%
        );

    border-radius: 18px;
    padding: 22px 24px;
    margin-bottom: 18px;
}


.form-panel-kicker {
    color: #DDBB76;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 1.2px;
    margin-bottom: 6px;
}


.form-panel-title {
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 800;
}


.form-panel-text {
    color: #C9D5DF;
    font-size: 11px;
    line-height: 1.6;
    margin-top: 5px;
}


/* =========================================================
   HORARIO SELECCIONADO
   ========================================================= */

.selected-box {
    background: #FFF9EC;
    border: 1px solid #E9D6A8;
    border-radius: 12px;
    padding: 15px 17px;
    margin-bottom: 18px;
}


.selected-label {
    color: #A9823B;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: .7px;
    margin-bottom: 4px;
}


.selected-value {
    color: #12263F;
    font-size: 13px;
    font-weight: 800;
}


/* =========================================================
   FORMULARIO
   ========================================================= */

div[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px;
}


div[data-baseweb="input"] > div {
    border-radius: 9px !important;
}


textarea {
    border-radius: 9px !important;
}


/* Focus inputs */
div[data-baseweb="input"] > div:focus-within {
    border-color: #C59B52 !important;
    box-shadow: 0 0 0 1px #C59B52 !important;
}


textarea:focus {
    border-color: #C59B52 !important;
    box-shadow: 0 0 0 1px #C59B52 !important;
}


/* =========================================================
   RADIO PRESENCIAL / ONLINE
   ========================================================= */

div[data-testid="stRadio"] input[type="radio"] {
    accent-color: #C59B52 !important;
}


div[data-testid="stRadio"]
[data-baseweb="radio"] > div:first-child {
    border-color: #C59B52 !important;
}


div[data-testid="stRadio"]
[data-baseweb="radio"]
div[aria-hidden="true"] {
    border-color: #C59B52 !important;
}


div[data-testid="stRadio"] svg {
    color: #C59B52 !important;
    fill: #C59B52 !important;
}


div[data-testid="stRadio"]
input:checked ~ div {
    border-color: #C59B52 !important;
}


div[data-testid="stRadio"]
input:checked + div {
    background-color: #C59B52 !important;
    border-color: #C59B52 !important;
}


/* =========================================================
   VALOR DE CONSULTA
   ========================================================= */

.price-box {
    background: #FFF9EC !important;
    border: 1px solid #E9D6A8 !important;
    border-radius: 11px;
    padding: 13px 15px;
    margin-top: 13px;
    margin-bottom: 15px;
}


.price-title {
    color: #12263F !important;
    font-size: 11px;
    font-weight: 800;
}


.price-text {
    color: #667085 !important;
    font-size: 10px;
    margin-top: 3px;
}


/* =========================================================
   BOTÓN CONFIRMAR REUNIÓN
   ========================================================= */

div[data-testid="stFormSubmitButton"] {
    width: 100%;
}


div[data-testid="stFormSubmitButton"] > button,
div[data-testid="stFormSubmitButton"] button,
form button[kind="primary"] {

    width: 100% !important;
    min-height: 46px !important;

    border-radius: 10px !important;

    background:
        linear-gradient(
            115deg,
            #B78C45 0%,
            #D4AF6A 100%
        ) !important;

    background-color: #C59B52 !important;

    border:
        1px solid #C59B52 !important;

    color:
        #FFFFFF !important;

    font-weight:
        800 !important;

    box-shadow:
        none !important;
}


div[data-testid="stFormSubmitButton"] > button:hover,
div[data-testid="stFormSubmitButton"] button:hover,
form button[kind="primary"]:hover {

    background:
        linear-gradient(
            115deg,
            #A97F3B 0%,
            #C59B52 100%
        ) !important;

    background-color:
        #B78C45 !important;

    border-color:
        #B78C45 !important;

    color:
        #FFFFFF !important;
}


div[data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
}


/* =========================================================
   CONFIRMACIÓN
   ========================================================= */

.success-card {
    background:
        linear-gradient(
            125deg,
            #0D2239 0%,
            #122E4D 55%,
            #173C60 100%
        );

    border-radius: 22px;
    padding: 36px;
    color: white;

    box-shadow:
        0 16px 40px
        rgba(18,38,63,.12);
}


.success-kicker {
    color: #DDBB76;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.3px;
    margin-bottom: 8px;
}


.success-title {
    color: white;
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 7px;
}


.success-text {
    color: #C9D5DF;
    font-size: 12px;
    line-height: 1.7;
}


.reservation-code {
    background: #FFF9EC;
    border: 1px solid #E7D09E;
    border-radius: 14px;
    padding: 18px;
    margin-top: 20px;
    margin-bottom: 20px;
}


.code-label {
    color: #A9823B;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 1px;
}


.code-value {
    color: #12263F;
    font-size: 24px;
    font-weight: 800;
    margin-top: 3px;
}


.summary-card {
    background: white;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px;
}


.summary-row {
    display: flex;
    justify-content: space-between;
    gap: 20px;
    padding: 12px 0;
    border-bottom: 1px solid #EAECF0;
}


.summary-row:last-child {
    border-bottom: none;
}


.summary-label {
    color: #667085;
    font-size: 11px;
}


.summary-value {
    color: #12263F;
    font-size: 11px;
    font-weight: 800;
    text-align: right;
}


/* =========================================================
   VOLVER AL INICIO
   ========================================================= */

.st-key-volver_inicio_top div[data-testid="stPageLink"] a {
    background: #FFFFFF !important;
    border: 1px solid #D9DEE7 !important;
    color: #12263F !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    font-weight: 700 !important;
    text-decoration: none !important;
    transition: all .15s ease !important;
}


.st-key-volver_inicio_top div[data-testid="stPageLink"] a:hover {
    background: #FFF9EC !important;
    border-color: #C59B52 !important;
    color: #A9823B !important;
    transform: translateY(-1px);
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media(max-width:900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
    }

}

</style>
""")


# ============================================================
# CABECERA
# ============================================================

logo, espacio, volver, paso = st.columns(
    [1.6, 2.2, 1.15, 2],
    vertical_alignment="center",
)


with logo:

    st.html("""
    <div class="agenda-brand">
        <span>NU</span> Abogados
    </div>

    <div class="agenda-sub">
        NAVARRO & URRA ABOGADOS
    </div>
    """)


with volver:

    with st.container(
        key="volver_inicio_top"
    ):

        st.page_link(
            "paginas/publico_inicio.py",
            label="Volver al inicio",
            icon=":material/arrow_back:",
            use_container_width=True,
        )


with paso:

    st.html("""
    <div class="agenda-step">
        PASO 1 Y 2 DE 3<br>
        Reuniones de 1 hora ·
        Lunes a viernes · 09:00 a 16:00 hrs.
    </div>
    """)


st.html(
    '<div class="agenda-line"></div>'
)


# ============================================================
# CONFIRMACIÓN
# ============================================================

if st.session_state.get(
    "reserva_ok"
):

    r = st.session_state.reserva_ok

    st.html("""
    <div class="success-card">

        <div class="success-kicker">
            RESERVA CONFIRMADA
        </div>

        <div class="success-title">
            Tu reunión está agendada
        </div>

        <div class="success-text">
            Guarda este resumen.
            El horario ya quedó reservado para ti.
        </div>

    </div>
    """)

    st.html(
        f"""
        <div class="reservation-code">

            <div class="code-label">
                N° DE RESERVA
            </div>

            <div class="code-value">
                {r["codigo"]}
            </div>

        </div>
        """
    )

    st.html(
        f"""
        <div class="summary-card">

            <div class="summary-row">

                <div class="summary-label">
                    Fecha
                </div>

                <div class="summary-value">
                    {ui.fecha_larga(r["fecha"])}
                </div>

            </div>

            <div class="summary-row">

                <div class="summary-label">
                    Horario
                </div>

                <div class="summary-value">
                    {ui.hora(r["inicio"])}
                    a
                    {ui.hora(r["fin"])}
                </div>

            </div>

            <div class="summary-row">

                <div class="summary-label">
                    Modalidad
                </div>

                <div class="summary-value">
                    {str(r["modalidad"]).capitalize()}
                </div>

            </div>

            <div class="summary-row">

                <div class="summary-label">
                    A nombre de
                </div>

                <div class="summary-value">
                    {r.get("nombre", "")}
                </div>

            </div>

        </div>
        """
    )

    st.html(
        "<div style='height:18px'></div>"
    )

    st.info(
        "Si necesitas cambiar o cancelar tu hora, "
        "comunícate directamente con el estudio "
        "e indica tu número de reserva."
    )

    c1, c2 = st.columns(2)

    with c1:

        st.page_link(
            "paginas/publico_inicio.py",
            label="Volver al inicio",
            icon=":material/home:",
            use_container_width=True,
        )

    with c2:

        if st.button(
            "Agendar otra reunión",
            type="primary",
            use_container_width=True,
        ):

            del st.session_state.reserva_ok

            st.session_state.pop(
                "fecha_seleccionada",
                None,
            )

            st.session_state.pop(
                "bloque_seleccionado",
                None,
            )

            st.rerun()

    st.stop()


# ============================================================
# CONSULTAR DISPONIBILIDAD
# ============================================================

hoy = date.today()

hasta = (
    hoy
    + timedelta(
        days=DIAS_DISPONIBILIDAD
    )
)


try:

    bloques = db.rpc(
        "bloques_disponibles",
        {
            "p_desde": hoy,
            "p_hasta": hasta,
        },
    )

except Exception:

    st.error(
        "No se pudo cargar la disponibilidad. "
        "Intente nuevamente en unos minutos."
    )

    st.stop()


bloques = bloques or []


# ============================================================
# AGRUPAR BLOQUES POR FECHA
# ============================================================

por_fecha = {}


for bloque_db in bloques:

    fecha = convertir_fecha(
        bloque_db["fecha"]
    )

    por_fecha.setdefault(
        fecha,
        [],
    ).append(
        bloque_db
    )


for fecha in por_fecha:

    por_fecha[fecha].sort(
        key=lambda b: str(
            b["hora_inicio"]
        )
    )


# ============================================================
# CONFIGURAR MES
# ============================================================

mes_minimo = primer_dia_mes(
    hoy
)

mes_maximo = primer_dia_mes(
    hasta
)


if "mes_calendario" not in st.session_state:

    if bloques:

        primera_fecha = min(
            por_fecha.keys()
        )

        st.session_state.mes_calendario = (
            primer_dia_mes(
                primera_fecha
            )
        )

    else:

        st.session_state.mes_calendario = (
            mes_minimo
        )


mes_actual = (
    st.session_state.mes_calendario
)


# ============================================================
# FECHA SELECCIONADA
# ============================================================

fecha_seleccionada = (
    st.session_state.get(
        "fecha_seleccionada"
    )
)


fechas_del_mes = sorted(
    [
        fecha
        for fecha in por_fecha

        if (
            fecha.year == mes_actual.year
            and
            fecha.month == mes_actual.month
        )
    ]
)


if (
    fecha_seleccionada is None
    or fecha_seleccionada not in por_fecha
    or fecha_seleccionada.year != mes_actual.year
    or fecha_seleccionada.month != mes_actual.month
):

    if fechas_del_mes:

        st.session_state[
            "fecha_seleccionada"
        ] = fechas_del_mes[0]

    else:

        st.session_state[
            "fecha_seleccionada"
        ] = None


fecha_seleccionada = (
    st.session_state.get(
        "fecha_seleccionada"
    )
)


# ============================================================
# CONTENIDO PRINCIPAL
# ============================================================

col_calendario, col_formulario = st.columns(
    [1.25, .85],
    gap="large",
)


# ============================================================
# PASO 1 — CALENDARIO
# ============================================================

with col_calendario:

    st.html("""
    <div class="section-kicker">
        DISPONIBILIDAD
    </div>

    <div class="section-title">
        1. Elige un horario
    </div>

    <div class="section-text">
        Selecciona una fecha del calendario
        para revisar sus horas disponibles.
    </div>
    """)

    with st.container(
        border=True
    ):

        # ====================================================
        # NAVEGACIÓN MES
        # ====================================================

        nav1, nav2, nav3 = st.columns(
            [1, 4, 1]
        )


        with nav1:

            if st.button(
                "‹",
                key="mes_anterior",
                disabled=(
                    mes_actual
                    <= mes_minimo
                ),
                use_container_width=True,
            ):

                st.session_state[
                    "mes_calendario"
                ] = mes_anterior(
                    mes_actual
                )

                st.session_state.pop(
                    "bloque_seleccionado",
                    None,
                )

                st.rerun()


        with nav2:

            st.html(
                f"""
                <div class="calendar-month">
                    {MESES[mes_actual.month]}
                    {mes_actual.year}
                </div>
                """
            )


        with nav3:

            if st.button(
                "›",
                key="mes_siguiente",
                disabled=(
                    mes_actual
                    >= mes_maximo
                ),
                use_container_width=True,
            ):

                st.session_state[
                    "mes_calendario"
                ] = mes_siguiente(
                    mes_actual
                )

                st.session_state.pop(
                    "bloque_seleccionado",
                    None,
                )

                st.rerun()


        # ====================================================
        # DÍAS DE LA SEMANA
        # ====================================================

        encabezados = st.columns(7)


        for i, nombre in enumerate(
            DIAS_SEMANA
        ):

            with encabezados[i]:

                st.html(
                    f"""
                    <div class="calendar-day-name">
                        {nombre}
                    </div>
                    """
                )


        # ====================================================
        # CALENDARIO
        # ====================================================

        calendario = calendar.Calendar(
            firstweekday=0
        )


        semanas = (
            calendario.monthdayscalendar(
                mes_actual.year,
                mes_actual.month,
            )
        )


        for semana in semanas:

            columnas = st.columns(7)


            for indice, numero_dia in enumerate(
                semana
            ):

                with columnas[indice]:

                    if numero_dia == 0:

                        st.write("")

                        continue


                    fecha_dia = date(
                        mes_actual.year,
                        mes_actual.month,
                        numero_dia,
                    )


                    bloques_dia = (
                        por_fecha.get(
                            fecha_dia,
                            [],
                        )
                    )


                    disponible = (
                        len(bloques_dia)
                        > 0
                    )


                    seleccionada = (
                        fecha_dia
                        == fecha_seleccionada
                    )


                    if disponible:

                        if st.button(
                            str(numero_dia),
                            key=(
                                f"dia_"
                                f"{fecha_dia.isoformat()}"
                            ),
                            type=(
                                "primary"
                                if seleccionada
                                else "secondary"
                            ),
                            use_container_width=True,
                        ):

                            st.session_state[
                                "fecha_seleccionada"
                            ] = fecha_dia

                            st.session_state.pop(
                                "bloque_seleccionado",
                                None,
                            )

                            st.rerun()


                        cantidad = len(
                            bloques_dia
                        )


                        st.caption(
                            f"{cantidad} "
                            f"{'hora' if cantidad == 1 else 'horas'}"
                        )


                    else:

                        st.button(
                            str(numero_dia),
                            key=(
                                "no_disponible_"
                                f"{fecha_dia.isoformat()}"
                            ),
                            disabled=True,
                            use_container_width=True,
                        )

                        st.caption(
                            "Sin horas"
                        )


        st.html("""
        <div class="calendar-legend">
            Los días destacados en dorado tienen
            horarios disponibles para reservar.
        </div>
        """)


        # ====================================================
        # HORARIOS
        # ====================================================

        if fecha_seleccionada:

            st.html(
                f"""
                <div class="hours-heading">
                    Horarios disponibles ·
                    {ui.fecha_larga(fecha_seleccionada)}
                </div>
                """
            )


            bloques_dia = (
                por_fecha.get(
                    fecha_seleccionada,
                    [],
                )
            )


            if bloques_dia:

                columnas_horas = (
                    st.columns(2)
                )


                for i, b in enumerate(
                    bloques_dia
                ):

                    seleccionado = (
                        st.session_state.get(
                            "bloque_seleccionado"
                        )
                        is not None

                        and

                        str(
                            st.session_state[
                                "bloque_seleccionado"
                            ]["id_bloque"]
                        )

                        ==

                        str(
                            b["id_bloque"]
                        )
                    )


                    texto_hora = (
                        f"{ui.hora(b['hora_inicio'])}"
                        f" – "
                        f"{ui.hora(b['hora_fin'])}"
                    )


                    with columnas_horas[
                        i % 2
                    ]:

                        if st.button(
                            texto_hora,
                            key=(
                                "hora_"
                                f"{b['id_bloque']}"
                            ),
                            type=(
                                "primary"
                                if seleccionado
                                else "secondary"
                            ),
                            use_container_width=True,
                        ):

                            st.session_state[
                                "bloque_seleccionado"
                            ] = b

                            st.rerun()


        elif not bloques:

            st.info(
                "Actualmente no hay horarios "
                "disponibles para reservar."
            )


# ============================================================
# PASO 2 — DATOS DEL CLIENTE
# ============================================================

with col_formulario:

    st.html("""
    <div class="section-kicker">
        DATOS DE RESERVA
    </div>

    <div class="section-title">
        2. Tus datos
    </div>

    <div class="section-text">
        Completa la información necesaria
        para reservar tu reunión con el estudio.
    </div>
    """)


    bloque = (
        st.session_state.get(
            "bloque_seleccionado"
        )
    )


    # ========================================================
    # SIN HORA SELECCIONADA
    # ========================================================

    if not bloque:

        st.html("""
        <div class="form-panel">

            <div class="form-panel-kicker">
                SELECCIONA UNA HORA
            </div>

            <div class="form-panel-title">
                Aún no has elegido un horario
            </div>

            <div class="form-panel-text">
                Selecciona primero una fecha
                y luego una de las horas
                disponibles del calendario.
            </div>

        </div>
        """)


    # ========================================================
    # FORMULARIO
    # ========================================================

    else:

        st.html(
            f"""
            <div class="selected-box">

                <div class="selected-label">
                    HORARIO SELECCIONADO
                </div>

                <div class="selected-value">
                    {ui.fecha_larga(bloque["fecha"])}
                    ·
                    {ui.hora(bloque["hora_inicio"])}
                    a
                    {ui.hora(bloque["hora_fin"])}
                </div>

            </div>
            """
        )


        with st.form(
            "reserva",
            clear_on_submit=False,
        ):

            rut = st.text_input(
                "RUT *",
                placeholder="12345678-9",
                help=(
                    "Ingrese su RUT sin puntos "
                    "y con guion."
                ),
            )


            nombre = st.text_input(
                "Nombre completo *",
                placeholder=(
                    "Nombre y apellido"
                ),
            )


            c1, c2 = st.columns(2)


            telefono = c1.text_input(
                "Teléfono *",
                placeholder=(
                    "+56 9 1234 5678"
                ),
            )


            email = c2.text_input(
                "Correo *",
                placeholder=(
                    "nombre@correo.cl"
                ),
            )


            modalidad = st.radio(
                "Modalidad *",
                MODALIDADES,
                horizontal=True,
                format_func=str.capitalize,
            )


            motivo = st.text_area(
                "Motivo de la consulta *",
                placeholder=(
                    "Cuéntanos brevemente tu caso "
                    "(máximo 500 caracteres)"
                ),
                max_chars=500,
                height=110,
            )


            st.html(
                f"""
                <div class="price-box">

                    <div class="price-title">
                        Valor de la consulta:
                        {VALOR_CONSULTA}
                    </div>

                    <div class="price-text">
                        El pago se realiza
                        mediante transferencia.
                    </div>

                </div>
                """
            )


            enviar = (
                st.form_submit_button(
                    "Confirmar reunión",
                    type="primary",
                    use_container_width=True,
                )
            )


            st.caption(
                "No necesitas crear una cuenta. "
                "Al confirmar, el horario quedará "
                "reservado para ti."
            )


        # ====================================================
        # PROCESAR RESERVA
        # ====================================================

        if enviar:

            datos = {

                "id_bloque":
                    bloque["id_bloque"],

                "rut":
                    normalizar_rut(rut),

                "nombre_completo":
                    nombre.strip(),

                "telefono":
                    telefono.strip(),

                "email":
                    email.strip(),

                "modalidad":
                    modalidad,

                "motivo":
                    motivo.strip(),
            }


            errs = validar_reserva(
                datos
            )


            if errs:

                ui.errores(
                    errs
                )


            else:

                try:

                    codigo = db.rpc(
                        "agendar_reunion",
                        {
                            "p_id_bloque":
                                datos[
                                    "id_bloque"
                                ],

                            "p_rut":
                                datos[
                                    "rut"
                                ],

                            "p_nombre":
                                datos[
                                    "nombre_completo"
                                ],

                            "p_telefono":
                                datos[
                                    "telefono"
                                ],

                            "p_email":
                                datos[
                                    "email"
                                ],

                            "p_modalidad":
                                datos[
                                    "modalidad"
                                ],

                            "p_motivo":
                                datos[
                                    "motivo"
                                ],
                        },
                    )


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )


                else:

                    st.session_state[
                        "reserva_ok"
                    ] = {

                        "codigo":
                            codigo,

                        "fecha":
                            bloque[
                                "fecha"
                            ],

                        "inicio":
                            bloque[
                                "hora_inicio"
                            ],

                        "fin":
                            bloque[
                                "hora_fin"
                            ],

                        "modalidad":
                            modalidad,

                        "nombre":
                            datos[
                                "nombre_completo"
                            ],
                    }


                    st.session_state.pop(
                        "bloque_seleccionado",
                        None,
                    )


                    st.rerun()
