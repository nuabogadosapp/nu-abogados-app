from pathlib import Path

import streamlit as st


# ============================================================
# ESTILOS
# ============================================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at top right,
            rgba(212,175,106,.12),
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
   NAVEGACIÓN
   ========================================================= */

.top-brand {
    font-size: 21px;
    font-weight: 800;
    color: #102A43;
    line-height: 1.1;
}

.top-brand span {
    color: #C59B52;
}

.top-sub {
    color: #8A94A6;
    font-size: 10px;
    margin-top: 4px;
    letter-spacing: .5px;
}


/* Page links */

div[data-testid="stPageLink"] a {
    border-radius: 10px !important;
    min-height: 42px !important;
    font-weight: 700 !important;
    transition: all .2s ease !important;
    text-decoration: none !important;
}

div[data-testid="stPageLink"] a:hover {
    transform: translateY(-1px);
}


/* AGENDAR — DORADO */

.st-key-nav_reservar_top div[data-testid="stPageLink"] a,
.st-key-nav_reservar_hero div[data-testid="stPageLink"] a,
.st-key-nav_reservar_final div[data-testid="stPageLink"] a {

    background: #C59B52 !important;
    border: 1px solid #C59B52 !important;
    color: #FFFFFF !important;
}

.st-key-nav_reservar_top div[data-testid="stPageLink"] a:hover,
.st-key-nav_reservar_hero div[data-testid="stPageLink"] a:hover,
.st-key-nav_reservar_final div[data-testid="stPageLink"] a:hover {

    background: #B78C45 !important;
    border-color: #B78C45 !important;
    color: #FFFFFF !important;
}


/* ACCESO ABOGADOS */

.st-key-nav_acceso div[data-testid="stPageLink"] a {

    background: #FFFFFF !important;
    border: 1px solid #D9DEE7 !important;
    color: #12263F !important;
}

.st-key-nav_acceso div[data-testid="stPageLink"] a:hover {

    background: #FFF9EC !important;
    border-color: #C59B52 !important;
    color: #A9823B !important;
}


/* =========================================================
   HERO
   ========================================================= */

.hero-wrap {
    background:
        linear-gradient(
            125deg,
            #0D2239 0%,
            #122E4D 55%,
            #173C60 100%
        );

    border-radius: 24px;
    padding: 58px 58px;
    position: relative;
    overflow: hidden;

    box-shadow:
        0 18px 50px
        rgba(18,38,63,.14);
}

.hero-wrap:after {

    content: "";

    position: absolute;

    width: 280px;
    height: 280px;

    border-radius: 50%;

    background:
        rgba(212,175,106,.10);

    right: -80px;
    top: -90px;
}

.hero-tag {

    display: inline-block;

    background:
        rgba(212,175,106,.13);

    color: #E6C987;

    border:
        1px solid
        rgba(212,175,106,.32);

    border-radius: 999px;

    padding: 7px 12px;

    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;

    margin-bottom: 19px;
}

.hero-title {

    color: white;

    font-size: 48px;
    line-height: 1.08;
    font-weight: 800;

    max-width: 760px;

    margin-bottom: 18px;
}

.hero-title span {
    color: #E2BE75;
}

.hero-description {

    color: #D2DCE6;

    font-size: 15px;
    line-height: 1.8;

    max-width: 670px;
}

.hero-detail {

    color: #9FB3C7;

    font-size: 11px;

    margin-top: 20px;
}

.hero-side {

    background: white;

    border-radius: 18px;

    padding: 26px;

    box-shadow:
        0 14px 35px
        rgba(16,24,40,.10);
}

.hero-side-label {

    color: #A9823B;

    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.1px;

    margin-bottom: 10px;
}

.hero-side-title {

    color: #12263F;

    font-size: 21px;
    font-weight: 800;

    margin-bottom: 8px;
}

.hero-side-text {

    color: #667085;

    font-size: 12px;
    line-height: 1.65;
}

.hero-side-time {

    color: #12263F;

    font-size: 14px;
    font-weight: 800;

    margin-top: 16px;
    padding-top: 15px;

    border-top:
        1px solid #ECEFF3;
}


/* =========================================================
   SECCIONES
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

    font-size: 30px;
    font-weight: 800;

    margin-bottom: 8px;
}

.section-text {

    color: #667085;

    font-size: 13px;
    line-height: 1.7;

    max-width: 780px;
}


/* =========================================================
   SERVICIOS
   ========================================================= */

.service-card {

    background: white;

    border:
        1px solid #E4E7EC;

    border-radius: 16px;

    padding: 23px;

    min-height: 175px;

    box-shadow:
        0 6px 18px
        rgba(16,24,40,.035);

    position: relative;

    overflow: hidden;
}

.service-card:before {

    content: "";

    position: absolute;

    height: 4px;

    left: 0;
    right: 0;
    top: 0;

    background:
        linear-gradient(
            90deg,
            #C59B52,
            #E1C481
        );
}

.service-icon {

    color: #C59B52;

    font-size: 22px;

    margin-bottom: 13px;

    font-weight: 800;
}

.service-title {

    color: #12263F;

    font-size: 16px;
    font-weight: 800;

    margin-bottom: 7px;
}

.service-text {

    color: #667085;

    font-size: 11px;
    line-height: 1.65;
}


/* =========================================================
   ÁREAS
   ========================================================= */

.area-card {

    background: #12263F;

    border-radius: 15px;

    padding: 20px;

    min-height: 130px;

    border-bottom:
        4px solid #D4AF6A;
}

.area-title {

    color: white;

    font-size: 14px;
    font-weight: 800;

    margin-bottom: 7px;
}

.area-text {

    color: #C5D1DC;

    font-size: 10.5px;
    line-height: 1.6;
}


/* =========================================================
   CÓMO AGENDAR
   ========================================================= */

.step-card {

    background: white;

    border:
        1px solid #E4E7EC;

    border-radius: 16px;

    padding: 22px;

    min-height: 165px;
}

.step-number {

    width: 38px;
    height: 38px;

    border-radius: 11px;

    background:
        linear-gradient(
            135deg,
            #12263F,
            #254D74
        );

    color: white;

    display: flex;

    align-items: center;
    justify-content: center;

    font-size: 13px;
    font-weight: 800;

    margin-bottom: 15px;

    box-shadow:
        0 6px 14px
        rgba(18,38,63,.15);
}

.step-title {

    color: #12263F;

    font-size: 15px;
    font-weight: 800;

    margin-bottom: 7px;
}

.step-text {

    color: #667085;

    font-size: 11px;
    line-height: 1.65;
}


/* =========================================================
   SOBRE EL ESTUDIO
   ========================================================= */

.about-panel {

    background:
        linear-gradient(
            135deg,
            #12263F 0%,
            #183B5D 100%
        );

    border-radius: 22px;

    padding: 34px;

    box-shadow:
        0 15px 38px
        rgba(18,38,63,.12);
}

.about-kicker {

    color: #DDBB76;

    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.3px;

    margin-bottom: 8px;
}

.about-name {

    color: white;

    font-size: 28px;
    font-weight: 800;

    margin-bottom: 7px;
}

.about-role {

    color: #C9D5DF;

    font-size: 12px;
    line-height: 1.65;

    margin-bottom: 18px;

    font-weight: 600;
}

.about-text {

    color: #D3DCE5;

    font-size: 12px;
    line-height: 1.85;
}

.about-highlight {

    color: #E2BE75;

    font-weight: 700;
}


/* FOTO SERGIO */

.st-key-foto_sergio [data-testid="stImage"] {

    background: #D4AF6A;

    padding: 5px;

    border-radius: 21px;

    box-shadow:
        0 14px 35px
        rgba(16,24,40,.12);
}

.st-key-foto_sergio [data-testid="stImage"] img {

    border-radius: 16px;
}


/* =========================================================
   CTA FINAL
   ========================================================= */

.final-cta {

    background:
        linear-gradient(
            115deg,
            #B78C45 0%,
            #D4AF6A 100%
        );

    border-radius: 20px;

    padding: 34px 38px;

    box-shadow:
        0 15px 35px
        rgba(181,139,69,.16);
}

.final-kicker {

    color: #61471E;

    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;

    margin-bottom: 7px;
}

.final-title {

    color: white;

    font-size: 27px;
    font-weight: 800;

    margin-bottom: 7px;
}

.final-text {

    color: #FFF9EC;

    font-size: 12px;
    line-height: 1.7;
}


/* =========================================================
   FOOTER
   ========================================================= */

.footer {

    background: #10253B;

    border-radius: 14px;

    padding: 20px 24px;

    color: #BFCAD5;

    font-size: 10.5px;
    line-height: 1.8;

    margin-top: 42px;
}

.footer strong {
    color: white;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media(max-width:900px) {

    .block-container {

        padding-left: 18px;
        padding-right: 18px;
    }

    .hero-wrap {

        padding: 38px 27px;
    }

    .hero-title {

        font-size: 34px;
    }
}

</style>
""")


# ============================================================
# NAVEGACIÓN
# ============================================================

logo, espacio, reserva, acceso = st.columns(
    [1.55, 4.5, 1.35, 1.4],
    vertical_alignment="center"
)


with logo:

    st.html("""
    <div class="top-brand">
        <span>NU</span> Abogados
    </div>

    <div class="top-sub">
        NAVARRO & URRA ABOGADOS
    </div>
    """)


# ============================================================
# AGENDAR CITA
# ============================================================

with reserva:

    with st.container(
        key="nav_reservar_top"
    ):

        st.page_link(
            "paginas/publico_agendar.py",
            label="Agendar cita",
            icon=":material/calendar_month:",
            use_container_width=True
        )


# ============================================================
# ACCESO ABOGADOS
# ============================================================

with acceso:

    with st.container(
        key="nav_acceso"
    ):

        st.page_link(
            "paginas/acceso.py",
            label="Acceso abogados",
            icon=":material/lock:",
            use_container_width=True
        )


# ============================================================
# HERO
# ============================================================

st.html(
    "<div style='height:22px'></div>"
)


hero_izq, hero_der = st.columns(
    [1.7, .75],
    gap="large",
    vertical_alignment="center"
)


with hero_izq:

    st.html("""
    <div class="hero-wrap">

        <div class="hero-tag">
            ESTUDIO JURÍDICO · ATENCIÓN PRESENCIAL Y ONLINE
        </div>

        <div class="hero-title">
            Asesoría legal clara,
            <span>cercana y profesional</span>
        </div>

        <div class="hero-description">
            Elija un horario disponible, explíquenos brevemente
            su situación y reserve directamente una reunión
            con el estudio. Sin crear una cuenta.
        </div>

        <div class="hero-detail">
            Lunes a viernes · 09:00 a 16:00 hrs. ·
            Reuniones de 1 hora
        </div>

    </div>
    """)


    b1, b2 = st.columns(
        [1.05, 1.4]
    )


    with b1:

        with st.container(
            key="nav_reservar_hero"
        ):

            st.page_link(
                "paginas/publico_agendar.py",
                label="Ver horarios y agendar",
                icon=":material/event_available:",
                use_container_width=True
            )


with hero_der:

    st.html("""
    <div class="hero-side">

        <div class="hero-side-label">
            ATENCIÓN DEL ESTUDIO
        </div>

        <div class="hero-side-title">
            Reserve su consulta
        </div>

        <div class="hero-side-text">
            Atención presencial en La Serena
            o mediante reunión online.
        </div>

        <div class="hero-side-time">
            Lunes a viernes<br>
            09:00 – 16:00 hrs.
        </div>

    </div>
    """)


    st.html(
        "<div style='height:15px'></div>"
    )


    st.image(
        "assets/logo_estudio.jpg",
        width="stretch"
    )


# ============================================================
# SERVICIOS
# ============================================================

st.html(
    "<div style='height:55px'></div>"
)


st.html("""
<div class="section-kicker">
    SERVICIOS
</div>

<div class="section-title">
    ¿Cómo podemos ayudarle?
</div>

<div class="section-text">
    Atención jurídica personalizada desde la primera consulta
    hasta el seguimiento y representación de cada asunto.
</div>
""")


st.html(
    "<div style='height:18px'></div>"
)


s1, s2, s3 = st.columns(
    3,
    gap="medium"
)


with s1:

    st.html("""
    <div class="service-card">

        <div class="service-icon">
            01
        </div>

        <div class="service-title">
            Consulta inicial
        </div>

        <div class="service-text">
            Revisión de su situación, antecedentes
            y alternativas jurídicas disponibles.
        </div>

    </div>
    """)


with s2:

    st.html("""
    <div class="service-card">

        <div class="service-icon">
            02
        </div>

        <div class="service-title">
            Seguimiento de casos
        </div>

        <div class="service-text">
            Acompañamiento, reuniones y revisión
            de los avances de su asunto.
        </div>

    </div>
    """)


with s3:

    st.html("""
    <div class="service-card">

        <div class="service-icon">
            03
        </div>

        <div class="service-title">
            Audiencias y trámites
        </div>

        <div class="service-text">
            Representación y gestión de actuaciones,
            audiencias y plazos jurídicos.
        </div>

    </div>
    """)


# ============================================================
# ÁREAS
# ============================================================

st.html(
    "<div style='height:52px'></div>"
)


st.html("""
<div class="section-kicker">
    ESPECIALIZACIÓN
</div>

<div class="section-title">
    Áreas de atención
</div>
""")


st.html(
    "<div style='height:16px'></div>"
)


a1, a2, a3, a4 = st.columns(
    4,
    gap="medium"
)


with a1:

    st.html("""
    <div class="area-card">

        <div class="area-title">
            Derecho Civil
        </div>

        <div class="area-text">
            Asesoría y representación en asuntos
            y conflictos de carácter civil.
        </div>

    </div>
    """)


with a2:

    st.html("""
    <div class="area-card">

        <div class="area-title">
            Familia
        </div>

        <div class="area-text">
            Orientación y representación
            en materias de derecho de familia.
        </div>

    </div>
    """)


with a3:

    st.html("""
    <div class="area-card">

        <div class="area-title">
            Laboral
        </div>

        <div class="area-text">
            Asesoría y representación
            en conflictos y materias laborales.
        </div>

    </div>
    """)


with a4:

    st.html("""
    <div class="area-card">

        <div class="area-title">
            Empresas y contratos
        </div>

        <div class="area-text">
            Asesoría jurídica empresarial,
            contratos y asuntos comerciales.
        </div>

    </div>
    """)


# ============================================================
# CÓMO AGENDAR
# ============================================================

st.html(
    "<div style='height:55px'></div>"
)


st.html("""
<div class="section-kicker">
    RESERVA ONLINE
</div>

<div class="section-title">
    Reserve su reunión en tres pasos
</div>

<div class="section-text">
    No necesita registrarse ni crear una cuenta.
</div>
""")


st.html(
    "<div style='height:17px'></div>"
)


p1, p2, p3 = st.columns(
    3,
    gap="medium"
)


with p1:

    st.html("""
    <div class="step-card">

        <div class="step-number">
            1
        </div>

        <div class="step-title">
            Elija un horario
        </div>

        <div class="step-text">
            Revise los bloques disponibles
            y seleccione el que más le acomode.
        </div>

    </div>
    """)


with p2:

    st.html("""
    <div class="step-card">

        <div class="step-number">
            2
        </div>

        <div class="step-title">
            Complete sus datos
        </div>

        <div class="step-text">
            Ingrese su información de contacto,
            modalidad y motivo de consulta.
        </div>

    </div>
    """)


with p3:

    st.html("""
    <div class="step-card">

        <div class="step-number">
            3
        </div>

        <div class="step-title">
            Reciba su confirmación
        </div>

        <div class="step-text">
            Al finalizar obtendrá el código
            y los datos de su reserva.
        </div>

    </div>
    """)


# ============================================================
# SOBRE EL ESTUDIO
# ============================================================

st.html(
    "<div style='height:60px'></div>"
)


foto, perfil = st.columns(
    [.72, 1.55],
    gap="large",
    vertical_alignment="center"
)


with foto:

    with st.container(
        key="foto_sergio"
    ):

        ruta_foto = Path(
            "assets/sergio_oficina.jpg"
        )


        if ruta_foto.exists():

            st.image(
                str(ruta_foto),
                width="stretch"
            )


        else:

            st.warning(
                "Falta subir la foto correcta como "
                "assets/sergio_oficina.jpg"
            )


with perfil:

    st.html("""
    <div class="about-panel">

        <div class="about-kicker">
            SOBRE EL ESTUDIO
        </div>

        <div class="about-name">
            Sergio Felipe Urra Pizarro
        </div>

        <div class="about-role">
            Abogado · Licenciado en Ciencias Jurídicas,
            Universidad Pedro de Valdivia ·
            Magíster en Derecho con mención en Derecho
            Laboral & Empresa, Universidad Católica del Norte
        </div>

        <div class="about-text">

            <span class="about-highlight">
                NU Abogados
            </span>

            es un estudio jurídico con más de quince años
            de experiencia dedicado a materias civiles,
            laborales, familia, asesoría a empresas y contratos.

            <br><br>

            Sergio Felipe Urra Pizarro ejerce como abogado
            desde el año 2014 y desarrolla una atención
            personalizada orientada a entregar soluciones
            jurídicas claras y responsables.

        </div>

    </div>
    """)


# ============================================================
# CTA FINAL
# ============================================================

st.html(
    "<div style='height:55px'></div>"
)


cta1, cta2 = st.columns(
    [2.1, 1],
    gap="large",
    vertical_alignment="center"
)


with cta1:

    st.html("""
    <div class="final-cta">

        <div class="final-kicker">
            AGENDE SU CONSULTA
        </div>

        <div class="final-title">
            ¿Necesita orientación jurídica?
        </div>

        <div class="final-text">
            Revise los horarios disponibles y reserve
            una reunión presencial u online con el estudio.
        </div>

    </div>
    """)


with cta2:

    with st.container(
        key="nav_reservar_final"
    ):

        st.page_link(
            "paginas/publico_agendar.py",
            label="Ver horas disponibles",
            icon=":material/calendar_month:",
            use_container_width=True
        )


# ============================================================
# FOOTER
# ============================================================

st.html("""
<div class="footer">

    <strong>
        NU Abogados
    </strong>

    <br>

    Calle Pedro Pablo Muñoz N° 282,
    Departamento B, La Serena

    <br>

    +56 9 7879 7429 ·
    sergiourra.oficina@gmail.com

</div>
""")
