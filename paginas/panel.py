from datetime import date, timedelta
from html import escape

import streamlit as st

from lib import db, ui


# ============================================================
# USUARIO Y FECHAS
# ============================================================
u = ui.requiere_abogado()

hoy = date.today()
inicio_mes = hoy.replace(day=1)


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

section[data-testid="stSidebar"] * {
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

section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.12);
}


/* =========================================================
   CONTENIDO PRINCIPAL
   ========================================================= */

.block-container {
    max-width: 1500px;
    padding-top: 34px;
    padding-bottom: 50px;
    padding-left: 38px;
    padding-right: 38px;
}


/* =========================================================
   CABECERA
   ========================================================= */

.panel-eyebrow {
    color: #667085;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin-bottom: 7px;
}

.panel-title {
    color: #101828;
    font-size: 36px;
    line-height: 1.15;
    font-weight: 800;
    letter-spacing: -0.7px;
    margin-bottom: 7px;
}

.panel-welcome {
    color: #667085;
    font-size: 14px;
    line-height: 1.6;
    margin-bottom: 25px;
}


/* =========================================================
   AVISOS
   ========================================================= */

.panel-alert {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-left: 4px solid #D4AF6A;

    border-radius: 16px;

    padding: 18px 20px;

    margin-bottom: 24px;

    box-shadow:
        0 3px 10px rgba(16,24,40,0.035);
}

.panel-alert-title {
    color: #101828;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 6px;
}

.panel-alert-text {
    color: #667085;
    font-size: 13px;
    line-height: 1.65;
}


/* =========================================================
   TARJETAS KPI
   ========================================================= */

.kpi-card {
    background: #FFFFFF;

    border: 1px solid #E4E7EC;

    border-radius: 16px;

    padding: 20px 20px 18px 20px;

    min-height: 126px;

    box-shadow:
        0 4px 14px rgba(16,24,40,0.04);

    margin-bottom: 12px;
}

.kpi-label {
    color: #667085;

    font-size: 12px;

    font-weight: 700;

    line-height: 1.45;

    margin-bottom: 12px;
}

.kpi-value {
    color: #12263F;

    font-size: 28px;

    font-weight: 800;

    line-height: 1.15;

    margin-bottom: 6px;
}

.kpi-detail {
    color: #98A2B3;

    font-size: 12px;

    line-height: 1.4;
}

.kpi-danger {
    color: #B42318;
}


/* =========================================================
   ENCABEZADOS DE SECCIÓN
   ========================================================= */

.panel-section-title {
    color: #101828;

    font-size: 18px;

    font-weight: 800;

    line-height: 1.3;

    margin-bottom: 3px;
}

.panel-section-subtitle {
    color: #98A2B3;

    font-size: 12px;

    margin-bottom: 14px;
}


/* =========================================================
   TARJETAS DE CONTENIDO
   ========================================================= */

.st-key-card_citas,
.st-key-card_tareas,
.st-key-card_audiencias,
.st-key-card_cuotas {
    background: #FFFFFF;

    border: 1px solid #E4E7EC;

    border-radius: 16px;

    padding: 21px 22px 20px 22px;

    box-shadow:
        0 4px 14px rgba(16,24,40,0.035);

    margin-bottom: 20px;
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
   ESPACIADO
   ========================================================= */

div[data-testid="stHorizontalBlock"] {
    gap: 18px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (max-width: 900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
        padding-top: 24px;
    }

    .panel-title {
        font-size: 30px;
    }

    .kpi-card {
        min-height: 110px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# CONSULTAS A SUPABASE
# ============================================================
reuniones = db.leer(
    "reunion",
    "id_reunion,estado,modalidad,motivo,codigo_reserva,"
    "cliente(nombre_completo,rut),"
    "bloque_horario(fecha,hora_inicio)"
)

eventos = db.leer(
    "evento_legal",
    "id_evento,tipo_evento,fecha,hora,modalidad,lugar,"
    "estado,caso(rol_causa)"
)

ingresos = db.leer(
    "ingreso",
    "fecha_ingreso,monto"
)

cuotas = db.leer(
    "v_control_cuotas",
    "*"
)

tareas = db.leer(
    "tarea",
    "descripcion,fecha_limite,estado,"
    "cliente(nombre_completo)",
    estado="pendiente"
)


# ============================================================
# CÁLCULOS DEL PANEL
# ============================================================
proximas = sorted(
    [
        r
        for r in reuniones
        if r["estado"] == "agendada"
        and r.get("bloque_horario")
        and hoy
        <= ui.a_date(r["bloque_horario"]["fecha"])
        <= hoy + timedelta(days=7)
    ],
    key=lambda r: (
        r["bloque_horario"]["fecha"],
        r["bloque_horario"]["hora_inicio"]
    )
)


audiencias = sorted(
    [
        e
        for e in eventos
        if e["estado"] == "pendiente"
        and hoy
        <= ui.a_date(e["fecha"])
        <= hoy + timedelta(days=14)
    ],
    key=lambda e: (
        e["fecha"],
        e["hora"] or ""
    )
)


ing_mes = [
    i
    for i in ingresos
    if ui.a_date(i["fecha_ingreso"]) >= inicio_mes
]


vencidas = [
    c
    for c in cuotas
    if c["estado_calculado"] == "vencida"
]


# Ordenar tareas por fecha límite
tareas_ordenadas = sorted(
    tareas,
    key=lambda t: (
        ui.a_date(t["fecha_limite"])
        if t.get("fecha_limite")
        else date.max
    )
)


# Tareas con plazo vencido
tareas_atrasadas = [
    t
    for t in tareas
    if t.get("fecha_limite")
    and ui.a_date(t["fecha_limite"]) < hoy
]


# Totales
total_ingresos_mes = sum(
    i["monto"] or 0
    for i in ing_mes
)

saldo_vencido = sum(
    c["saldo_cuota"] or 0
    for c in vencidas
)


# ============================================================
# CABECERA
# ============================================================
nombre_usuario = escape(
    str(u.get("nombre") or "Abogado")
)

st.markdown(
    (
        '<div class="panel-eyebrow">'
        'PANEL PRIVADO'
        '</div>'

        '<div class="panel-title">'
        'Panel principal'
        '</div>'

        '<div class="panel-welcome">'
        f'{escape(ui.fecha_larga(hoy))} · '
        f'Bienvenido, {nombre_usuario}'
        '</div>'
    ),
    unsafe_allow_html=True
)


# ============================================================
# AVISOS DE HOY
# ============================================================
avisos = []

if vencidas:
    avisos.append(
        f"{len(vencidas)} cuota"
        f"{'s' if len(vencidas) != 1 else ''} vencida"
        f"{'s' if len(vencidas) != 1 else ''} "
        f"por un total de {ui.clp(saldo_vencido)}."
    )

if tareas_atrasadas:
    avisos.append(
        f"{len(tareas_atrasadas)} tarea"
        f"{'s' if len(tareas_atrasadas) != 1 else ''} "
        f"con fecha límite vencida."
    )

citas_hoy = [
    r
    for r in proximas
    if ui.a_date(r["bloque_horario"]["fecha"]) == hoy
]

if citas_hoy:
    avisos.append(
        f"{len(citas_hoy)} cita"
        f"{'s' if len(citas_hoy) != 1 else ''} "
        f"agendada"
        f"{'s' if len(citas_hoy) != 1 else ''} para hoy."
    )

audiencias_hoy = [
    e
    for e in audiencias
    if ui.a_date(e["fecha"]) == hoy
]

if audiencias_hoy:
    avisos.append(
        f"{len(audiencias_hoy)} audiencia o plazo "
        f"programado para hoy."
    )


if avisos:
    texto_avisos = " · ".join(avisos)
else:
    texto_avisos = (
        "No hay alertas críticas para hoy. "
        "La agenda, las tareas y las cuotas están al día."
    )


st.markdown(
    (
        '<div class="panel-alert">'
        '<div class="panel-alert-title">'
        'Avisos de hoy'
        '</div>'
        '<div class="panel-alert-text">'
        f'{escape(texto_avisos)}'
        '</div>'
        '</div>'
    ),
    unsafe_allow_html=True
)


# ============================================================
# RESUMEN KPI
# ============================================================
k1, k2, k3, k4 = st.columns(4)


with k1:
    st.markdown(
        (
            '<div class="kpi-card">'
            '<div class="kpi-label">'
            'CITAS · PRÓXIMOS 7 DÍAS'
            '</div>'
            f'<div class="kpi-value">{len(proximas)}</div>'
            '<div class="kpi-detail">'
            f'{len(citas_hoy)} para hoy'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True
    )


with k2:
    st.markdown(
        (
            '<div class="kpi-card">'
            '<div class="kpi-label">'
            'AUDIENCIAS Y PLAZOS · 14 DÍAS'
            '</div>'
            f'<div class="kpi-value">{len(audiencias)}</div>'
            '<div class="kpi-detail">'
            f'{len(tareas)} tareas pendientes'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True
    )


with k3:
    st.markdown(
        (
            '<div class="kpi-card">'
            '<div class="kpi-label">'
            f'INGRESOS · {escape(ui.MESES[hoy.month - 1].upper())}'
            '</div>'
            f'<div class="kpi-value">{ui.clp(total_ingresos_mes)}</div>'
            '<div class="kpi-detail">'
            f'{len(ing_mes)} ingresos registrados'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True
    )


with k4:

    clase_valor = (
        "kpi-value kpi-danger"
        if vencidas
        else "kpi-value"
    )

    detalle_cuotas = (
        f"{ui.clp(saldo_vencido)} por cobrar"
        if vencidas
        else "Cobranza al día"
    )

    st.markdown(
        (
            '<div class="kpi-card">'
            '<div class="kpi-label">'
            'CUOTAS VENCIDAS'
            '</div>'
            f'<div class="{clase_valor}">'
            f'{len(vencidas)}'
            '</div>'
            '<div class="kpi-detail">'
            f'{detalle_cuotas}'
            '</div>'
            '</div>'
        ),
        unsafe_allow_html=True
    )


# ============================================================
# CONTENIDO PRINCIPAL
# ============================================================
izq, der = st.columns(2, gap="large")


# ============================================================
# COLUMNA IZQUIERDA
# ============================================================
with izq:

    # --------------------------------------------------------
    # PRÓXIMAS CITAS
    # --------------------------------------------------------
    with st.container(key="card_citas"):

        st.markdown(
            (
                '<div class="panel-section-title">'
                'Próximas citas'
                '</div>'
                '<div class="panel-section-subtitle">'
                'Agenda de los próximos 7 días'
                '</div>'
            ),
            unsafe_allow_html=True
        )

        ui.tabla(
            [
                {
                    "fecha": ui.fecha_larga(
                        r["bloque_horario"]["fecha"]
                    ),
                    "hora": ui.hora(
                        r["bloque_horario"]["hora_inicio"]
                    ),
                    "cliente": r["cliente"]["nombre_completo"],
                    "modalidad": r["modalidad"],
                    "motivo": r["motivo"],
                }
                for r in proximas
            ],
            {
                "fecha": "Fecha",
                "hora": "Hora",
                "cliente": "Cliente",
                "modalidad": "Modalidad",
                "motivo": "Motivo",
            },
            vacio=(
                "No hay citas agendadas para "
                "los próximos 7 días."
            )
        )


    # --------------------------------------------------------
    # TAREAS PENDIENTES
    # --------------------------------------------------------
    with st.container(key="card_tareas"):

        st.markdown(
            (
                '<div class="panel-section-title">'
                'Tareas pendientes'
                '</div>'
                '<div class="panel-section-subtitle">'
                f'{len(tareas)} tareas pendientes'
                '</div>'
            ),
            unsafe_allow_html=True
        )

        ui.tabla(
            [
                {
                    "tarea": t["descripcion"],
                    "cliente": (
                        t.get("cliente") or {}
                    ).get("nombre_completo"),
                    "limite": (
                        ui.fecha_corta(t["fecha_limite"])
                        if t.get("fecha_limite")
                        else ""
                    ),
                }
                for t in tareas_ordenadas
            ],
            {
                "tarea": "Tarea",
                "cliente": "Cliente",
                "limite": "Fecha límite",
            },
            vacio="Sin tareas pendientes."
        )


# ============================================================
# COLUMNA DERECHA
# ============================================================
with der:

    # --------------------------------------------------------
    # AUDIENCIAS Y PLAZOS
    # --------------------------------------------------------
    with st.container(key="card_audiencias"):

        st.markdown(
            (
                '<div class="panel-section-title">'
                'Audiencias y plazos'
                '</div>'
                '<div class="panel-section-subtitle">'
                'Próximos 14 días'
                '</div>'
            ),
            unsafe_allow_html=True
        )

        ui.tabla(
            [
                {
                    "fecha": ui.fecha_larga(
                        e["fecha"]
                    ),
                    "hora": ui.hora(
                        e["hora"]
                    ),
                    "tipo": e["tipo_evento"],
                    "causa": (
                        e.get("caso") or {}
                    ).get("rol_causa"),
                    "lugar": (
                        e["lugar"]
                        or e["modalidad"]
                    ),
                }
                for e in audiencias
            ],
            {
                "fecha": "Fecha",
                "hora": "Hora",
                "tipo": "Tipo",
                "causa": "Rol",
                "lugar": "Lugar / modalidad",
            },
            vacio=(
                "Sin audiencias ni plazos "
                "en los próximos 14 días."
            )
        )


    # --------------------------------------------------------
    # CUOTAS VENCIDAS
    # --------------------------------------------------------
    with st.container(key="card_cuotas"):

        st.markdown(
            (
                '<div class="panel-section-title">'
                'Cuotas vencidas'
                '</div>'
                '<div class="panel-section-subtitle">'
                + (
                    f'{ui.clp(saldo_vencido)} pendiente de cobro'
                    if vencidas
                    else 'Sin pagos atrasados'
                )
                + '</div>'
            ),
            unsafe_allow_html=True
        )

        ui.tabla(
            [
                {
                    "cliente": c["nombre_completo"],
                    "acuerdo": c["id_acuerdo"],
                    "cuota": c["numero_cuota"],
                    "vence": ui.fecha_corta(
                        c["fecha_vencimiento"]
                    ),
                    "saldo": ui.clp(
                        c["saldo_cuota"]
                    ),
                }
                for c in vencidas
            ],
            {
                "cliente": "Cliente",
                "acuerdo": "Acuerdo",
                "cuota": "N° cuota",
                "vence": "Vencimiento",
                "saldo": "Saldo",
            },
            vacio="No hay cuotas vencidas."
        )


# ============================================================
# PIE DEL PANEL
# ============================================================
st.caption(
    "Panel privado de NU Abogados · "
    "Información visible únicamente para usuarios autorizados."
)
