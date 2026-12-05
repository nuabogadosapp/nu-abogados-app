import calendar
import json
import re
from datetime import date

import streamlit as st
import streamlit.components.v1 as components

from lib import db, ui
from lib.validaciones import (
    ESTADOS_EVENTO,
    MODALIDADES,
    TIPOS_EVENTO,
    validar_evento,
)


# ============================================================
# USUARIO Y FECHA
# ============================================================

ui.requiere_abogado()

hoy = date.today()


# ============================================================
# ESTADO DEL CALENDARIO
# ============================================================

if "evento_mes" not in st.session_state:
    st.session_state.evento_mes = hoy.replace(day=1)

if "evento_dia" not in st.session_state:
    st.session_state.evento_dia = hoy


# ============================================================
# FUNCIONES DEL CALENDARIO
# ============================================================

def mes_anterior(fecha):

    if fecha.month == 1:

        return date(
            fecha.year - 1,
            12,
            1
        )

    return date(
        fecha.year,
        fecha.month - 1,
        1
    )


def mes_siguiente(fecha):

    if fecha.month == 12:

        return date(
            fecha.year + 1,
            1,
            1
        )

    return date(
        fecha.year,
        fecha.month + 1,
        1
    )


# ============================================================
# COPIAR INFORMACIÓN DEL EVENTO
# ============================================================

def boton_copiar(
    texto: str,
    clave: str
):
    """
    Muestra solo el botón pequeño con icono de copiar.
    El mensaje queda oculto.
    """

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
                title="Copiar información"
                aria-label="Copiar información"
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

                    await navigator.clipboard.writeText(texto);

                }} catch (error) {{

                    const area =
                        document.createElement("textarea");

                    area.value = texto;

                    area.style.position = "fixed";
                    area.style.opacity = "0";

                    document.body.appendChild(area);

                    area.focus();
                    area.select();

                    document.execCommand("copy");

                    document.body.removeChild(area);
                }}

                const boton =
                    document.getElementById(
                        "copy_{clave_limpia}"
                    );

                boton.style.background = "#ECFDF3";
                boton.style.borderColor = "#ABEFC6";

                setTimeout(() => {{

                    boton.style.background = "#FFFFFF";
                    boton.style.borderColor = "#E4E7EC";

                }}, 900);
            }}
        </script>
        """,
        height=44,
        width=52
    )


def texto_evento_cliente(
    evento: dict
) -> str:
    """
    Genera el mensaje completo que se copia
    al portapapeles.
    """

    caso = (
        evento.get(
            "caso"
        )
        or {}
    )

    cliente_data = (
        caso.get(
            "cliente"
        )
        or {}
    )

    cliente = (
        cliente_data.get(
            "nombre_completo"
        )
        or "cliente"
    )

    rol = (
        caso.get(
            "rol_causa"
        )
        or "Sin rol asociado"
    )

    tipo = (
        str(
            evento.get(
                "tipo_evento"
            )
            or "evento"
        )
        .replace(
            "_",
            " "
        )
        .capitalize()
    )

    fecha_evento = ui.fecha_corta(
        evento.get(
            "fecha"
        )
    )

    hora_evento = ui.hora(
        evento.get(
            "hora"
        )
    )

    modalidad = (
        str(
            evento.get(
                "modalidad"
            )
            or ""
        )
        .strip()
        .capitalize()
    )

    lugar = (
        evento.get(
            "lugar"
        )
        or ""
    ).strip()

    acceso = (
        evento.get(
            "enlace"
        )
        or ""
    ).strip()

    descripcion = (
        evento.get(
            "descripcion"
        )
        or ""
    ).strip()


    lineas = [
        f"Estimado/a {cliente}:",
        "",
        (
            "Le comparto la información "
            f"de su {tipo.lower()}:"
        ),
        "",
        f"Tipo de evento: {tipo}",
        f"Causa: {rol}",
        f"Fecha: {fecha_evento}",
    ]


    if hora_evento:

        lineas.append(
            f"Hora: {hora_evento} hrs."
        )


    if modalidad:

        lineas.append(
            f"Modalidad: {modalidad}"
        )


    if lugar:

        lineas.append(
            f"Tribunal / lugar: {lugar}"
        )


    if acceso:

        lineas.append(
            f"Acceso online: {acceso}"
        )


    if descripcion:

        lineas.extend(
            [
                "",
                f"Descripción: {descripcion}",
            ]
        )


    lineas.extend(
        [
            "",
            "Saludos,",
            "NU Abogados",
        ]
    )


    return "\n".join(
        lineas
    )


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
   CONTENIDO PRINCIPAL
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

.st-key-evento_calendario,
.st-key-evento_detalle,
.st-key-evento_estado,
.st-key-evento_registro {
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
   CALENDARIO
   ========================================================= */

.calendar-month-title {
    text-align: center;

    color: #12263F;

    font-size: 20px;

    font-weight: 800;

    padding-top: 7px;
}

.calendar-weekday {
    text-align: center;

    color: #667085;

    font-size: 12px;

    font-weight: 700;

    padding: 8px 0;
}

.st-key-evento_calendario div[data-testid="stButton"] button {
    width: 100%;

    min-height: 58px;

    border-radius: 10px;

    font-size: 13px;

    font-weight: 700;
}


/* =========================================================
   AVISO
   ========================================================= */

.event-note {
    background: #F7F9FC;

    border: 1px solid #E4E7EC;

    border-left: 4px solid #D4AF6A;

    border-radius: 12px;

    padding: 13px 15px;

    color: #667085;

    font-size: 13px;

    line-height: 1.6;

    margin-top: 16px;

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
div[data-testid="stDateInput"] input,
div[data-testid="stTimeInput"] input {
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
   BOTÓN PRINCIPAL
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


/* =========================================================
   ALERTAS
   ========================================================= */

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
        AGENDA JURÍDICA
    </div>

    <div class="page-title">
        Audiencias y fechas
    </div>

    <div class="page-description">
        Registra audiencias, plazos y fechas importantes de cada caso.
        Los eventos aparecerán también en el panel principal.
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# OBTENER EVENTOS
# ============================================================

eventos = db.leer(
    "evento_legal",
    "*,caso(rol_causa,cliente(nombre_completo))",
    orden="fecha"
)


# ============================================================
# PESTAÑAS
# ============================================================

t_calendario, t_nuevo = st.tabs(
    [
        "Calendario",
        "Registrar evento",
    ]
)


# ============================================================
# CALENDARIO
# ============================================================

with t_calendario:

    with st.container(
        key="evento_calendario"
    ):

        st.markdown(
            """
            <div class="card-title">
                Calendario jurídico
            </div>

            <div class="card-subtitle">
                Selecciona un día para revisar audiencias,
                plazos y fechas importantes.
            </div>
            """,
            unsafe_allow_html=True
        )


        mes_actual = (
            st.session_state.evento_mes
        )


        # ====================================================
        # NAVEGACIÓN DEL MES
        # ====================================================

        nav1, nav2, nav3 = st.columns(
            [1, 3, 1]
        )


        with nav1:

            if st.button(
                "← Mes anterior",
                key="evento_mes_anterior",
                use_container_width=True
            ):

                nuevo_mes = mes_anterior(
                    mes_actual
                )

                st.session_state.evento_mes = (
                    nuevo_mes
                )

                st.session_state.evento_dia = (
                    nuevo_mes
                )

                st.rerun()


        with nav2:

            nombre_mes = (
                ui.MESES[
                    mes_actual.month - 1
                ]
            )


            st.markdown(
                (
                    '<div class="calendar-month-title">'
                    f'{nombre_mes.capitalize()} '
                    f'{mes_actual.year}'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


        with nav3:

            if st.button(
                "Mes siguiente →",
                key="evento_mes_siguiente",
                use_container_width=True
            ):

                nuevo_mes = mes_siguiente(
                    mes_actual
                )

                st.session_state.evento_mes = (
                    nuevo_mes
                )

                st.session_state.evento_dia = (
                    nuevo_mes
                )

                st.rerun()


        st.write("")


        # ====================================================
        # NOMBRES DE LOS DÍAS
        # ====================================================

        nombres_dias = [
            "Lun",
            "Mar",
            "Mié",
            "Jue",
            "Vie",
            "Sáb",
            "Dom",
        ]


        cabecera_dias = st.columns(
            7
        )


        for i, nombre in enumerate(
            nombres_dias
        ):

            with cabecera_dias[i]:

                st.markdown(
                    (
                        '<div class="calendar-weekday">'
                        f'{nombre}'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


        # ====================================================
        # MATRIZ DEL MES
        # ====================================================

        calendario = calendar.Calendar(
            firstweekday=0
        )


        semanas = (
            calendario.monthdatescalendar(
                mes_actual.year,
                mes_actual.month
            )
        )


        for semana in semanas:

            columnas = st.columns(
                7
            )


            for indice, dia in enumerate(
                semana
            ):

                with columnas[indice]:

                    if (
                        dia.month
                        != mes_actual.month
                    ):

                        st.markdown(
                            (
                                "<div "
                                "style='height:58px;'>"
                                "</div>"
                            ),
                            unsafe_allow_html=True
                        )

                        continue


                    eventos_dia_calendario = [
                        e
                        for e in eventos
                        if ui.a_date(
                            e[
                                "fecha"
                            ]
                        ) == dia
                    ]


                    cantidad = len(
                        eventos_dia_calendario
                    )


                    if cantidad:

                        texto_dia = (
                            f"{dia.day} · "
                            f"{cantidad} evento"
                            f"{'s' if cantidad != 1 else ''}"
                        )

                    else:

                        texto_dia = (
                            str(
                                dia.day
                            )
                        )


                    seleccionado = (
                        dia
                        == st.session_state.evento_dia
                    )


                    if st.button(
                        texto_dia,
                        key=(
                            f"evento_cal_"
                            f"{dia.isoformat()}"
                        ),
                        type=(
                            "primary"
                            if seleccionado
                            else "secondary"
                        ),
                        use_container_width=True
                    ):

                        st.session_state.evento_dia = (
                            dia
                        )

                        st.rerun()


        st.markdown(
            """
            <div class="event-note">
                Los días que muestran eventos contienen audiencias,
                plazos u otras fechas importantes asociadas a los casos.
            </div>
            """,
            unsafe_allow_html=True
        )


    # ========================================================
    # DETALLE DEL DÍA
    # ========================================================

    dia_seleccionado = (
        st.session_state.evento_dia
    )


    eventos_dia = [
        e
        for e in eventos
        if ui.a_date(
            e[
                "fecha"
            ]
        ) == dia_seleccionado
    ]


    with st.container(
        key="evento_detalle"
    ):

        st.markdown(
            (
                '<div class="card-title">'
                'Eventos del '
                f'{ui.fecha_larga(dia_seleccionado)}'
                '</div>'

                '<div class="card-subtitle">'
                'Audiencias, plazos y fechas importantes '
                'del día seleccionado.'
                '</div>'
            ),
            unsafe_allow_html=True
        )


        ui.tabla(
            [
                {
                    "hora":
                        ui.hora(
                            e[
                                "hora"
                            ]
                        ),

                    "tipo":
                        (
                            e[
                                "tipo_evento"
                            ]
                            .replace(
                                "_",
                                " "
                            )
                        ),

                    "rol":
                        (
                            e[
                                "caso"
                            ][
                                "rol_causa"
                            ]
                        ),

                    "cliente":
                        (
                            e[
                                "caso"
                            ][
                                "cliente"
                            ][
                                "nombre_completo"
                            ]
                        ),

                    "modalidad":
                        (
                            e[
                                "modalidad"
                            ]
                            or ""
                        ),

                    "lugar":
                        (
                            e[
                                "lugar"
                            ]
                            or e[
                                "enlace"
                            ]
                            or ""
                        ),

                    "estado":
                        (
                            e[
                                "estado"
                            ]
                        ),
                }

                for e
                in eventos_dia
            ],
            {
                "hora":
                    "Hora",

                "tipo":
                    "Tipo",

                "rol":
                    "Rol",

                "cliente":
                    "Cliente",

                "modalidad":
                    "Modalidad",

                "lugar":
                    "Lugar / acceso",

                "estado":
                    "Estado",
            },
            vacio=(
                "No hay audiencias ni fechas "
                "importantes programadas para este día."
            )
        )


        # ====================================================
        # COPIAR INFORMACIÓN PARA EL CLIENTE
        # ====================================================

        if eventos_dia:

            st.caption(
                "Copiar información para enviar al cliente"
            )


            for evento in eventos_dia:

                caso_evento = (
                    evento.get(
                        "caso"
                    )
                    or {}
                )

                cliente_evento = (
                    caso_evento.get(
                        "cliente"
                    )
                    or {}
                )

                nombre_cliente = (
                    cliente_evento.get(
                        "nombre_completo"
                    )
                    or "Cliente"
                )

                tipo_evento = (
                    str(
                        evento.get(
                            "tipo_evento"
                        )
                        or "evento"
                    )
                    .replace(
                        "_",
                        " "
                    )
                    .capitalize()
                )

                hora_evento = ui.hora(
                    evento.get(
                        "hora"
                    )
                )

                hora_mostrar = (
                    hora_evento
                    or "Sin hora"
                )


                (
                    col_info,
                    col_copiar,
                ) = st.columns(
                    [12, 1],
                    vertical_alignment="center"
                )


                with col_info:

                    st.caption(
                        (
                            f"{hora_mostrar} · "
                            f"{tipo_evento} · "
                            f"{nombre_cliente}"
                        )
                    )


                with col_copiar:

                    boton_copiar(
                        texto_evento_cliente(
                            evento
                        ),
                        (
                            "evento_"
                            f"{evento['id_evento']}"
                        )
                    )


    # ========================================================
    # CAMBIAR ESTADO
    # ========================================================

    if eventos_dia:

        with st.container(
            key="evento_estado"
        ):

            st.markdown(
                """
                <div class="card-title">
                    Actualizar evento
                </div>

                <div class="card-subtitle">
                    Cambia el estado de una audiencia,
                    plazo o fecha importante.
                </div>
                """,
                unsafe_allow_html=True
            )


            etiquetas = {
                (
                    f"{ui.hora(e['hora'])}"
                    f" · "
                    f"{e['tipo_evento'].replace('_', ' ')}"
                    f" · "
                    f"{e['caso']['rol_causa']}"
                ):
                    e

                for e
                in eventos_dia
            }


            with st.form(
                "estado_evento"
            ):

                c1, c2 = st.columns(
                    [3, 1]
                )


                sel = c1.selectbox(
                    "Evento",
                    list(
                        etiquetas
                    )
                )


                nuevo = c2.selectbox(
                    "Nuevo estado",
                    ESTADOS_EVENTO
                )


                actualizar = (
                    st.form_submit_button(
                        "Guardar estado",
                        type="primary"
                    )
                )


            if actualizar:

                try:

                    db.actualizar(
                        "evento_legal",
                        "id_evento",
                        etiquetas[
                            sel
                        ][
                            "id_evento"
                        ],
                        {
                            "estado":
                                nuevo
                        }
                    )


                    st.success(
                        "Estado actualizado."
                    )


                    st.rerun()


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )


# ============================================================
# REGISTRAR EVENTO
# ============================================================

with t_nuevo:

    with st.container(
        key="evento_registro"
    ):

        st.markdown(
            """
            <div class="card-title">
                Registrar audiencia o fecha importante
            </div>

            <div class="card-subtitle">
                Registra audiencias, plazos y fechas importantes
                asociadas a un caso.
            </div>
            """,
            unsafe_allow_html=True
        )


        casos = (
            ui.opciones_casos(
                solo_activos=True
            )
        )


        if not casos:

            st.info(
                (
                    "Primero cree un caso activo "
                    "en «Casos»."
                )
            )


        else:

            # =================================================
            # CAMPOS QUE MODIFICAN EL FORMULARIO
            # =================================================

            c1, c2 = st.columns(
                2
            )


            tipo = c1.selectbox(
                "Tipo de evento *",
                TIPOS_EVENTO,
                format_func=lambda t: (
                    t.replace(
                        "_",
                        " "
                    ).capitalize()
                )
            )


            modalidad = c2.selectbox(
                "Modalidad",
                [
                    None
                ]
                + MODALIDADES,
                format_func=lambda m: (
                    "No aplica"
                    if m is None
                    else m.capitalize()
                )
            )


            # =================================================
            # FORMULARIO
            # =================================================

            with st.form(
                "evento",
                clear_on_submit=True
            ):

                caso = st.selectbox(
                    "Caso *",
                    list(
                        casos
                    ),
                    index=None,
                    placeholder=(
                        "Seleccione el caso"
                    )
                )


                c3, c4 = st.columns(
                    2
                )


                fecha = c3.date_input(
                    "Fecha *",
                    hoy,
                    min_value=hoy,
                    format="DD-MM-YYYY"
                )


                hora = c4.time_input(
                    (
                        "Hora *"
                        if tipo
                        == "audiencia"
                        else "Hora"
                    ),
                    value=None,
                    step=900
                )


                # =============================================
                # LUGAR / TRIBUNAL
                # =============================================

                lugar = st.text_input(
                    (
                        "Lugar (tribunal y sala) *"
                        if modalidad
                        == "presencial"
                        else "Lugar (tribunal y sala)"
                    ),
                    placeholder=(
                        "Ej.: Juzgado de Letras de Vallenar · Sala 2"
                    ),
                    help=(
                        "Si el evento es online, también puedes "
                        "indicar el tribunal o una referencia."
                    )
                )


                # =============================================
                # ACCESO ONLINE
                # =============================================

                enlace = st.text_area(
                    (
                        "Acceso online "
                        "(enlace, ID, código o instrucciones) *"
                        if modalidad
                        == "online"
                        else "Acceso online"
                    ),
                    placeholder=(
                        "Ej.: meet.google.com/... · "
                        "ID 874 3321 4567 · "
                        "Código 458721 · Clave 1234"
                    ),
                    height=95,
                    disabled=(
                        modalidad
                        != "online"
                    ),
                    help=(
                        "Puedes ingresar un enlace, ID de reunión, "
                        "código, clave o instrucciones de acceso."
                    )
                )


                desc = st.text_area(
                    "Descripción",
                    placeholder=(
                        "Información adicional "
                        "del evento..."
                    )
                )


                guardar = (
                    st.form_submit_button(
                        "Guardar evento",
                        type="primary"
                    )
                )


            # =================================================
            # GUARDAR
            # =================================================

            if guardar:

                d = {
                    "id_caso":
                        casos.get(
                            caso
                        ),

                    "tipo_evento":
                        tipo,

                    "fecha":
                        fecha,

                    "hora":
                        hora,

                    "modalidad":
                        modalidad,

                    "lugar":
                        (
                            lugar.strip()
                            or None
                        ),

                    "enlace":
                        (
                            (
                                enlace.strip()
                                or None
                            )
                            if modalidad
                            == "online"
                            else None
                        ),

                    "descripcion":
                        (
                            desc.strip()
                            or None
                        ),
                }


                errs = validar_evento(
                    d
                )


                if fecha < hoy:

                    errs.append(
                        (
                            "Fecha",
                            (
                                "La fecha no puede "
                                "ser anterior a hoy"
                            ),
                        )
                    )


                if errs:

                    ui.errores(
                        errs
                    )


                else:

                    try:

                        db.insertar(
                            "evento_legal",
                            d
                        )


                        st.success(
                            (
                                f"{tipo.replace('_', ' ').capitalize()} "
                                f"registrada para el "
                                f"{ui.fecha_larga(fecha)}. "
                                "Ya aparecerá en el calendario "
                                "y en el panel principal."
                            )
                        )


                        st.session_state.evento_mes = (
                            fecha.replace(
                                day=1
                            )
                        )


                        st.session_state.evento_dia = (
                            fecha
                        )


                        st.rerun()


                    except Exception as e:

                        st.error(
                            db.mensaje_error(
                                e
                            )
                        )
