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
    background: #F6F8FB;
}

section[data-testid="stSidebar"] {
    display: none;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none;
}

.block-container {
    max-width: 1320px;
    padding-top: 28px;
    padding-bottom: 55px;
    padding-left: 36px;
    padding-right: 36px;
}

.brand {
    color: #12263F;
    font-size: 19px;
    font-weight: 800;
}

.brand-sub {
    color: #98A2B3;
    font-size: 10px;
    margin-top: 2px;
}

.hero {
    background: #12263F;
    border-radius: 18px;
    padding: 48px 52px;
    margin-top: 28px;
    margin-bottom: 34px;
}

.hero-eyebrow {
    color: #D4AF6A;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.2px;
    margin-bottom: 12px;
}

.hero-title {
    color: white;
    font-size: 42px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 16px;
}

.hero-text {
    color: #DCE6F0;
    font-size: 14px;
    line-height: 1.7;
    max-width: 650px;
}

.hero-small {
    color: #AEBECD;
    font-size: 11px;
    margin-top: 15px;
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
    line-height: 1.6;
    margin-bottom: 20px;
}

.card {
    background: white;
    border: 1px solid #E4E7EC;
    border-radius: 14px;
    padding: 20px;
    min-height: 150px;
    box-shadow: 0 4px 14px rgba(16,24,40,.025);
}

.card-title {
    color: #12263F;
    font-size: 15px;
    font-weight: 800;
    margin-bottom: 8px;
}

.card-text {
    color: #667085;
    font-size: 11px;
    line-height: 1.65;
}

.number {
    width: 29px;
    height: 29px;
    border-radius: 50%;
    background: #12263F;
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 800;
    margin-bottom: 12px;
}

.area {
    background: white;
    border: 1px solid #E4E7EC;
    border-radius: 13px;
    padding: 17px;
    min-height: 105px;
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

.about {
    background: white;
    border: 1px solid #E4E7EC;
    border-radius: 18px;
    padding: 28px;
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
    margin-bottom: 8px;
}

.about-role {
    color: #667085;
    font-size: 12px;
    font-weight: 600;
    line-height: 1.6;
    margin-bottom: 16px;
}

.about-text {
    color: #667085;
    font-size: 12px;
    line-height: 1.8;
}

.cta {
    background: #12263F;
    border-radius: 18px;
    padding: 28px 32px;
}

.cta-title {
    color: white;
    font-size: 23px;
    font-weight: 800;
    margin-bottom: 7px;
}

.cta-text {
    color: #C8D4DF;
    font-size: 12px;
    line-height: 1.7;
}

.footer {
    border-top: 1px solid #E4E7EC;
    padding-top: 20px;
    margin-top: 40px;
    color: #667085;
    font-size: 10.5px;
    line-height: 1.8;
}

[data-testid="stImage"] img {
    border-radius: 16px;
}

div[data-testid="stPageLink"] a {
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 42px;
}

@media(max-width:900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
    }

    .hero {
        padding: 32px 25px;
    }

    .hero-title {
        font-size: 32px;
    }
}

</style>
""")


# ============================================================
# CABECERA
# ============================================================
c1, c2, c3, c4 = st.columns(
    [1.6, 4.2, 1.25, 1.4],
    vertical_alignment="center"
)

with c1:
    st.html("""
    <div class="brand">NU Abogados</div>
    <div class="brand-sub">Navarro & Urra Abogados</div>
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
h1, h2 = st.columns(
    [1.7, 0.75],
    gap="large",
    vertical_alignment="center"
)

with h1:
    st.html("""
    <div class="hero">
        <div class="hero-eyebrow">
            ESTUDIO JURÍDICO · ATENCIÓN PRESENCIAL Y ONLINE
        </div>

        <div class="hero-title">
            Asesoría legal clara, con hora agendada en minutos
        </div>

        <div class="hero-text">
            Elija un horario disponible, cuéntenos brevemente
            su situación y reciba la confirmación de su reunión.
            No necesita crear una cuenta.
        </div>

        <div class="hero-small">
            Lunes a viernes · 09:00 a 16:00 hrs. · Reuniones de 1 hora
        </div>
    </div>
    """)

    b1, b2 = st.columns([1, 1.3])

    with b1:
        st.page_link(
            "paginas/publico_agendar.py",
            label="Ver horarios y agendar",
            icon=":material/event_available:",
            use_container_width=True
        )

with h2:
    st.image(
        "assets/logo_estudio.jpg",
        width="stretch"
    )


# ============================================================
# SERVICIOS
# ============================================================
st.html("<div style='height:32px'></div>")

st.html("""
<div class="section-title">Servicios</div>
<div class="section-text">
    Atención jurídica personalizada durante las distintas
    etapas de cada asunto.
</div>
""")

s1, s2, s3 = st.columns(3, gap="medium")

with s1:
    st.html("""
    <div class="card">
        <div class="card-title">Consulta inicial</div>
        <div class="card-text">
            Reunión de una hora para revisar su situación,
            antecedentes y alternativas jurídicas disponibles.
        </div>
    </div>
    """)

with s2:
    st.html("""
    <div class="card">
        <div class="card-title">Seguimiento de su caso</div>
        <div class="card-text">
            Acompañamiento durante el desarrollo del asunto,
            reuniones periódicas y revisión de avances.
        </div>
    </div>
    """)

with s3:
    st.html("""
    <div class="card">
        <div class="card-title">Audiencias y trámites</div>
        <div class="card-text">
            Representación y gestión jurídica relacionada
            con actuaciones, audiencias y plazos.
        </div>
    </div>
    """)


# ============================================================
# ÁREAS
# ============================================================
st.html("<div style='height:42px'></div>")

st.html("""
<div class="section-title">Áreas de especialización</div>
""")

a1, a2, a3, a4 = st.columns(4, gap="medium")

with a1:
    st.html("""
    <div class="area">
        <div class="area-title">Civil</div>
        <div class="area-text">
            Asesoría y representación en materias de carácter civil.
        </div>
    </div>
    """)

with a2:
    st.html("""
    <div class="area">
        <div class="area-title">Familia</div>
        <div class="area-text">
            Orientación y representación en asuntos de familia.
        </div>
    </div>
    """)

with a3:
    st.html("""
    <div class="area">
        <div class="area-title">Laboral</div>
        <div class="area-text">
            Asesoría en conflictos y procedimientos laborales.
        </div>
    </div>
    """)

with a4:
    st.html("""
    <div class="area">
        <div class="area-title">Empresas y contratos</div>
        <div class="area-text">
            Asesoría a empresas y apoyo en materias contractuales.
        </div>
    </div>
    """)


# ============================================================
# CÓMO AGENDAR
# ============================================================
st.html("<div style='height:42px'></div>")

st.html("""
<div class="section-title">¿Cómo agendar?</div>
<div class="section-text">
    Reserve una reunión en tres pasos.
</div>
""")

p1, p2, p3 = st.columns(3, gap="medium")

with p1:
    st.html("""
    <div class="card">
        <div class="number">1</div>
        <div class="card-title">Elija un horario</div>
        <div class="card-text">
            Seleccione uno de los bloques disponibles
            de lunes a viernes.
        </div>
    </div>
    """)

with p2:
    st.html("""
    <div class="card">
        <div class="number">2</div>
        <div class="card-title">Complete sus datos</div>
        <div class="card-text">
            Ingrese RUT, nombre, teléfono, correo,
            modalidad y motivo de consulta.
        </div>
    </div>
    """)

with p3:
    st.html("""
    <div class="card">
        <div class="number">3</div>
        <div class="card-title">Reciba su confirmación</div>
        <div class="card-text">
            Al finalizar verá los datos y el código
            correspondiente a su reserva.
        </div>
    </div>
    """)


# ============================================================
# SOBRE EL ESTUDIO
# ============================================================
st.html("<div style='height:48px'></div>")

foto, info = st.columns(
    [0.72, 1.65],
    gap="large",
    vertical_alignment="center"
)

with foto:
    st.image(
        "assets/sergio.jpg",
        width="stretch"
    )

with info:
    st.html("""
    <div class="about">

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
st.html("<div style='height:45px'></div>")

cta1, cta2 = st.columns(
    [2.2, 1],
    gap="large",
    vertical_alignment="center"
)

with cta1:
    st.html("""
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
st.html("""
<div class="footer">
    <b>NU Abogados</b><br>
    Calle Pedro Pablo Muñoz N° 282, Departamento B, La Serena<br>
    +56 9 7879 7429 · sergiourra.oficina@gmail.com
    <br><br>
    Sus datos personales se utilizan únicamente
    para gestionar la atención solicitada.
</div>
""")
