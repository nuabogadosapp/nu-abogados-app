from datetime import date, timedelta

import streamlit as st

from lib import db, ui

u = ui.requiere_abogado()
hoy = date.today()
inicio_mes = hoy.replace(day=1)

st.title("Panel principal")
st.caption(f"{ui.fecha_larga(hoy)} · Bienvenido, {u['nombre']}")

reuniones = db.leer("reunion", "id_reunion,estado,modalidad,motivo,codigo_reserva,"
                               "cliente(nombre_completo,rut),bloque_horario(fecha,hora_inicio)")
eventos = db.leer("evento_legal", "id_evento,tipo_evento,fecha,hora,modalidad,lugar,estado,caso(rol_causa)")
ingresos = db.leer("ingreso", "fecha_ingreso,monto")
cuotas = db.leer("v_control_cuotas", "*")
tareas = db.leer("tarea", "descripcion,fecha_limite,estado,cliente(nombre_completo)", estado="pendiente")

proximas = sorted(
    [r for r in reuniones if r["estado"] == "agendada" and r.get("bloque_horario")
     and hoy <= ui.a_date(r["bloque_horario"]["fecha"]) <= hoy + timedelta(days=7)],
    key=lambda r: (r["bloque_horario"]["fecha"], r["bloque_horario"]["hora_inicio"]))
audiencias = sorted(
    [e for e in eventos if e["estado"] == "pendiente" and hoy <= ui.a_date(e["fecha"]) <= hoy + timedelta(days=14)],
    key=lambda e: (e["fecha"], e["hora"] or ""))
ing_mes = [i for i in ingresos if ui.a_date(i["fecha_ingreso"]) >= inicio_mes]
vencidas = [c for c in cuotas if c["estado_calculado"] == "vencida"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Citas próximos 7 días", len(proximas), border=True)
c2.metric("Audiencias y plazos (14 días)", len(audiencias), border=True)
c3.metric(f"Ingresos de {ui.MESES[hoy.month - 1]}", ui.clp(sum(i["monto"] for i in ing_mes)), border=True)
c4.metric("Cuotas vencidas", len(vencidas), border=True,
          delta=ui.clp(sum(c["saldo_cuota"] for c in vencidas)) + " por cobrar" if vencidas else None,
          delta_color="inverse")

izq, der = st.columns(2, gap="large")
with izq:
    st.subheader("Próximas citas")
    ui.tabla([{"fecha": ui.fecha_larga(r["bloque_horario"]["fecha"]), "hora": ui.hora(r["bloque_horario"]["hora_inicio"]),
               "cliente": r["cliente"]["nombre_completo"], "modalidad": r["modalidad"], "motivo": r["motivo"]}
              for r in proximas],
             {"fecha": "Fecha", "hora": "Hora", "cliente": "Cliente", "modalidad": "Modalidad", "motivo": "Motivo"},
             vacio="No hay citas agendadas para los próximos 7 días.")
    st.subheader("Tareas pendientes")
    ui.tabla([{"tarea": t["descripcion"], "cliente": (t.get("cliente") or {}).get("nombre_completo"),
               "limite": ui.fecha_corta(t["fecha_limite"])} for t in tareas],
             {"tarea": "Tarea", "cliente": "Cliente", "limite": "Fecha límite"}, vacio="Sin tareas pendientes.")
with der:
    st.subheader("Audiencias y plazos")
    ui.tabla([{"fecha": ui.fecha_larga(e["fecha"]), "hora": ui.hora(e["hora"]), "tipo": e["tipo_evento"],
               "causa": (e.get("caso") or {}).get("rol_causa"), "lugar": e["lugar"] or e["modalidad"]}
              for e in audiencias],
             {"fecha": "Fecha", "hora": "Hora", "tipo": "Tipo", "causa": "Rol", "lugar": "Lugar / modalidad"},
             vacio="Sin audiencias ni plazos en los próximos 14 días.")
    st.subheader("Cuotas vencidas")
    ui.tabla([{"cliente": c["nombre_completo"], "acuerdo": c["id_acuerdo"], "cuota": c["numero_cuota"],
               "vence": ui.fecha_corta(c["fecha_vencimiento"]), "saldo": ui.clp(c["saldo_cuota"])} for c in vencidas],
             {"cliente": "Cliente", "acuerdo": "Acuerdo", "cuota": "N° cuota", "vence": "Vencimiento", "saldo": "Saldo"},
             vacio="No hay cuotas vencidas.")
