from textwrap import dedent

import streamlit as st


# ============================================================
# FUNCIÓN PARA HTML
# Evita que Streamlit muestre <div> como código
# ============================================================
def html(contenido: str):
    st.markdown(
        dedent(contenido).strip(),
        unsafe_allow_html=True
    )


# ============================================================
# ESTILOS
# ============================================================
html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html,
body,
[class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: #F6F8FB;
}


/* =========================================================
   OCULTAR SIDEBAR EN ZONA PÚBLICA
   ========================================================= */

section[data-testid="stSidebar"] {
    display: none;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none;
}


/* =========================================================
   CONTENEDOR
   ========================================================= */

.block-container {
    max-width: 1380px;
    padding-top: 24px;
    padding-bottom: 50px;
    padding-left: 38px;
    padding-right: 38px;
}


/* =========================================================
   CABECERA
   ========================================================= */

.public-brand {
    color: #12263F;
    font-size: 19px;
    font-weight: 800;
    line-height: 1.1;
}

.public-brand-sub {
    color: #98A2B3;
    font-size: 10px;
    margin-top: 3px;
}


/* =========================================================
   HERO
   ========================================================= */

.hero-box {
    background: #12263F;
    border-radius: 0 0 20px 20px;
    padding: 54px 58px;
    margin-top: 20px;
    margin-bottom: 42px;
}

.hero-eyebrow {
    color: #D4AF6A;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.3px;
    margin-bottom: 12px;
}

.hero-title {
    color: #FFFFFF;
    font-size: 43px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 17px;
}

.hero-description {
    color: #DCE6F0;
    font-size: 14px;
    line-height: 1.75;
    max-width: 680px;
}

.hero-small {
    color: #AEBECD;
    font-size: 11px;
    margin-top: 15px;
}


/* =========================================================
   TITULOS
   ========================================================= */

.section-title {
    color: #101828;
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 7px;
}

.section-description {
    color: #667085;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 20px;
}


/* =========================================================
   SERVICIOS
   ========================================================= */

.card {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 20px;
    height: 155px;
    box-shadow: 0 4px 14px rgba(16,24,40,.025);
}

.card-icon {
    color: #A9823B;
    font-size: 20px;
    margin-bottom: 10px;
}

.card-title {
    color: #12263F;
    font-size: 15px;
    font-weight: 800;
    margin-bottom: 7px;
}

.card-text {
    color: #667085;
    font-size: 11px;
    line-height: 1.6;
}


/* =========================================================
   ÁREAS
   ========================================================= */

.area-card {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 13px;
    padding: 17px;
    min-height: 112px;
}

.area-title {
    color: #12263F;
    font-size: 13px;
    font-weight: 800;
    margin-bottom: 6px;
}

.area-text {
    color: #667085;
    font-size: 10.5px;
    line-height: 1.55;
}


/* =========================================================
   PASOS
   ========================================================= */

.step-card {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 20px;
    min-height: 145px;
}

.step-number {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: #12263F;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 800;
    margin-bottom: 12px;
}

.step-title {
    color: #12263F;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 6px;
}

.step-text {
    color: #667085;
    font-size: 11px;
    line-height: 1.6;
}


/* =========================================================
   SOBRE ESTUDIO
   ========================================================= */

.about-card {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 18px;
    padding: 28px 30px;
}

.about-eyebrow {
    color: #A9823B;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    margin-bottom: 8px;
}

.about-title {
    color: #12263F;
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 7px;
}

.about-role {
    color: #667085;
    font-size: 12px;
    font-weight: 600;
    line-height: 1.65;
    margin-bottom: 17px;
}

.about-text {
    color: #667085;
    font-size: 12px;
    line-height: 1.8;
}


/* =========================================================
   CTA
   ========================================================= */

.cta {
    background: #12263F;
    border-radius: 18px;
    padding: 30px;
}

.cta-title {
    color: #FFFFFF;
    font-size: 24px;
    font-weight: 800;
    margin-bottom: 7px;
}

.cta-text {
    color: #C8D4DF;
    font-size: 12px;
    line-height: 1.7;
}


/* =========================================================
   BOTONES
   ========================================================= */

div[data-testid="stPageLink"] a {
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 42px;
}


/* =========================================================
   IMÁGENES
   ========================================================= */

[data-testid="stImage"] img {
    border-radius: 16px;
}


/* =========================================================
   FOOTER
   ========================================================= */

.footer {
    border-top: 1px solid #E4E7EC;
    margin-top: 45px;
    padding-top: 22px;
    color: #667085;
    font-size: 10.5px;
    line-height: 1.8;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media(max-width:900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
    }

    .hero-box {
        padding: 35px 25px;
    }

    .hero-title {
        font-size: 33px;
    }
}

</style>
""")


# ============================================================
# NAV SUPERIOR
# ============================================================
c1, c2, c3, c4 = st.columns(
    [1.5, 4.3, 1.3, 1.4],
    vertical_alignment="center"
)


with c1:

    html("""
    <div class="public-brand">
        NU Abogados
    </div>

    <div class="public-brand-sub">
        Navarro & Urra Abogados
    </div>
    """)


with c3:

    st.page_link(
        "paginas/publico_agendar.py",
        label="Reservar hora",
        icon=":material/calendar_month:",
        use_container_width=True
    )


with c4:

    st.page_link(
        "paginas/acceso.py",
        label="Acceso abogados",
        icon=":material/lock:",
        use_container_width=True
    )


# ============================================================
# HERO
# ============================================================
hero1, hero2 = st.columns(
    [1.65, 0.75],
    gap="large",
    vertical_alignment="center"
)


with hero1:

    html("""
    <div class="hero-box">

        <div class="hero-eyebrow">
            ESTUDIO JURÍDICO · ATENCIÓN PRESENCIAL Y ONLINE
        </div>

        <div class="hero-title">
            Asesoría legal clara, con hora agendada en minutos
        </div>

        <div class="hero-description">
            Elija un horario disponible, cuéntenos brevemente
            su situación y reciba la confirmación de su reunión.
            No necesita crear una cuenta.
        </div>

        <div class="hero-small">
            Lunes a viernes · 09:00 a 16:00 hrs. · Reuniones de 1 hora
        </div>

    </div>
    """)


    b1, b2 = st.columns(
        [1, 1.2]
    )


    with b1:

        st.page_link(
            "paginas/publico_agendar.py",
            label="Ver horarios y agendar",
            icon=":material/event_available:",
            use_container_width=True
        )


with hero2:

    st.image(
        "assets/logo_estudio.jpg",
        width="stretch"
    )


# ============================================================
# SERVICIOS
# ============================================================
st.markdown("<br>", unsafe_allow_html=True)


html("""
<div class="section-title">
    Servicios
</div>

<div class="section-description">
    Atención jurídica personalizada durante las distintas
    etapas de cada asunto.
</div>
""")


s1, s2, s3 = st.columns(
    3,
    gap="medium"
)


with s1:

    html("""
    <div class="card">

        <div class="card-icon">
            ▢
        </div>

        <div class="card-title">
            Consulta inicial
        </div>

        <div class="card-text">
            Reunión de una hora para revisar su situación,
            antecedentes y las alternativas jurídicas disponibles.
        </div>

    </div>
    """)


with s2:

    html("""
    <div class="card">

        <div class="card-icon">
            ◇
        </div>

        <div class="card-title">
            Seguimiento de su caso
        </div>

        <div class="card-text">
            Acompañamiento durante el desarrollo del asunto,
            reuniones y revisión de avances.
        </div>

    </div>
    """)


with s3:

    html("""
    <div class="card">

        <div class="card-icon">
            ⚖
        </div>

        <div class="card-title">
            Audiencias y trámites
        </div>

        <div class="card-text">
            Apoyo jurídico, representación y gestión de
            actuaciones relacionadas con cada causa.
        </div>

    </div>
    """)


# ============================================================
# ÁREAS
# ============================================================
st.markdown("<br><br>", unsafe_allow_html=True)


html("""
<div class="section-title">
    Áreas de especialización
</div>
""")


a1, a2, a3, a4 = st.columns(
    4,
    gap="medium"
)


with a1:

    html("""
    <div class="area-card">

        <div class="area-title">
            Civil
        </div>

        <div class="area-text">
            Asesoría y representación en materias y
            conflictos de carácter civil.
        </div>

    </div>
    """)


with a2:

    html("""
    <div class="area-card">

        <div class="area-title">
            Familia
        </div>

        <div class="area-text">
            Orientación y representación en asuntos
            relacionados con derecho de familia.
        </div>

    </div>
    """)


with a3:

    html("""
    <div class="area-card">

        <div class="area-title">
            Laboral
        </div>

        <div class="area-text">
            Asesoría en conflictos y procedimientos
            relacionados con materias laborales.
        </div>

    </div>
    """)


with a4:

    html("""
    <div class="area-card">

        <div class="area-title">
            Empresas y contratos
        </div>

        <div class="area-text">
            Asesoría jurídica a empresas y apoyo
            en materias contractuales.
        </div>

    </div>
    """)


# ============================================================
# CÓMO AGENDAR
# ============================================================
st.markdown("<br><br>", unsafe_allow_html=True)


html("""
<div class="section-title">
    ¿Cómo agendar?
</div>

<div class="section-description">
    Reserve una reunión en tres pasos.
</div>
""")


p1, p2, p3 = st.columns(
    3,
    gap="medium"
)


with p1:

    html("""
    <div class="step-card">

        <div class="step-number">
            1
        </div>

        <div class="step-title">
            Elija un horario
        </div>

        <div class="step-text">
            Seleccione uno de los bloques disponibles
            de lunes a viernes.
        </div>

    </div>
    """)


with p2:

    html("""
    <div class="step-card">

        <div class="step-number">
            2
        </div>

        <div class="step-title">
            Complete sus datos
        </div>

        <div class="step-text">
            Ingrese RUT, nombre, teléfono, correo,
            modalidad y motivo de su consulta.
        </div>

    </div>
    """)


with p3:

    html("""
    <div class="step-card">

        <div class="step-number">
            3
        </div>

        <div class="step-title">
            Reciba su confirmación
        </div>

        <div class="step-text">
            Al finalizar verá los datos y código
            correspondiente a su reserva.
        </div>

    </div>
    """)


# ============================================================
# SOBRE EL ESTUDIO
# ============================================================
st.markdown("<br><br>", unsafe_allow_html=True)


foto, informacion = st.columns(
    [0.7, 1.7],
    gap="large",
    vertical_alignment="center"
)


with foto:

    # IMPORTANTE:
    # Reemplazar assets/sergio.jpg por la foto obtenida de DATOS.docx
    st.image(
        "assets/sergio.jpg",
        width="stretch"
    )


with informacion:

    html("""
    <div class="about-card">

        <div class="about-eyebrow">
            SOBRE EL ESTUDIO
        </div>

        <div class="about-title">
            Sergio Felipe Urra Pizarro
        </div>

        <div class="about-role">
            Abogado · Licenciado en Ciencias Jurídicas,
            Universidad Pedro de Valdivia ·
            Magíster en Derecho con mención en Derecho
            Laboral & Empresa, Universidad Católica del Norte
        </div>

        <div class="about-text">

            NU Abogados es un estudio jurídico con más de
            quince años de experiencia dedicado a materias
            civiles, laborales, familia, asesoría a empresas
            y contratos.

            <br><br>

            Sergio Felipe Urra Pizarro ejerce como abogado
            desde el año 2014 y desarrolla atención jurídica
            personalizada para personas y empresas.

        </div>

    </div>
    """)


# ============================================================
# CTA
# ============================================================
st.markdown("<br><br>", unsafe_allow_html=True)


cta1, cta2 = st.columns(
    [2.2, 1],
    gap="large",
    vertical_alignment="center"
)


with cta1:

    html("""
    <div class="cta">

        <div class="cta-title">
            ¿Necesita orientación jurídica?
        </div>

        <div class="cta-text">
            Revise los horarios disponibles y reserve
            directamente una reunión presencial u online.
        </div>

    </div>
    """)


with cta2:

    st.page_link(
        "paginas/publico_agendar.py",
        label="Ver horas disponibles",
        icon=":material/calendar_month:",
        use_container_width=True
    )


# ============================================================
# FOOTER
# ============================================================
html("""
<div class="footer">

    <b>NU Abogados</b><br>

    Calle Pedro Pablo Muñoz N° 282,
    Departamento B, La Serena<br>

    +56 9 7879 7429 · sergiourra.oficina@gmail.com

    <br><br>

    Sus datos personales se utilizan únicamente
    para gestionar la atención solicitada.

</div>
""")
