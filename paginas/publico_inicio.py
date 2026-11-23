import streamlit as st


# ============================================================
# ESTILOS GENERALES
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
    background: #F8FAFC;
}


/* =========================================================
   OCULTAR MENÚ LATERAL EN SITIO PÚBLICO
   ========================================================= */

section[data-testid="stSidebar"] {
    display: none;
}

[data-testid="stSidebarCollapsedControl"] {
    display: none;
}


/* =========================================================
   CONTENIDO GENERAL
   ========================================================= */

.block-container {
    max-width: 1250px;
    padding-top: 28px;
    padding-bottom: 60px;
    padding-left: 32px;
    padding-right: 32px;
}


/* =========================================================
   CABECERA
   ========================================================= */

.public-header {
    background: #FFFFFF;
    border: 1px solid #EAECF0;
    border-radius: 16px;
    padding: 12px 18px;
    margin-bottom: 34px;
    box-shadow:
        0 4px 18px rgba(16,24,40,0.035);
}

.brand-small {
    color: #12263F;
    font-size: 17px;
    font-weight: 800;
    margin: 0;
}

.brand-sub {
    color: #98A2B3;
    font-size: 11px;
    margin-top: 1px;
}


/* =========================================================
   HERO
   ========================================================= */

.hero-eyebrow {
    color: #A9823B;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.4px;
    margin-bottom: 12px;
}

.hero-title {
    color: #12263F;
    font-size: 48px;
    line-height: 1.08;
    font-weight: 800;
    margin-bottom: 18px;
    max-width: 720px;
}

.hero-text {
    color: #667085;
    font-size: 16px;
    line-height: 1.8;
    max-width: 680px;
    margin-bottom: 22px;
}

.hero-mini {
    color: #667085;
    font-size: 12px;
    line-height: 1.7;
    margin-top: 14px;
}

.hero-info {
    display: inline-block;
    background: #F4F1E9;
    color: #795D2C;
    border-radius: 999px;
    padding: 7px 12px;
    font-size: 11px;
    font-weight: 700;
    margin-bottom: 18px;
}


/* =========================================================
   BOTONES
   ========================================================= */

div[data-testid="stPageLink"] a {
    border-radius: 10px !important;
    font-weight: 700 !important;
    min-height: 44px;
}

.hero-primary div[data-testid="stPageLink"] a {
    background: #12263F !important;
    color: #FFFFFF !important;
    border: 1px solid #12263F !important;
}

.hero-primary div[data-testid="stPageLink"] a:hover {
    background: #1A385C !important;
    color: #FFFFFF !important;
}


/* =========================================================
   SECCIONES
   ========================================================= */

.section-eyebrow {
    color: #A9823B;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.3px;
    margin-bottom: 8px;
}

.section-title {
    color: #101828;
    font-size: 30px;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 10px;
}

.section-text {
    color: #667085;
    font-size: 14px;
    line-height: 1.8;
}


/* =========================================================
   TARJETAS DE SERVICIOS
   ========================================================= */

.service-card {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px;
    min-height: 170px;
    box-shadow:
        0 4px 14px rgba(16,24,40,0.025);
}

.service-number {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: #F4F1E9;
    color: #A9823B;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 800;
    margin-bottom: 15px;
}

.service-title {
    color: #12263F;
    font-size: 16px;
    font-weight: 800;
    margin-bottom: 7px;
}

.service-text {
    color: #667085;
    font-size: 12px;
    line-height: 1.65;
}


/* =========================================================
   ABOGADO
   ========================================================= */

.lawyer-card {
    background: #12263F;
    border-radius: 20px;
    padding: 30px;
    min-height: 100%;
}

.lawyer-eyebrow {
    color: #D4AF6A;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.3px;
    margin-bottom: 10px;
}

.lawyer-title {
    color: #FFFFFF;
    font-size: 28px;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 8px;
}

.lawyer-role {
    color: #DCE6F0;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.6;
    margin-bottom: 18px;
}

.lawyer-text {
    color: #C8D4DF;
    font-size: 13px;
    line-height: 1.8;
}


/* =========================================================
   PASOS
   ========================================================= */

.step-card {
    background: #FFFFFF;
    border: 1px solid #E4E7EC;
    border-radius: 16px;
    padding: 22px;
    min-height: 175px;
}

.step-circle {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: #12263F;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 800;
    margin-bottom: 16px;
}

.step-title {
    color: #101828;
    font-size: 15px;
    font-weight: 800;
    margin-bottom: 7px;
}

.step-text {
    color: #667085;
    font-size: 12px;
    line-height: 1.7;
}


/* =========================================================
   CTA FINAL
   ========================================================= */

.cta-box {
    background: #12263F;
    border-radius: 20px;
    padding: 30px 34px;
    margin-top: 35px;
}

.cta-eyebrow {
    color: #D4AF6A;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.3px;
    margin-bottom: 8px;
}

.cta-title {
    color: #FFFFFF;
    font-size: 28px;
    font-weight: 800;
    margin-bottom: 8px;
}

.cta-text {
    color: #C8D4DF;
    font-size: 13px;
    line-height: 1.7;
}


/* =========================================================
   FOOTER
   ========================================================= */

.footer-line {
    border-top: 1px solid #EAECF0;
    margin-top: 40px;
    padding-top: 22px;
    color: #98A2B3;
    font-size: 11px;
    line-height: 1.7;
}


/* =========================================================
   IMÁGENES
   ========================================================= */

[data-testid="stImage"] img {
    border-radius: 18px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (max-width: 900px) {

    .block-container {
        padding-left: 18px;
        padding-right: 18px;
    }

    .hero-title {
        font-size: 36px;
    }

    .section-title {
        font-size: 26px;
    }

    .lawyer-title {
        font-size: 24px;
    }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# CABECERA SUPERIOR
# ============================================================
with st.container():

    c_logo, c_espacio, c_reserva, c_acceso = st.columns(
        [1.6, 3.7, 1.35, 1.35],
        vertical_alignment="center"
    )

    with c_logo:

        st.markdown(
            """
            <div>
                <div class="brand-small">
                    NU Abogados
                </div>

                <div class="brand-sub">
                    Navarro & Urra Abogados
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c_reserva:

        st.page_link(
            "paginas/publico_agendar.py",
            label="Reservar hora",
            icon=":material/calendar_month:",
            use_container_width=True
        )

    with c_acceso:

        st.page_link(
            "paginas/acceso.py",
            label="Acceso abogados",
            icon=":material/lock:",
            use_container_width=True
        )


st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# HERO PRINCIPAL
# ============================================================
hero_texto, hero_imagen = st.columns(
    [1.35, 0.75],
    gap="large",
    vertical_alignment="center"
)


with hero_texto:

    st.markdown(
        """
        <div class="hero-eyebrow">
            ASESORÍA JURÍDICA PERSONALIZADA
        </div>

        <div class="hero-title">
            Soluciones legales con atención cercana y profesional
        </div>

        <div class="hero-text">
            En NU Abogados brindamos orientación jurídica
            adaptada a cada cliente, buscando soluciones claras,
            responsables y adecuadas a cada situación.
        </div>

        <div class="hero-info">
            Atención presencial y online
        </div>
        """,
        unsafe_allow_html=True
    )


    boton, espacio = st.columns(
        [1.1, 1.8]
    )

    with boton:

        with st.container(
            key="hero-primary"
        ):

            st.page_link(
                "paginas/publico_agendar.py",
                label="Reservar una hora",
                icon=":material/event_available:",
                use_container_width=True
            )


    st.markdown(
        """
        <div class="hero-mini">
            Reuniones de una hora · Lunes a viernes ·
            Horarios disponibles entre 09:00 y 16:00 hrs.
        </div>
        """,
        unsafe_allow_html=True
    )


with hero_imagen:

    try:

        st.image(
            "assets/logo_estudio.jpg",
            width="stretch"
        )

    except Exception:

        st.markdown(
            """
            <div style="
                background:#12263F;
                border-radius:20px;
                padding:50px 30px;
                color:white;
                text-align:center;
                font-size:28px;
                font-weight:800;
            ">
                NU<br>
                <span style="
                    color:#D4AF6A;
                    font-size:15px;
                ">
                    ABOGADOS
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )


# ============================================================
# SEPARACIÓN
# ============================================================
st.markdown(
    "<div style='height:60px'></div>",
    unsafe_allow_html=True
)


# ============================================================
# ÁREAS DE ATENCIÓN
# ============================================================
st.markdown(
    """
    <div class="section-eyebrow">
        ÁREAS DE ATENCIÓN
    </div>

    <div class="section-title">
        Asesoría jurídica para distintas necesidades
    </div>

    <div class="section-text">
        El estudio presta orientación y representación
        en diferentes materias jurídicas, según las
        necesidades de cada cliente.
    </div>
    """,
    unsafe_allow_html=True
)


st.markdown("<br>", unsafe_allow_html=True)


s1, s2, s3, s4 = st.columns(
    4,
    gap="medium"
)


with s1:

    st.markdown(
        """
        <div class="service-card">

            <div class="service-number">
                01
            </div>

            <div class="service-title">
                Derecho civil
            </div>

            <div class="service-text">
                Orientación jurídica en conflictos,
                obligaciones y asuntos de carácter civil.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with s2:

    st.markdown(
        """
        <div class="service-card">

            <div class="service-number">
                02
            </div>

            <div class="service-title">
                Derecho de familia
            </div>

            <div class="service-text">
                Asesoría en materias familiares,
                procedimientos y resolución de conflictos.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with s3:

    st.markdown(
        """
        <div class="service-card">

            <div class="service-number">
                03
            </div>

            <div class="service-title">
                Derecho laboral
            </div>

            <div class="service-text">
                Orientación frente a situaciones
                laborales y controversias relacionadas
                con el trabajo.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with s4:

    st.markdown(
        """
        <div class="service-card">

            <div class="service-number">
                04
            </div>

            <div class="service-title">
                Materias contractuales
            </div>

            <div class="service-text">
                Revisión, orientación y apoyo jurídico
                relacionado con contratos y acuerdos.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# SOBRE EL ABOGADO
# ============================================================
st.markdown(
    "<div style='height:65px'></div>",
    unsafe_allow_html=True
)


foto, abogado = st.columns(
    [0.75, 1.25],
    gap="large",
    vertical_alignment="center"
)


with foto:

    st.image(
        "assets/sergio.jpg",
        width="stretch"
    )


with abogado:

    st.markdown(
        """
        <div class="lawyer-card">

            <div class="lawyer-eyebrow">
                SOBRE EL ESTUDIO
            </div>

            <div class="lawyer-title">
                Sergio Urra Pizarro
            </div>

            <div class="lawyer-role">
                Abogado · Magíster en Derecho de la Empresa
                y del Trabajo · Universidad Católica del Norte
            </div>

            <div class="lawyer-text">

                En NU Abogados brindamos asesoría jurídica
                personalizada en materias civiles, familiares,
                laborales y contractuales, ofreciendo soluciones
                legales adaptadas a las necesidades de nuestros
                clientes.

                <br><br>

                Sergio Urra Pizarro cuenta con más de 12 años
                de trayectoria profesional, con experiencia
                en asesoría jurídica, resolución de conflictos
                y docencia universitaria.

            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# CÓMO RESERVAR
# ============================================================
st.markdown(
    "<div style='height:65px'></div>",
    unsafe_allow_html=True
)


st.markdown(
    """
    <div class="section-eyebrow">
        RESERVA DE ATENCIÓN
    </div>

    <div class="section-title">
        Reserve su reunión en tres pasos
    </div>

    <div class="section-text">
        El proceso de reserva es sencillo y le permitirá
        elegir directamente entre los horarios disponibles.
    </div>
    """,
    unsafe_allow_html=True
)


st.markdown("<br>", unsafe_allow_html=True)


p1, p2, p3 = st.columns(
    3,
    gap="medium"
)


with p1:

    st.markdown(
        """
        <div class="step-card">

            <div class="step-circle">
                1
            </div>

            <div class="step-title">
                Elija un horario
            </div>

            <div class="step-text">
                Revise los bloques disponibles y seleccione
                el día y la hora que más le acomoden.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with p2:

    st.markdown(
        """
        <div class="step-card">

            <div class="step-circle">
                2
            </div>

            <div class="step-title">
                Complete sus datos
            </div>

            <div class="step-text">
                Ingrese su RUT, nombre, teléfono,
                correo electrónico y motivo de la consulta.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with p3:

    st.markdown(
        """
        <div class="step-card">

            <div class="step-circle">
                3
            </div>

            <div class="step-title">
                Reciba su código
            </div>

            <div class="step-text">
                Al confirmar la reserva recibirá
                un código que identifica su reunión.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# CTA FINAL
# ============================================================
st.markdown(
    "<div style='height:35px'></div>",
    unsafe_allow_html=True
)


cta_texto, cta_boton = st.columns(
    [2.3, 1],
    gap="large",
    vertical_alignment="center"
)


with cta_texto:

    st.markdown(
        """
        <div class="cta-box">

            <div class="cta-eyebrow">
                ¿NECESITA ORIENTACIÓN JURÍDICA?
            </div>

            <div class="cta-title">
                Reserve una reunión con el estudio
            </div>

            <div class="cta-text">
                Elija un horario disponible y complete
                sus datos para solicitar atención
                presencial u online.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with cta_boton:

    st.page_link(
        "paginas/publico_agendar.py",
        label="Ver horas disponibles",
        icon=":material/calendar_month:",
        use_container_width=True
    )


# ============================================================
# FOOTER
# ============================================================
st.markdown(
    """
    <div class="footer-line">
        <b>NU Abogados</b><br>
        Sus datos personales se utilizan únicamente
        para gestionar la reunión y la atención jurídica
        solicitada.
    </div>
    """,
    unsafe_allow_html=True
)
