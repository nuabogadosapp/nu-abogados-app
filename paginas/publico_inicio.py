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
        radial-gradient(circle at top right, rgba(212,175,106,.12), transparent 28%),
        #F7F8FA;
}

section[data-testid="stSidebar"] {
    display: none;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none;
}

header[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

.block-container {
    max-width: 1380px;
    padding-top: 18px;
    padding-bottom: 36px;
    padding-left: 34px;
    padding-right: 34px;
}


/* =========================================================
   NAVEGACIÓN SUPERIOR
   ========================================================= */

.top-logo-wrap {
    display: flex;
    align-items: center;
    min-height: 62px;
}

.top-sub {
    color: #8A94A6;
    font-size: 10px;
    margin-top: 4px;
    letter-spacing: .5px;
}

div[data-testid="stPageLink"] a {
    font-family: 'Manrope', sans-serif !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    font-weight: 700 !important;
    transition: all .2s ease !important;
    text-decoration: none !important;
}

div[data-testid="stPageLink"] a:hover {
    transform: translateY(-1px);
}


/* BOTÓN AGENDAR */

.st-key-nav_reservar_top div[data-testid="stPageLink"] a {
    background: #C59B52 !important;
    border: 1px solid #C59B52 !important;
    color: #FFFFFF !important;
}

.st-key-nav_reservar_top div[data-testid="stPageLink"] a:hover {
    background: #B78C45 !important;
    border-color: #B78C45 !important;
    color: #FFFFFF !important;
}


/* BOTÓN ACCESO */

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


/* BOTONES INTERNOS */

.st-key-nav_reservar_hero div[data-testid="stPageLink"] a,
.st-key-nav_reservar_final div[data-testid="stPageLink"] a {
    background: #C59B52 !important;
    border: 1px solid #C59B52 !important;
    color: #FFFFFF !important;
}

.st-key-nav_reservar_hero div[data-testid="stPageLink"] a:hover,
.st-key-nav_reservar_final div[data-testid="stPageLink"] a:hover {
    background: #B78C45 !important;
    border-color: #B78C45 !important;
    color: #FFFFFF !important;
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
    border-radius: 22px;
    padding: 42px 42px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 16px 42px rgba(18,38,63,.12);
    min-height: 365px;
}

.hero-wrap:after {
    content: "";
    position: absolute;
    width: 240px;
    height: 240px;
    border-radius: 50%;
    background: rgba(212,175,106,.10);
    right: -75px;
    top: -78px;
}

.hero-tag {
    display: inline-block;
    background: rgba(212,175,106,.13);
    color: #E6C987;
    border: 1px solid rgba(212,175,106,.32);
    border-radius: 999px;
    padding: 7px 12px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
    margin-bottom: 16px;
}

.hero-title {
    color: white;
    font-size: 44px;
    line-height: 1.08;
    font-weight: 800;
    max-width: 680px;
    margin-bottom: 14px;
}

.hero-title span {
    color: #E2BE75;
}

.hero-description {
    color: #D2DCE6;
    font-size: 15px;
    line-height: 1.75;
    max-width: 640px;
}

.hero-detail {
    color: #9FB3C7;
    font-size: 11px;
    margin-top: 18px;
}

.hero-side {
    background: white;
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 12px 30px rgba(16,24,40,.09);
    min-height: 235px;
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
    font-size: 19px;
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
    margin-top: 14px;
    padding-top: 14px;
    border-top: 1px solid #ECEFF3;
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
    font-size: 28px;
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
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px;
    min-height: 165px;
    box-shadow: 0 6px 18px rgba(16,24,40,.035);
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
    background: linear-gradient(90deg, #C59B52, #E1C481);
}

.service-icon {
    color: #C59B52;
    font-size: 22px;
    margin-bottom: 12px;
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
    padding: 18px;
    min-height: 122px;
    border-bottom: 4px solid #D4AF6A;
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
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 21px;
    min-height: 155px;
}

.step-number {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    background: linear-gradient(135deg, #12263F, #254D74);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 800;
    margin-bottom: 15px;
    box-shadow: 0 6px 14px rgba(18,38,63,.15);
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
    background: linear-gradient(135deg, #12263F 0%, #183B5D 100%);
    border-radius: 22px;
    padding: 30px;
    box-shadow: 0 15px 38px rgba(18,38,63,.12);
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


/* FOTO */

.st-key-foto_sergio [data-testid="stImage"] {
    background: transparent;
    padding: 0;
    border-radius: 18px;
    box-shadow: 0 12px 28px rgba(16,24,40,.10);
}

.st-key-foto_sergio [data-testid="stImage"] img {
    border-radius: 18px;
}


/* =========================================================
   CTA FINAL
   ========================================================= */

.final-cta {
    background: linear-gradient(115deg, #B78C45 0%, #D4AF6A 100%);
    border-radius: 20px;
    padding: 30px 34px;
    box-shadow: 0 15px 35px rgba(181,139,69,.16);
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
    font-size: 26px;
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
    margin-top: 34px;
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
        padding: 32px 24px;
        min-height: auto;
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
    [1.1, 4.4, 1.35, 1.45],
    vertical_alignment="center"
)

with logo:

    ruta_logo = Path("assets/logo_estudio_sin_fondo.png")

    if ruta_logo.exists():
        st.image(str(ruta_logo), width=220)
    else:
        st.markdown(
            """
            <div class="top-logo-wrap">
                <div>
                    <div style="font-size:21px;font-weight:800;color:#102A43;line-height:1.1;">
                        <span style="color:#C59B52;">NU</span> Abogados
                    </div>
                    <div class="top-sub">
                        NAVARRO & URRA ABOGADOS
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

with reserva:

    with st.container(key="nav_reservar_top"):
        st.page_link(
            "paginas/publico_agendar.py",
            label="Agendar cita",
            icon=":material/calendar_month:",
            use_container_width=True
        )

with acceso:

    with st.container(key="nav_acceso"):
        st.page_link(
            "paginas/acceso.py",
            label="Acceso abogados",
            icon=":material/lock:",
            use_container_width=True
        )


# ============================================================
# HERO
# ============================================================

st.html("<div style='height:14px'></div>")

hero_izq, hero_der = st.columns(
    [1.9, .85],
    gap="medium",
    vertical_alignment="top"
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

    st.html("<div style='height:10px'></div>")

    with st.container(key="nav_reservar_hero"):
        st.page_link(
            "paginas/publico_agendar.py",
            label="Ver horarios y agendar",
            icon=":material/event_available:",
            use_container_width=False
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


# ============================================================
# SERVICIOS
# ============================================================

st.html("<div style='height:42px'></div>")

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

st.html("<div style='height:16px'></div>")

s1, s2, s3 = st.columns(3, gap="medium")

with s1:
    st.html("""
    <div class="service-card">
        <div class="service-icon">01</div>
        <div class="service-title">Consulta inicial</div>
        <div class="service-text">
            Revisión de su situación, antecedentes
            y alternativas jurídicas disponibles.
        </div>
    </div>
    """)

with s2:
    st.html("""
    <div class="service-card">
        <div class="service-icon">02</div>
        <div class="service-title">Seguimiento de casos</div>
        <div class="service-text">
            Acompañamiento, reuniones y revisión
            de los avances de su asunto.
        </div>
    </div>
    """)

with s3:
    st.html("""
    <div class="service-card">
        <div class="service-icon">03</div>
        <div class="service-title">Audiencias y trámites</div>
        <div class="service-text">
            Representación y gestión de actuaciones,
            audiencias y plazos jurídicos.
        </div>
    </div>
    """)


# ============================================================
# ÁREAS
# ============================================================

st.html("<div style='height:44px'></div>")

st.html("""
<div class="section-kicker">
    ESPECIALIZACIÓN
</div>

<div class="section-title">
    Áreas de atención
</div>
""")

st.html("<div style='height:16px'></div>")

a1, a2, a3, a4 = st.columns(4, gap="medium")

with a1:
    st.html("""
    <div class="area-card">
        <div class="area-title">Derecho Civil</div>
        <div class="area-text">
            Asesoría y representación en asuntos
            y conflictos de carácter civil.
        </div>
    </div>
    """)

with a2:
    st.html("""
    <div class="area-card">
        <div class="area-title">Familia</div>
        <div class="area-text">
            Orientación y representación
            en materias de derecho de familia.
        </div>
    </div>
    """)

with a3:
    st.html("""
    <div class="area-card">
        <div class="area-title">Laboral</div>
        <div class="area-text">
            Asesoría y representación
            en conflictos y materias laborales.
        </div>
    </div>
    """)

with a4:
    st.html("""
    <div class="area-card">
        <div class="area-title">Empresas y contratos</div>
        <div class="area-text">
            Asesoría jurídica empresarial,
            contratos y asuntos comerciales.
        </div>
    </div>
    """)


# ============================================================
# CÓMO AGENDAR
# ============================================================

st.html("<div style='height:48px'></div>")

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

st.html("<div style='height:16px'></div>")

p1, p2, p3 = st.columns(3, gap="medium")

with p1:
    st.html("""
    <div class="step-card">
        <div class="step-number">1</div>
        <div class="step-title">Elija un horario</div>
        <div class="step-text">
            Revise los bloques disponibles
            y seleccione el que más le acomode.
        </div>
    </div>
    """)

with p2:
    st.html("""
    <div class="step-card">
        <div class="step-number">2</div>
        <div class="step-title">Complete sus datos</div>
        <div class="step-text">
            Ingrese su información de contacto,
            modalidad y motivo de consulta.
        </div>
    </div>
    """)

with p3:
    st.html("""
    <div class="step-card">
        <div class="step-number">3</div>
        <div class="step-title">Reciba su confirmación</div>
        <div class="step-text">
            Al finalizar obtendrá el código
            y los datos de su reserva.
        </div>
    </div>
    """)


# ============================================================
# SOBRE EL ESTUDIO
# ============================================================

st.html("<div style='height:50px'></div>")

foto, perfil = st.columns([.72, 1.55], gap="large", vertical_alignment="center")

with foto:
    with st.container(key="foto_sergio"):
        ruta_foto = Path("assets/sergio_oficina.jpg")

        if ruta_foto.exists():
            st.image(str(ruta_foto), width="stretch")
        else:
            st.warning("Falta subir la foto correcta como assets/sergio_oficina.jpg")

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
            <span class="about-highlight">NU Abogados</span>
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

st.html("<div style='height:45px'></div>")

cta1, cta2 = st.columns([2.1, 1], gap="large", vertical_alignment="center")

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
    with st.container(key="nav_reservar_final"):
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
    <strong>NU Abogados</strong>
    <br>
    Calle Pedro Pablo Muñoz N° 282,
    Departamento B, La Serena
    <br>
    +56 9 7879 7429 ·
    sergiourra.oficina@gmail.com
</div>
""")
