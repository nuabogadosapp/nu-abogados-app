"""NU Abogados · Aplicación de gestión (Proyecto Integrador UCN, Grupo 9).

Ejecutar:  streamlit run app.py
El menú cambia según el rol: visitante (sitio público) o abogado (panel privado).
"""
import streamlit as st

from lib import db

st.set_page_config(page_title="NU Abogados", page_icon=":material/balance:", layout="wide")


def salir():
    db.cerrar_sesion()
    st.rerun()


inicio = st.Page("paginas/publico_inicio.py", title="Inicio", icon=":material/home:", default=True)
agendar = st.Page("paginas/publico_agendar.py", title="Reservar hora", icon=":material/event_available:")
acceso = st.Page("paginas/acceso.py", title="Acceso abogados", icon=":material/lock:")

u = db.usuario()
if u:
    st.sidebar.markdown(f"**{u['nombre']}**  \n{u['email']}  \nRol: abogado")
    nav = st.navigation({
        "Panel": [
            st.Page("paginas/panel.py", title="Panel principal", icon=":material/dashboard:", default=True),
        ],
        "Agenda": [
            st.Page("paginas/agenda.py", title="Citas y disponibilidad", icon=":material/calendar_month:"),
            st.Page("paginas/audiencias.py", title="Audiencias y fechas", icon=":material/gavel:"),
        ],
        "Clientes": [
            st.Page("paginas/clientes.py", title="Clientes y expedientes", icon=":material/group:"),
            st.Page("paginas/casos.py", title="Casos", icon=":material/folder_open:"),
        ],
        "Finanzas": [
            st.Page("paginas/ingresos.py", title="Ingresos", icon=":material/upload_file:"),
            st.Page("paginas/cuotas.py", title="Acuerdos y cuotas", icon=":material/payments:"),
            st.Page("paginas/reportes.py", title="Reportes", icon=":material/bar_chart:"),
        ],
        "Cuenta": [
            st.Page(salir, title="Cerrar sesión", icon=":material/logout:", url_path="salir"),
        ],
    })
else:
    nav = st.navigation([inicio, agendar, acceso])

nav.run()
