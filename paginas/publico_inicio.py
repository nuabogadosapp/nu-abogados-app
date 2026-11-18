import streamlit as st

st.title("NU Abogados")
st.subheader("Asesoría jurídica personalizada")
st.write("Reserve una reunión con el abogado en un bloque de una hora, de lunes a viernes entre 9:00 y 16:00, "
         "en modalidad presencial u online.")
st.page_link("paginas/publico_agendar.py", label="Reservar una hora", icon=":material/event_available:")

st.divider()
col_foto, col_texto = st.columns([1, 3], gap="large")
with col_foto:
    st.image("assets/sergio.jpg", width="stretch")
with col_texto:
    st.header("Sobre el estudio")
    st.write("En NU Abogados brindamos asesoría jurídica personalizada en materias civiles, familiares, laborales y "
             "contractuales, ofreciendo soluciones legales adaptadas a las necesidades de nuestros clientes.")
    st.markdown("**Sergio Urra Pizarro**  \n"
                "Abogado | Magíster en Derecho de la Empresa y del Trabajo, Universidad Católica del Norte.")
    st.write("Más de 12 años de trayectoria profesional, con experiencia en asesoría jurídica, resolución de "
             "conflictos y docencia universitaria.")

st.divider()
c1, c2, c3 = st.columns(3)
c1.markdown("**1. Elija un horario**  \nVea los bloques libres y seleccione el que le acomode.")
c2.markdown("**2. Complete sus datos**  \nRUT, nombre, teléfono, correo y motivo de la consulta.")
c3.markdown("**3. Reciba su código**  \nGuarde el código de reserva que aparece al confirmar.")
st.caption("Sus datos se usan solo para gestionar la reunión con el estudio.")
