from datetime import date
import hashlib
import hmac
import json
import re

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from cryptography.fernet import Fernet, InvalidToken

from lib import db, ui
from lib.validaciones import (
    TIPOS_SEGUIMIENTO,
    normalizar_rut,
    validar_cliente,
)


# ============================================================
# USUARIO
# ============================================================

u = ui.requiere_abogado()


# ============================================================
# SEGURIDAD CLAVEÚNICA
# ============================================================

def obtener_secreto_seguridad(nombre: str) -> str:
    """Obtiene un valor de [seguridad] en Streamlit Secrets."""

    try:
        return str(
            st.secrets["seguridad"][nombre]
        ).strip()

    except Exception:
        return ""


def seguridad_clave_unica_configurada() -> bool:
    """Indica si existen los secretos necesarios para cifrar y revelar."""

    return bool(
        obtener_secreto_seguridad("clave_cifrado")
        and obtener_secreto_seguridad("hash_clave_maestra")
    )


def cifrar_clave_unica(clave_unica: str) -> str:
    """Cifra la ClaveÚnica antes de enviarla a Supabase."""

    clave_cifrado = obtener_secreto_seguridad(
        "clave_cifrado"
    )

    if not clave_cifrado:
        raise ValueError(
            "No está configurada la clave de cifrado en Streamlit Secrets."
        )

    fernet = Fernet(
        clave_cifrado.encode("utf-8")
    )

    return fernet.encrypt(
        clave_unica.encode("utf-8")
    ).decode("utf-8")


def descifrar_clave_unica(valor_cifrado: str) -> str:
    """Descifra temporalmente la ClaveÚnica para mostrarla al abogado."""

    clave_cifrado = obtener_secreto_seguridad(
        "clave_cifrado"
    )

    if not clave_cifrado:
        raise ValueError(
            "No está configurada la clave de cifrado en Streamlit Secrets."
        )

    fernet = Fernet(
        clave_cifrado.encode("utf-8")
    )

    return fernet.decrypt(
        valor_cifrado.encode("utf-8")
    ).decode("utf-8")


def validar_clave_maestra(clave_maestra: str) -> bool:
    """Valida la contraseña maestra sin almacenar la contraseña en texto plano."""

    hash_esperado = obtener_secreto_seguridad(
        "hash_clave_maestra"
    ).lower()

    if not hash_esperado:
        return False

    hash_ingresado = hashlib.sha256(
        clave_maestra.encode("utf-8")
    ).hexdigest()

    return hmac.compare_digest(
        hash_ingresado,
        hash_esperado
    )


# ============================================================
# ESTADO DE EDICIÓN / ELIMINACIÓN Y MENSAJE
# ============================================================

if "cliente_editar_id" not in st.session_state:
    st.session_state.cliente_editar_id = None

if "cliente_eliminar_id" not in st.session_state:
    st.session_state.cliente_eliminar_id = None

mensaje_cliente = st.session_state.pop(
    "mensaje_cliente",
    None
)


# ============================================================
# COPIAR MENSAJES PARA EL CLIENTE
# ============================================================

def boton_copiar(texto: str, clave: str):
    """Muestra un botón pequeño que copia el mensaje al portapapeles."""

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
                    await navigator.clipboard.writeText(texto);
                }} catch (error) {{
                    const area = document.createElement("textarea");
                    area.value = texto;
                    area.style.position = "fixed";
                    area.style.opacity = "0";
                    document.body.appendChild(area);
                    area.focus();
                    area.select();
                    document.execCommand("copy");
                    document.body.removeChild(area);
                }}

                const boton = document.getElementById(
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


def mensaje_cita_cliente(cliente: str, cita: dict) -> str:
    bloque = cita.get("bloque_horario") or {}
    fecha_cita = ui.fecha_corta(bloque.get("fecha"))
    hora_cita = ui.hora(bloque.get("hora_inicio"))
    modalidad = str(cita.get("modalidad") or "").capitalize()
    motivo = str(cita.get("motivo") or "").strip()

    lineas = [
        f"Estimado/a {cliente}:",
        "",
        "Le recordamos su cita con NU Abogados:",
        "",
        f"Fecha: {fecha_cita}",
        f"Hora: {hora_cita} hrs.",
    ]

    if modalidad:
        lineas.append(f"Modalidad: {modalidad}")

    if motivo:
        lineas.append(f"Motivo: {motivo}")

    lineas.extend([
        "",
        "Saludos,",
        "NU Abogados",
    ])

    return "\n".join(lineas)


def mensaje_evento_cliente(cliente: str, evento: dict) -> str:
    caso = evento.get("caso") or {}
    rol = caso.get("rol_causa") or "Sin rol asociado"

    tipo = (
        str(evento.get("tipo_evento") or "evento")
        .replace("_", " ")
        .capitalize()
    )

    fecha_evento = ui.fecha_corta(
        evento.get("fecha")
    )

    hora_evento = ui.hora(
        evento.get("hora")
    )

    modalidad = str(
        evento.get("modalidad") or ""
    ).strip().capitalize()

    lugar = str(
        evento.get("lugar") or ""
    ).strip()

    enlace = str(
        evento.get("enlace") or ""
    ).strip()

    lineas = [
        f"Estimado/a {cliente}:",
        "",
        f"Le recordamos la información de su {tipo.lower()}:",
        "",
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

    if enlace:
        lineas.append(
            f"Acceso online: {enlace}"
        )

    lineas.extend([
        "",
        "Saludos,",
        "NU Abogados",
    ])

    return "\n".join(lineas)


def mensaje_cuota_cliente(cliente: str, cuota: dict) -> str:
    acuerdo = cuota.get(
        "id_acuerdo"
    ) or ""

    numero = cuota.get(
        "numero_cuota"
    ) or ""

    vencimiento = ui.fecha_corta(
        cuota.get(
            "fecha_vencimiento"
        )
    )

    monto = int(
        cuota.get(
            "monto_cuota"
        )
        or 0
    )

    pagado = int(
        cuota.get(
            "monto_pagado"
        )
        or 0
    )

    saldo = int(
        cuota.get(
            "saldo_cuota"
        )
        or 0
    )

    lineas = [
        f"Estimado/a {cliente}:",
        "",
        "Le recordamos el estado de su cuota de honorarios:",
        "",
        f"Acuerdo: {acuerdo}",
        f"Cuota: {numero}",
        f"Vencimiento: {vencimiento}",
        f"Monto de la cuota: {ui.clp(monto)}",
    ]

    if pagado > 0:
        lineas.append(
            f"Pagado: {ui.clp(pagado)}"
        )

    lineas.append(
        f"Saldo pendiente: {ui.clp(saldo)}"
    )

    lineas.extend([
        "",
        "Ante cualquier duda, puede comunicarse con NU Abogados.",
        "",
        "Saludos,",
        "NU Abogados",
    ])

    return "\n".join(lineas)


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
   GENERAL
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

.st-key-card_busqueda,
.st-key-card_ficha,
.st-key-card_nuevo {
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
   FICHA CLIENTE
   ========================================================= */

.client-header {
    background: #F8FAFC;
    border: 1px solid #EAECF0;
    border-radius: 14px;
    padding: 20px 22px;
    margin-bottom: 18px;
}

.client-name {
    color: #12263F;
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 6px;
}

.client-meta {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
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
    box-shadow: 0 2px 8px rgba(16,24,40,0.025);
}

div[data-testid="stExpander"] details summary {
    font-weight: 700;
    color: #12263F;
}


/* =========================================================
   AVISO
   ========================================================= */

.confidential-note {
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
   RESULTADOS
   ========================================================= */

.result-info {
    color: #667085;
    font-size: 13px;
    margin-top: 8px;
    margin-bottom: 14px;
}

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

div[data-testid="stSelectbox"] > div > div {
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

div[data-testid="stAlert"] {
    border-radius: 11px;
}


@media (max-width: 900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
        padding-top: 55px;
    }

    .page-title {
        font-size: 30px;
    }

    .client-name {
        font-size: 22px;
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
        EXPEDIENTES
    </div>

    <div class="page-title">
        Clientes y expedientes
    </div>

    <div class="page-description">
        Consulta la ficha completa de cada cliente, sus casos,
        acuerdos, cuotas, pagos, seguimientos y tareas.
    </div>
    """,
    unsafe_allow_html=True
)


st.markdown(
    """
    <div class="confidential-note">
        Información confidencial. Solo puede ser consultada por
        usuarios autorizados del estudio.
    </div>
    """,
    unsafe_allow_html=True
)


if mensaje_cliente:
    st.success(
        mensaje_cliente
    )


# ============================================================
# PESTAÑAS PRINCIPALES
# ============================================================

t_lista, t_nuevo = st.tabs(
    [
        "Clientes",
        "Registrar cliente",
    ]
)


# ============================================================
# CLIENTES
# ============================================================

with t_lista:

    clientes_todos = db.leer(
        "cliente",
        orden="nombre_completo"
    )


    casos_busqueda = db.leer(
        "caso",
        "id_cliente,rol_causa,estado"
    )


    tareas_resumen = db.leer(
        "tarea",
        "id_cliente,estado"
    )


    # ========================================================
    # CASOS POR CLIENTE
    # ========================================================

    casos_por_cliente = {}


    for caso in casos_busqueda:

        id_cliente = caso.get(
            "id_cliente"
        )

        if not id_cliente:
            continue


        casos_por_cliente.setdefault(
            id_cliente,
            []
        ).append(
            caso
        )


    # ========================================================
    # TAREAS PENDIENTES
    # ========================================================

    tareas_por_cliente = {}


    for tarea in tareas_resumen:

        if tarea.get(
            "estado"
        ) != "pendiente":
            continue


        id_cliente = tarea.get(
            "id_cliente"
        )

        if not id_cliente:
            continue


        tareas_por_cliente[
            id_cliente
        ] = (
            tareas_por_cliente.get(
                id_cliente,
                0
            )
            + 1
        )


    cliente_seleccionado = None


    # ========================================================
    # BUSCADOR + SELECTOR ÚNICO
    # ========================================================

    with st.container(
        key="card_busqueda"
    ):

        st.markdown(
            """
            <div class="card-title">
                Buscar cliente
            </div>

            <div class="card-subtitle">
                Busca por nombre, RUT o rol de causa
                y selecciona la ficha que deseas consultar.
            </div>
            """,
            unsafe_allow_html=True
        )


        c1, c2 = st.columns(
            [2, 1]
        )


        buscar = c1.text_input(
            "Buscar",
            placeholder=(
                "Nombre, RUT o rol de causa"
            )
        )


        situacion = c2.selectbox(
            "Situación",
            [
                "Todos",
                "Caso activo",
                "Sin caso activo",
            ]
        )


        clientes_filtrados = []


        for cliente in clientes_todos:

            id_cliente = cliente[
                "id_cliente"
            ]


            casos_cliente = (
                casos_por_cliente.get(
                    id_cliente,
                    []
                )
            )


            tiene_caso_activo = any(
                str(
                    caso.get(
                        "estado",
                        ""
                    )
                ).lower()
                == "activo"

                for caso in casos_cliente
            )


            if (
                situacion == "Caso activo"
                and not tiene_caso_activo
            ):
                continue


            if (
                situacion == "Sin caso activo"
                and tiene_caso_activo
            ):
                continue


            if buscar:

                busqueda = (
                    buscar
                    .strip()
                    .lower()
                    .replace(
                        ".",
                        ""
                    )
                )


                nombre_cliente = (
                    cliente.get(
                        "nombre_completo",
                        ""
                    )
                    .lower()
                )


                rut_cliente = (
                    cliente.get(
                        "rut",
                        ""
                    )
                    .lower()
                    .replace(
                        ".",
                        ""
                    )
                )


                roles = [
                    str(
                        caso.get(
                            "rol_causa",
                            ""
                        )
                    ).lower()

                    for caso in casos_cliente
                ]


                coincide = (
                    busqueda in nombre_cliente
                    or busqueda in rut_cliente
                    or any(
                        busqueda in rol
                        for rol in roles
                    )
                )


                if not coincide:
                    continue


            clientes_filtrados.append(
                cliente
            )


        cantidad = len(
            clientes_filtrados
        )


        if clientes_filtrados:

            if buscar:

                st.markdown(
                    (
                        '<div class="result-info">'
                        f'{cantidad} cliente'
                        f'{"s" if cantidad != 1 else ""} '
                        f'encontrado'
                        f'{"s" if cantidad != 1 else ""}.'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )

            else:

                st.markdown(
                    (
                        '<div class="result-info">'
                        f'{cantidad} cliente'
                        f'{"s" if cantidad != 1 else ""} '
                        'disponible'
                        f'{"s" if cantidad != 1 else ""}.'
                        '</div>'
                    ),
                    unsafe_allow_html=True
                )


            opciones_clientes = {
                (
                    f"{cliente['nombre_completo']} "
                    f"· {cliente['rut']}"
                ):
                    cliente

                for cliente in clientes_filtrados
            }


            etiqueta_cliente = st.selectbox(
                "Cliente",
                list(
                    opciones_clientes
                ),
                key="selector_cliente_expediente"
            )


            cliente_seleccionado = (
                opciones_clientes[
                    etiqueta_cliente
                ]
            )


        else:

            texto_busqueda = (
                buscar
                if buscar
                else "los filtros seleccionados"
            )


            st.markdown(
                (
                    '<div class="no-results">'
                    '<div class="no-results-title">'
                    'No encontramos clientes'
                    '</div>'

                    '<div class="no-results-text">'
                    f'No existen resultados para '
                    f'«{texto_busqueda}». '
                    'Revise cómo está escrito o cambie '
                    'el filtro de situación.'
                    '</div>'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


    # ========================================================
    # FICHA COMPLETA
    # ========================================================

    if cliente_seleccionado:

        c = cliente_seleccionado


        idc = c[
            "id_cliente"
        ]


        # ====================================================
        # CARGAR DATOS DE LA FICHA
        # ====================================================

        casos = db.leer(
            "caso",
            orden="fecha_inicio",
            id_cliente=idc
        )


        reuniones = db.leer(
            "reunion",
            (
                "id_reunion,estado,modalidad,motivo,codigo_reserva,"
                "bloque_horario(fecha,hora_inicio)"
            ),
            id_cliente=idc
        )


        reuniones = [
            reunion
            for reunion in reuniones
            if reunion.get("bloque_horario")
        ]


        ids_casos_cliente = {
            caso.get("id_caso")
            for caso in casos
            if caso.get("id_caso")
        }


        eventos_todos = db.leer(
            "evento_legal",
            "*,caso(id_caso,rol_causa)",
            orden="fecha"
        )


        eventos_cliente = [
            evento
            for evento in eventos_todos
            if (
                evento.get("caso") or {}
            ).get("id_caso")
            in ids_casos_cliente
        ]


        acuerdos = db.leer(
            "acuerdo_pago",
            "*,caso(rol_causa)",
            orden="fecha_acuerdo",
            desc=True,
            id_cliente=idc
        )


        ids_acuerdos = {
            acuerdo.get(
                "id_acuerdo"
            )

            for acuerdo in acuerdos

            if acuerdo.get(
                "id_acuerdo"
            )
        }


        cuotas_todas = db.leer(
            "v_control_cuotas",
            "*",
            orden="fecha_vencimiento"
        )


        cuotas_cliente = [
            cuota

            for cuota in cuotas_todas

            if cuota.get(
                "id_acuerdo"
            ) in ids_acuerdos
        ]


        pagos = db.leer(
            "ingreso",
            (
                "fecha_ingreso,"
                "concepto,"
                "materia,"
                "monto,"
                "medio_pago,"
                "observaciones"
            ),
            orden="fecha_ingreso",
            desc=True,
            id_cliente=idc
        )


        tareas = db.leer(
            "tarea",
            orden="fecha_limite",
            id_cliente=idc
        )


        seguimientos = db.leer(
            "seguimiento",
            (
                "tipo,fecha,detalle,"
                "caso(rol_causa)"
            ),
            orden="fecha",
            desc=True,
            id_cliente=idc
        )


        # ====================================================
        # RESÚMENES
        # ====================================================

        total_acordado = sum(
            int(
                acuerdo.get(
                    "monto_acordado"
                )
                or 0
            )

            for acuerdo in acuerdos
        )


        total_pagado_acuerdos = sum(
            int(
                cuota.get(
                    "monto_pagado"
                )
                or 0
            )

            for cuota in cuotas_cliente
        )


        saldo_pendiente = sum(
            int(
                cuota.get(
                    "saldo_cuota"
                )
                or 0
            )

            for cuota in cuotas_cliente
        )


        cuotas_vencidas = [
            cuota

            for cuota in cuotas_cliente

            if str(
                cuota.get(
                    "estado_calculado",
                    ""
                )
            ).lower()
            == "vencida"
        ]


        total_pagado = sum(
            int(
                pago.get(
                    "monto"
                )
                or 0
            )

            for pago in pagos
        )


        casos_activos = [
            caso

            for caso in casos

            if str(
                caso.get(
                    "estado",
                    ""
                )
            ).lower()
            == "activo"
        ]


        tareas_pendientes = [
            tarea

            for tarea in tareas

            if tarea.get(
                "estado"
            )
            == "pendiente"
        ]


        # ====================================================
        # FICHA
        # ====================================================

        with st.container(
            key="card_ficha"
        ):

            st.markdown(
                (
                    '<div class="client-header">'
                    '<div class="client-name">'
                    f'{c["nombre_completo"]}'
                    '</div>'

                    '<div class="client-meta">'
                    f'RUT: {c["rut"]}'
                    f' · Teléfono: {c.get("telefono") or "—"}'
                    f' · Correo: {c.get("email") or "—"}'
                    '</div>'
                    '</div>'
                ),
                unsafe_allow_html=True
            )


            # =================================================
            # RESUMEN GENERAL
            # =================================================

            r1, r2, r3, r4 = st.columns(
                4
            )


            r1.metric(
                "Casos activos",
                len(
                    casos_activos
                )
            )


            r2.metric(
                "Saldo pendiente",
                ui.clp(
                    saldo_pendiente
                )
            )


            r3.metric(
                "Cuotas vencidas",
                len(
                    cuotas_vencidas
                )
            )


            r4.metric(
                "Tareas pendientes",
                len(
                    tareas_pendientes
                )
            )


            st.write("")


            # =================================================
            # ACCIONES DEL CLIENTE
            # =================================================

            accion_info, accion_editar, accion_eliminar = st.columns(
                [10, 1, 1],
                vertical_alignment="center"
            )


            with accion_info:

                st.caption(
                    "Acciones de la ficha del cliente"
                )


            if accion_editar.button(
                "",
                key=f"editar_cliente_icono_{idc}",
                help="Editar cliente",
                icon=":material/edit:",
                type="tertiary",
                use_container_width=True
            ):

                st.session_state.cliente_editar_id = idc
                st.session_state.cliente_eliminar_id = None
                st.rerun()


            if accion_eliminar.button(
                "",
                key=f"eliminar_cliente_icono_{idc}",
                help="Eliminar cliente",
                icon=":material/delete:",
                type="tertiary",
                use_container_width=True
            ):

                st.session_state.cliente_eliminar_id = idc
                st.session_state.cliente_editar_id = None
                st.rerun()


            # =================================================
            # DATOS DEL CLIENTE
            # =================================================

            with st.expander(
                "1. Datos del cliente",
                expanded=True
            ):

                if st.session_state.cliente_editar_id == idc:

                    with st.form(
                        "editar_cliente"
                    ):

                        c1, c2 = st.columns(
                            2
                        )


                        rut_editado = c1.text_input(
                            "RUT *",
                            c.get(
                                "rut"
                            )
                            or "",
                            help=(
                                "Puede corregir el RUT si fue ingresado "
                                "incorrectamente. Se validará antes de guardar."
                            )
                        )


                        nombre = c2.text_input(
                            "Nombre completo *",
                            c.get(
                                "nombre_completo"
                            )
                            or ""
                        )


                        tel = c1.text_input(
                            "Teléfono *",
                            c.get(
                                "telefono"
                            )
                            or ""
                        )


                        email = c2.text_input(
                            "Correo *",
                            c.get(
                                "email"
                            )
                            or ""
                        )


                        direccion = st.text_input(
                            "Dirección",
                            c.get(
                                "direccion"
                            )
                            or ""
                        )


                        motivo = st.text_input(
                            "Motivo inicial",
                            c.get(
                                "motivo_inicial"
                            )
                            or ""
                        )


                        st.markdown("**ClaveÚnica**")

                        tiene_clave_guardada = bool(
                            c.get(
                                "clave_unica_cifrada"
                            )
                        )

                        if tiene_clave_guardada:
                            st.caption(
                                "Este cliente ya tiene una ClaveÚnica almacenada de forma cifrada."
                            )

                        clave_unica_nueva = st.text_input(
                            (
                                "Nueva ClaveÚnica"
                                if tiene_clave_guardada
                                else "ClaveÚnica"
                            ),
                            type="password",
                            help=(
                                "Déjelo vacío para mantener la ClaveÚnica actual. "
                                "Si ingresa una nueva, reemplazará la anterior."
                                if tiene_clave_guardada
                                else
                                "La credencial se cifrará antes de guardarse."
                            )
                        )


                        eliminar_clave_unica = False

                        if tiene_clave_guardada:

                            eliminar_clave_unica = st.checkbox(
                                "Eliminar la ClaveÚnica almacenada"
                            )


                        b_guardar, b_cancelar = st.columns(
                            2
                        )


                        guardar_datos = b_guardar.form_submit_button(
                            "Guardar cambios",
                            type="primary",
                            use_container_width=True
                        )


                        cancelar_edicion = b_cancelar.form_submit_button(
                            "Cancelar",
                            use_container_width=True
                        )


                    if cancelar_edicion:

                        st.session_state.cliente_editar_id = None
                        st.rerun()


                    if guardar_datos:

                        rut_normalizado = normalizar_rut(
                            rut_editado
                        )


                        datos_cliente = {
                            "rut":
                                rut_normalizado,

                            "nombre_completo":
                                nombre.strip(),

                            "telefono":
                                tel.strip(),

                            "email":
                                email.strip(),

                            "direccion":
                                (
                                    direccion.strip()
                                    or None
                                ),

                            "motivo_inicial":
                                (
                                    motivo.strip()
                                    or None
                                ),
                        }


                        errores = validar_cliente(
                            datos_cliente
                        )


                        rut_duplicado = any(
                            normalizar_rut(
                                otro.get(
                                    "rut"
                                )
                                or ""
                            )
                            == rut_normalizado
                            and otro.get(
                                "id_cliente"
                            )
                            != idc

                            for otro in clientes_todos
                        )


                        if rut_duplicado:

                            errores.append(
                                (
                                    "RUT",
                                    (
                                        "Ya existe otro cliente registrado "
                                        "con este RUT"
                                    )
                                )
                            )


                        if (
                            clave_unica_nueva.strip()
                            or eliminar_clave_unica
                        ) and not seguridad_clave_unica_configurada():

                            errores.append(
                                (
                                    "ClaveÚnica",
                                    (
                                        "La seguridad de ClaveÚnica aún no está "
                                        "configurada en Streamlit Secrets."
                                    )
                                )
                            )


                        if errores:

                            ui.errores(
                                errores
                            )


                        else:

                            try:

                                if eliminar_clave_unica:

                                    datos_cliente[
                                        "clave_unica_cifrada"
                                    ] = None

                                elif clave_unica_nueva.strip():

                                    datos_cliente[
                                        "clave_unica_cifrada"
                                    ] = cifrar_clave_unica(
                                        clave_unica_nueva.strip()
                                    )


                                db.actualizar(
                                    "cliente",
                                    "id_cliente",
                                    idc,
                                    datos_cliente
                                )


                                st.session_state.cliente_editar_id = None

                                st.session_state.mensaje_cliente = (
                                    f"Datos de {datos_cliente['nombre_completo']} "
                                    "actualizados correctamente."
                                )

                                st.rerun()


                            except Exception as e:

                                st.error(
                                    db.mensaje_error(
                                        e
                                    )
                                )


                else:

                    d1, d2 = st.columns(
                        2
                    )

                    d1.markdown(
                        f"**RUT:** {c.get('rut') or '—'}"
                    )

                    d2.markdown(
                        f"**Nombre completo:** {c.get('nombre_completo') or '—'}"
                    )

                    d1.markdown(
                        f"**Teléfono:** {c.get('telefono') or '—'}"
                    )

                    d2.markdown(
                        f"**Correo:** {c.get('email') or '—'}"
                    )

                    st.markdown(
                        f"**Dirección:** {c.get('direccion') or '—'}"
                    )

                    st.markdown(
                        f"**Motivo inicial:** {c.get('motivo_inicial') or '—'}"
                    )


                    st.divider()

                    st.markdown(
                        "**ClaveÚnica**"
                    )


                    valor_cifrado = c.get(
                        "clave_unica_cifrada"
                    )


                    if valor_cifrado:

                        st.markdown(
                            "`••••••••••••`"
                        )

                        st.caption(
                            "La credencial está cifrada. Para verla, ingrese la contraseña maestra del estudio."
                        )


                        if not seguridad_clave_unica_configurada():

                            st.warning(
                                "La configuración de seguridad aún no está completa."
                            )

                        else:

                            clave_maestra = st.text_input(
                                "Contraseña maestra",
                                type="password",
                                key=f"clave_maestra_cliente_{idc}"
                            )


                            if st.button(
                                "Ver ClaveÚnica",
                                key=f"ver_clave_unica_{idc}",
                                icon=":material/visibility:"
                            ):

                                if not clave_maestra:

                                    st.warning(
                                        "Ingrese la contraseña maestra."
                                    )

                                elif not validar_clave_maestra(
                                    clave_maestra
                                ):

                                    st.error(
                                        "Contraseña maestra incorrecta."
                                    )

                                else:

                                    try:

                                        clave_visible = descifrar_clave_unica(
                                            valor_cifrado
                                        )

                                        st.success(
                                            "Acceso autorizado."
                                        )

                                        st.code(
                                            clave_visible,
                                            language=None
                                        )


                                    except InvalidToken:

                                        st.error(
                                            "No fue posible descifrar la credencial. Revise la clave de cifrado configurada."
                                        )

                                    except Exception as e:

                                        st.error(
                                            str(e)
                                        )

                    else:

                        st.caption(
                            "Este cliente no tiene una ClaveÚnica almacenada."
                        )


            # =================================================
            # ELIMINAR CLIENTE
            # =================================================

            if st.session_state.cliente_eliminar_id == idc:

                st.warning(
                    (
                        "Está a punto de eliminar al cliente "
                        f"{c.get('nombre_completo') or ''}."
                    )
                )


                relaciones_cliente = {
                    "Casos": len(
                        casos
                    ),
                    "Citas": len(
                        reuniones
                    ),
                    "Audiencias / fechas": len(
                        eventos_cliente
                    ),
                    "Acuerdos": len(
                        acuerdos
                    ),
                    "Pagos": len(
                        pagos
                    ),
                    "Seguimientos": len(
                        seguimientos
                    ),
                    "Tareas": len(
                        tareas
                    ),
                }


                relaciones_existentes = {
                    nombre_relacion:
                        cantidad_relacion

                    for nombre_relacion, cantidad_relacion
                    in relaciones_cliente.items()

                    if cantidad_relacion > 0
                }


                if relaciones_existentes:

                    detalle_relaciones = " · ".join(
                        f"{nombre}: {cantidad}"
                        for nombre, cantidad
                        in relaciones_existentes.items()
                    )


                    st.info(
                        (
                            "Este cliente tiene información asociada y no puede "
                            "eliminarse porque se perdería la trazabilidad. "
                            f"{detalle_relaciones}."
                        )
                    )


                    if st.button(
                        "Cancelar",
                        key=f"cancelar_eliminar_cliente_relacionado_{idc}"
                    ):

                        st.session_state.cliente_eliminar_id = None
                        st.rerun()


                else:

                    confirmar_eliminacion = st.checkbox(
                        (
                            "Confirmo que deseo eliminar definitivamente "
                            "este cliente."
                        ),
                        key=f"confirmar_eliminar_cliente_{idc}"
                    )


                    e1, e2 = st.columns(
                        2
                    )


                    if e1.button(
                        "Eliminar definitivamente",
                        key=f"confirmar_borrado_cliente_{idc}",
                        help="Eliminar cliente",
                        icon=":material/delete:",
                        type="primary",
                        disabled=not confirmar_eliminacion,
                        use_container_width=True
                    ):

                        try:

                            respuesta = (
                                db.sb()
                                .table(
                                    "cliente"
                                )
                                .delete()
                                .eq(
                                    "id_cliente",
                                    idc
                                )
                                .execute()
                            )


                            if respuesta.data:

                                nombre_eliminado = (
                                    c.get(
                                        "nombre_completo"
                                    )
                                    or "Cliente"
                                )

                                st.session_state.cliente_eliminar_id = None
                                st.session_state.cliente_editar_id = None

                                st.session_state.mensaje_cliente = (
                                    f"{nombre_eliminado} eliminado correctamente."
                                )

                                st.rerun()


                            else:

                                st.error(
                                    (
                                        "No se pudo eliminar el cliente. "
                                        "No se encontró el registro o no tiene permisos."
                                    )
                                )


                        except Exception as e:

                            st.error(
                                (
                                    "No se pudo eliminar el cliente: "
                                    f"{db.mensaje_error(e)}"
                                )
                            )


                    if e2.button(
                        "Cancelar",
                        key=f"cancelar_eliminar_cliente_{idc}",
                        use_container_width=True
                    ):

                        st.session_state.cliente_eliminar_id = None
                        st.rerun()


            # =================================================
            # CASOS
            # =================================================

            with st.expander(
                (
                    f"2. Casos "
                    f"({len(casos)})"
                ),
                expanded=True
            ):

                ui.tabla(
                    [
                        {
                            **caso,

                            "fecha_inicio":
                                ui.fecha_corta(
                                    caso[
                                        "fecha_inicio"
                                    ]
                                ),
                        }

                        for caso in casos
                    ],
                    {
                        "rol_causa":
                            "Rol",

                        "materia":
                            "Materia",

                        "tribunal":
                            "Tribunal",

                        "fecha_inicio":
                            "Inicio",

                        "estado":
                            "Estado",

                        "descripcion":
                            "Descripción",
                    },
                    vacio=(
                        "Este cliente no tiene casos. "
                        "Puede crear uno desde «Casos»."
                    )
                )


            # =================================================
            # AGENDA DEL CLIENTE
            # =================================================

            with st.expander(
                (
                    f"3. Agenda "
                    f"({len(reuniones) + len(eventos_cliente)} registros)"
                ),
                expanded=True
            ):

                st.markdown(
                    "**Citas**"
                )


                citas_ordenadas = sorted(
                    reuniones,
                    key=lambda reunion: (
                        (
                            reunion.get(
                                "bloque_horario"
                            )
                            or {}
                        ).get(
                            "fecha"
                        )
                        or "",
                        (
                            reunion.get(
                                "bloque_horario"
                            )
                            or {}
                        ).get(
                            "hora_inicio"
                        )
                        or ""
                    )
                )


                if citas_ordenadas:

                    for reunion in citas_ordenadas:

                        bloque = reunion.get(
                            "bloque_horario"
                        ) or {}


                        fecha_cita = ui.fecha_corta(
                            bloque.get(
                                "fecha"
                            )
                        )


                        hora_cita = ui.hora(
                            bloque.get(
                                "hora_inicio"
                            )
                        )


                        estado_cita = str(
                            reunion.get(
                                "estado"
                            )
                            or ""
                        ).replace(
                            "_",
                            " "
                        ).capitalize()


                        col_info, col_copiar = st.columns(
                            [12, 1],
                            vertical_alignment="center"
                        )


                        with col_info:

                            st.markdown(
                                (
                                    f"**{fecha_cita} · "
                                    f"{hora_cita} hrs.**  "
                                    f"  \n"
                                    f"{reunion.get('modalidad', '').capitalize()} "
                                    f"· {estado_cita}"
                                )
                            )


                            if reunion.get(
                                "motivo"
                            ):

                                st.caption(
                                    reunion.get(
                                        "motivo"
                                    )
                                )


                        with col_copiar:

                            boton_copiar(
                                mensaje_cita_cliente(
                                    c[
                                        "nombre_completo"
                                    ],
                                    reunion
                                ),
                                (
                                    f"cita_"
                                    f"{reunion.get('id_reunion')}"
                                )
                            )

                else:

                    st.info(
                        "Este cliente no tiene citas registradas."
                    )


                st.write("")


                st.markdown(
                    "**Audiencias y fechas importantes**"
                )


                eventos_ordenados = sorted(
                    eventos_cliente,
                    key=lambda evento: (
                        evento.get(
                            "fecha"
                        )
                        or "",
                        evento.get(
                            "hora"
                        )
                        or ""
                    )
                )


                if eventos_ordenados:

                    for evento in eventos_ordenados:

                        caso_evento = (
                            evento.get(
                                "caso"
                            )
                            or {}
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


                        texto_hora = (
                            f" · {hora_evento} hrs."
                            if hora_evento
                            else ""
                        )


                        col_info, col_copiar = st.columns(
                            [12, 1],
                            vertical_alignment="center"
                        )


                        with col_info:

                            st.markdown(
                                (
                                    f"**"
                                    f"{ui.fecha_corta(evento.get('fecha'))}"
                                    f"{texto_hora} "
                                    f"· {tipo_evento}"
                                    f"**  "
                                    f"  \n"
                                    f"Causa: "
                                    f"{caso_evento.get('rol_causa') or '—'}"
                                )
                            )


                            referencia = (
                                evento.get(
                                    "lugar"
                                )
                                or evento.get(
                                    "enlace"
                                )
                                or ""
                            )


                            if referencia:

                                st.caption(
                                    referencia
                                )


                        with col_copiar:

                            boton_copiar(
                                mensaje_evento_cliente(
                                    c[
                                        "nombre_completo"
                                    ],
                                    evento
                                ),
                                (
                                    f"evento_"
                                    f"{evento.get('id_evento')}"
                                )
                            )

                else:

                    st.info(
                        (
                            "Este cliente no tiene audiencias "
                            "ni fechas importantes registradas."
                        )
                    )


            # =================================================
            # ACUERDOS Y CUOTAS
            # =================================================

            with st.expander(
                (
                    f"4. Acuerdos y cuotas "
                    f"({len(acuerdos)} acuerdos)"
                ),
                expanded=True
            ):

                a1, a2, a3, a4 = st.columns(
                    4
                )


                a1.metric(
                    "Total acordado",
                    ui.clp(
                        total_acordado
                    )
                )


                a2.metric(
                    "Pagado",
                    ui.clp(
                        total_pagado_acuerdos
                    )
                )


                a3.metric(
                    "Saldo pendiente",
                    ui.clp(
                        saldo_pendiente
                    )
                )


                a4.metric(
                    "Cuotas vencidas",
                    len(
                        cuotas_vencidas
                    )
                )


                st.write("")


                st.markdown(
                    "**Acuerdos de pago**"
                )


                filas_acuerdos = []


                for acuerdo in acuerdos:

                    caso_acuerdo = (
                        acuerdo.get(
                            "caso"
                        )
                        or {}
                    )


                    filas_acuerdos.append(
                        {
                            "acuerdo":
                                acuerdo.get(
                                    "id_acuerdo"
                                )
                                or "",

                            "caso":
                                (
                                    caso_acuerdo.get(
                                        "rol_causa"
                                    )
                                    or "—"
                                ),

                            "fecha":
                                (
                                    ui.fecha_corta(
                                        acuerdo.get(
                                            "fecha_acuerdo"
                                        )
                                    )
                                    if acuerdo.get(
                                        "fecha_acuerdo"
                                    )
                                    else ""
                                ),

                            "monto":
                                ui.clp(
                                    acuerdo.get(
                                        "monto_acordado"
                                    )
                                    or 0
                                ),

                            "cuotas":
                                acuerdo.get(
                                    "total_cuotas"
                                )
                                or 0,

                            "estado":
                                acuerdo.get(
                                    "estado"
                                )
                                or "",
                        }
                    )


                ui.tabla(
                    filas_acuerdos,
                    {
                        "acuerdo":
                            "Acuerdo",

                        "caso":
                            "Caso",

                        "fecha":
                            "Fecha",

                        "monto":
                            "Monto acordado",

                        "cuotas":
                            "N.º cuotas",

                        "estado":
                            "Estado",
                    },
                    vacio=(
                        "Este cliente no tiene "
                        "acuerdos de pago."
                    )
                )


                st.write("")


                st.markdown(
                    "**Detalle de cuotas**"
                )


                filas_cuotas = []


                for cuota in cuotas_cliente:

                    filas_cuotas.append(
                        {
                            "acuerdo":
                                cuota.get(
                                    "id_acuerdo"
                                )
                                or "",

                            "numero":
                                cuota.get(
                                    "numero_cuota"
                                )
                                or "",

                            "vencimiento":
                                (
                                    ui.fecha_corta(
                                        cuota.get(
                                            "fecha_vencimiento"
                                        )
                                    )
                                    if cuota.get(
                                        "fecha_vencimiento"
                                    )
                                    else ""
                                ),

                            "monto":
                                ui.clp(
                                    cuota.get(
                                        "monto_cuota"
                                    )
                                    or 0
                                ),

                            "pagado":
                                ui.clp(
                                    cuota.get(
                                        "monto_pagado"
                                    )
                                    or 0
                                ),

                            "saldo":
                                ui.clp(
                                    cuota.get(
                                        "saldo_cuota"
                                    )
                                    or 0
                                ),

                            "estado":
                                cuota.get(
                                    "estado_calculado"
                                )
                                or "",
                        }
                    )


                ui.tabla(
                    filas_cuotas,
                    {
                        "acuerdo":
                            "Acuerdo",

                        "numero":
                            "Cuota",

                        "vencimiento":
                            "Vencimiento",

                        "monto":
                            "Monto",

                        "pagado":
                            "Pagado",

                        "saldo":
                            "Saldo",

                        "estado":
                            "Estado",
                    },
                    vacio=(
                        "Este cliente no tiene "
                        "cuotas registradas."
                    )
                )


                # =============================================
                # PRÓXIMO RECORDATORIO DE PAGO
                # =============================================

                cuotas_con_saldo = [
                    cuota

                    for cuota in cuotas_cliente

                    if int(
                        cuota.get(
                            "saldo_cuota"
                        )
                        or 0
                    ) > 0

                    and cuota.get(
                        "fecha_vencimiento"
                    )
                ]


                cuota_recordatorio = None


                if cuotas_con_saldo:

                    cuotas_vencidas_recordatorio = [
                        cuota

                        for cuota in cuotas_con_saldo

                        if ui.a_date(
                            cuota.get(
                                "fecha_vencimiento"
                            )
                        ) <= date.today()
                    ]


                    cuotas_futuras_recordatorio = [
                        cuota

                        for cuota in cuotas_con_saldo

                        if ui.a_date(
                            cuota.get(
                                "fecha_vencimiento"
                            )
                        ) > date.today()
                    ]


                    if cuotas_vencidas_recordatorio:

                        cuota_recordatorio = min(
                            cuotas_vencidas_recordatorio,
                            key=lambda cuota: ui.a_date(
                                cuota.get(
                                    "fecha_vencimiento"
                                )
                            )
                        )


                    elif cuotas_futuras_recordatorio:

                        cuota_recordatorio = min(
                            cuotas_futuras_recordatorio,
                            key=lambda cuota: ui.a_date(
                                cuota.get(
                                    "fecha_vencimiento"
                                )
                            )
                        )


                if cuota_recordatorio:

                    st.write("")


                    st.markdown(
                        "**Próximo recordatorio de pago**"
                    )


                    st.caption(
                        (
                            "Se muestra únicamente la cuota "
                            "que requiere atención primero."
                        )
                    )


                    estado_cuota = (
                        str(
                            cuota_recordatorio.get(
                                "estado_calculado"
                            )
                            or "pendiente"
                        )
                        .replace(
                            "_",
                            " "
                        )
                        .capitalize()
                    )


                    col_info, col_copiar = st.columns(
                        [12, 1],
                        vertical_alignment="center"
                    )


                    with col_info:

                        st.markdown(
                            (
                                f"**"
                                f"{cuota_recordatorio.get('id_acuerdo') or ''} "
                                f"· Cuota "
                                f"{cuota_recordatorio.get('numero_cuota') or ''} "
                                f"· {estado_cuota}"
                                f"**  "
                                f"  \n"
                                f"Vence: "
                                f"{ui.fecha_corta(cuota_recordatorio.get('fecha_vencimiento'))} "
                                f"· Saldo: "
                                f"{ui.clp(cuota_recordatorio.get('saldo_cuota') or 0)}"
                            )
                        )


                    with col_copiar:

                        boton_copiar(
                            mensaje_cuota_cliente(
                                c[
                                    "nombre_completo"
                                ],
                                cuota_recordatorio
                            ),
                            (
                                f"cuota_"
                                f"{cuota_recordatorio.get('id_acuerdo')}_"
                                f"{cuota_recordatorio.get('numero_cuota')}"
                            )
                        )


            # =================================================
            # PAGOS
            # =================================================

            with st.expander(
                (
                    f"5. Pagos "
                    f"({len(pagos)} movimientos)"
                ),
                expanded=True
            ):

                st.metric(
                    "Total pagado registrado",
                    ui.clp(
                        total_pagado
                    )
                )


                ui.tabla(
                    [
                        {
                            **pago,

                            "fecha_ingreso":
                                ui.fecha_corta(
                                    pago[
                                        "fecha_ingreso"
                                    ]
                                ),

                            "monto":
                                ui.clp(
                                    pago[
                                        "monto"
                                    ]
                                ),
                        }

                        for pago in pagos
                    ],
                    {
                        "fecha_ingreso":
                            "Fecha",

                        "concepto":
                            "Concepto",

                        "materia":
                            "Materia",

                        "monto":
                            "Monto",

                        "medio_pago":
                            "Medio de pago",

                        "observaciones":
                            "Observaciones",
                    },
                    vacio=(
                        "Sin pagos registrados."
                    )
                )


            # =================================================
            # SEGUIMIENTO
            # =================================================

            with st.expander(
                (
                    f"6. Seguimiento "
                    f"({len(seguimientos)} registros)"
                ),
                expanded=False
            ):

                st.markdown(
                    "**Agregar registro al expediente**"
                )


                with st.form(
                    "nuevo_seg",
                    clear_on_submit=True
                ):

                    c1, c2, c3 = st.columns(
                        3
                    )


                    tipo = c1.selectbox(
                        "Tipo *",
                        TIPOS_SEGUIMIENTO,
                        format_func=lambda valor: (
                            valor
                            .replace(
                                "_",
                                " "
                            )
                            .capitalize()
                        )
                    )


                    fecha = c2.date_input(
                        "Fecha *",
                        date.today(),
                        format="DD-MM-YYYY"
                    )


                    casos_op = {
                        "(sin caso)":
                            None
                    }


                    casos_op.update(
                        {
                            caso[
                                "rol_causa"
                            ]:
                                caso[
                                    "id_caso"
                                ]

                            for caso in casos
                        }
                    )


                    caso_seleccionado = (
                        c3.selectbox(
                            "Caso",
                            list(
                                casos_op
                            )
                        )
                    )


                    detalle = st.text_area(
                        "Detalle *"
                    )


                    agregar_seg = (
                        st.form_submit_button(
                            "Agregar al expediente",
                            type="primary"
                        )
                    )


                if agregar_seg:

                    if not detalle.strip():

                        ui.errores(
                            [
                                (
                                    "Detalle",
                                    (
                                        "El detalle no puede "
                                        "quedar vacío"
                                    ),
                                )
                            ]
                        )

                    else:

                        try:

                            db.insertar(
                                "seguimiento",
                                {
                                    "id_cliente":
                                        idc,

                                    "id_caso":
                                        casos_op[
                                            caso_seleccionado
                                        ],

                                    "id_usuario":
                                        u[
                                            "id"
                                        ],

                                    "tipo":
                                        tipo,

                                    "fecha":
                                        fecha,

                                    "detalle":
                                        detalle.strip(),
                                }
                            )


                            st.success(
                                "Registro agregado."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


                st.write("")


                st.markdown(
                    "**Historial**"
                )


                ui.tabla(
                    [
                        {
                            "fecha":
                                ui.fecha_corta(
                                    seguimiento[
                                        "fecha"
                                    ]
                                ),

                            "tipo":
                                seguimiento[
                                    "tipo"
                                ].replace(
                                    "_",
                                    " "
                                ),

                            "caso":
                                (
                                    seguimiento.get(
                                        "caso"
                                    )
                                    or {}
                                ).get(
                                    "rol_causa"
                                ),

                            "detalle":
                                seguimiento[
                                    "detalle"
                                ],
                        }

                        for seguimiento
                        in seguimientos
                    ],
                    {
                        "fecha":
                            "Fecha",

                        "tipo":
                            "Tipo",

                        "caso":
                            "Caso",

                        "detalle":
                            "Detalle",
                    },
                    vacio=(
                        "Sin registros de seguimiento aún."
                    )
                )


            # =================================================
            # TAREAS
            # =================================================

            with st.expander(
                (
                    f"7. Tareas "
                    f"({len(tareas_pendientes)} pendientes)"
                ),
                expanded=False
            ):

                st.markdown(
                    "**Agregar tarea**"
                )


                with st.form(
                    "nueva_tarea",
                    clear_on_submit=True
                ):

                    c1, c2 = st.columns(
                        [3, 1]
                    )


                    descripcion_tarea = (
                        c1.text_input(
                            "Tarea *"
                        )
                    )


                    limite = c2.date_input(
                        "Fecha límite",
                        None,
                        format="DD-MM-YYYY"
                    )


                    agregar_tarea = (
                        st.form_submit_button(
                            "Agregar tarea",
                            type="primary"
                        )
                    )


                if agregar_tarea:

                    if not descripcion_tarea.strip():

                        ui.errores(
                            [
                                (
                                    "Tarea",
                                    "Describa la tarea"
                                )
                            ]
                        )

                    else:

                        try:

                            db.insertar(
                                "tarea",
                                {
                                    "id_cliente":
                                        idc,

                                    "descripcion":
                                        descripcion_tarea.strip(),

                                    "fecha_limite":
                                        limite,
                                }
                            )


                            st.success(
                                "Tarea agregada."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )


                st.write("")


                if tareas:

                    editado = st.data_editor(
                        pd.DataFrame(
                            [
                                {
                                    "Hecha":
                                        (
                                            tarea[
                                                "estado"
                                            ]
                                            == "hecha"
                                        ),

                                    "Tarea":
                                        tarea[
                                            "descripcion"
                                        ],

                                    "Límite":
                                        (
                                            ui.fecha_corta(
                                                tarea[
                                                    "fecha_limite"
                                                ]
                                            )
                                            if tarea.get(
                                                "fecha_limite"
                                            )
                                            else ""
                                        ),
                                }

                                for tarea in tareas
                            ]
                        ),
                        disabled=[
                            "Tarea",
                            "Límite",
                        ],
                        hide_index=True,
                        key="ed_tareas"
                    )


                    if st.button(
                        "Guardar tareas",
                        type="primary",
                        key="guardar_tareas_cliente"
                    ):

                        try:

                            for original, hecha in zip(
                                tareas,
                                editado[
                                    "Hecha"
                                ].tolist()
                            ):

                                nuevo_estado = (
                                    "hecha"
                                    if hecha
                                    else "pendiente"
                                )


                                if (
                                    nuevo_estado
                                    != original[
                                        "estado"
                                    ]
                                ):

                                    db.actualizar(
                                        "tarea",
                                        "id_tarea",
                                        original[
                                            "id_tarea"
                                        ],
                                        {
                                            "estado":
                                                nuevo_estado
                                        }
                                    )


                            st.success(
                                "Tareas actualizadas."
                            )


                            st.rerun()


                        except Exception as e:

                            st.error(
                                db.mensaje_error(
                                    e
                                )
                            )

                else:

                    st.info(
                        "Sin tareas registradas."
                    )


# ============================================================
# REGISTRAR CLIENTE
# ============================================================

with t_nuevo:

    with st.container(
        key="card_nuevo"
    ):

        st.markdown(
            """
            <div class="card-title">
                Registrar cliente
            </div>

            <div class="card-subtitle">
                Utilice este formulario para clientes que llegan
                directamente al estudio. Los clientes que reservan
                en línea se crean automáticamente.
            </div>
            """,
            unsafe_allow_html=True
        )


        with st.form(
            "nuevo_cliente",
            clear_on_submit=True
        ):

            c1, c2 = st.columns(
                2
            )


            rut = c1.text_input(
                "RUT *",
                placeholder=(
                    "12345678-9"
                )
            )


            nombre = c2.text_input(
                "Nombre completo *"
            )


            tel = c1.text_input(
                "Teléfono *",
                placeholder=(
                    "+56 9 1234 5678"
                )
            )


            email = c2.text_input(
                "Correo *"
            )


            direccion = st.text_input(
                "Dirección (opcional)"
            )


            motivo = st.text_input(
                "Motivo inicial (opcional)"
            )


            clave_unica = st.text_input(
                "ClaveÚnica (opcional)",
                type="password",
                help=(
                    "La credencial se cifra antes de guardarse. "
                    "No se almacena en texto plano."
                )
            )


            guardar_cliente = (
                st.form_submit_button(
                    "Guardar cliente",
                    type="primary"
                )
            )


        if guardar_cliente:

            datos_nuevo = {
                "rut":
                    normalizar_rut(
                        rut
                    ),

                "nombre_completo":
                    nombre.strip(),

                "telefono":
                    tel.strip(),

                "email":
                    email.strip(),

                "direccion":
                    (
                        direccion.strip()
                        or None
                    ),

                "motivo_inicial":
                    (
                        motivo.strip()
                        or None
                    ),
            }


            errores = validar_cliente(
                datos_nuevo
            )


            if (
                clave_unica.strip()
                and not seguridad_clave_unica_configurada()
            ):

                errores.append(
                    (
                        "ClaveÚnica",
                        (
                            "La seguridad de ClaveÚnica aún no está "
                            "configurada en Streamlit Secrets."
                        )
                    )
                )


            if errores:

                ui.errores(
                    errores
                )

            else:

                try:

                    if clave_unica.strip():

                        datos_nuevo[
                            "clave_unica_cifrada"
                        ] = cifrar_clave_unica(
                            clave_unica.strip()
                        )


                    db.insertar(
                        "cliente",
                        datos_nuevo
                    )


                    st.success(
                        (
                            f"Cliente "
                            f"{datos_nuevo['nombre_completo']} "
                            f"registrado correctamente."
                        )
                    )


                except Exception as e:

                    st.error(
                        db.mensaje_error(
                            e
                        )
                    )
