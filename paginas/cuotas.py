from datetime import date

import pandas as pd
import streamlit as st

from lib import db, ui
from lib.validaciones import cuotas_de_acuerdo

ui.requiere_abogado()
hoy = date.today()
st.title("Acuerdos y cuotas")
st.caption("El estado de cada cuota se calcula con los pagos registrados y la fecha de vencimiento (vista v_control_cuotas).")

acuerdos = db.leer("acuerdo_pago", "*,cliente(nombre_completo),caso(rol_causa)", orden="fecha_acuerdo", desc=True)
cuotas = db.leer("v_control_cuotas", "*", orden="numero_cuota")

t_ctrl, t_nuevo = st.tabs(["Control de cuotas", "Nuevo acuerdo"])

with t_ctrl:
    if not acuerdos:
        st.info("No hay acuerdos de pago registrados.")
    for a in acuerdos:
        cs = [c for c in cuotas if c["id_acuerdo"] == a["id_acuerdo"]]
        pagado = sum(min(c["monto_pagado"], c["monto_cuota"]) for c in cs)
        pagadas = sum(c["estado_calculado"] == "pagada" for c in cs)
        vencidas = sum(c["estado_calculado"] == "vencida" for c in cs)
        titulo = (f"{a['id_acuerdo']} · {a['cliente']['nombre_completo']} · {pagadas}/{a['total_cuotas']} cuotas pagadas"
                  + (f" · ⚠ {vencidas} vencida(s)" if vencidas else ""))
        with st.expander(titulo, expanded=len(acuerdos) == 1 or vencidas > 0):
            c1, c2, c3 = st.columns(3)
            c1.metric("Monto acordado", ui.clp(a["monto_acordado"]))
            c2.metric("Pagado", ui.clp(pagado))
            c3.metric("Saldo", ui.clp(a["monto_acordado"] - pagado))
            st.progress(min(pagado / a["monto_acordado"], 1.0))
            st.caption(f"Caso: {(a.get('caso') or {}).get('rol_causa') or 'sin caso'} · Estado del acuerdo: {a['estado']}"
                       + (f" · {a['observaciones']}" if a.get("observaciones") else ""))
            d = pd.DataFrame(cs)
            if not d.empty:
                d["fecha_vencimiento"] = d["fecha_vencimiento"].map(ui.fecha_corta)
                for col in ("monto_cuota", "monto_pagado", "saldo_cuota"):
                    d[col] = d[col].map(ui.clp)
                d["estado_calculado"] = d["estado_calculado"].str.capitalize()
                st.dataframe(d[["numero_cuota", "fecha_vencimiento", "monto_cuota", "monto_pagado", "saldo_cuota",
                                "estado_calculado"]].rename(columns={
                    "numero_cuota": "N°", "fecha_vencimiento": "Vencimiento", "monto_cuota": "Monto",
                    "monto_pagado": "Pagado", "saldo_cuota": "Saldo", "estado_calculado": "Estado"}),
                    hide_index=True, width="stretch")

with t_nuevo:
    clientes = ui.opciones_clientes()
    ids = {a["id_acuerdo"] for a in acuerdos}
    sugerido = next(f"AC_{n:03d}" for n in range(1, 1000) if f"AC_{n:03d}" not in ids)
    with st.form("nuevo_acuerdo"):
        cliente = st.selectbox("Cliente *", list(clientes), index=None, placeholder="Seleccione un cliente")
        c1, c2, c3 = st.columns(3)
        codigo = c1.text_input("Código del acuerdo *", sugerido)
        monto = c2.number_input("Monto acordado *", min_value=1, step=10000, value=None)
        n = c3.number_input("N° de cuotas *", min_value=1, max_value=60, value=1, step=1)
        f_acuerdo = c1.date_input("Fecha del acuerdo *", hoy, format="DD-MM-YYYY")
        primera = c2.date_input("Vence la primera cuota *", hoy, format="DD-MM-YYYY")
        rol = c3.text_input("Rol de la causa (opcional)")
        obs = st.text_input("Observaciones")
        if st.form_submit_button("Crear acuerdo y cuotas", type="primary"):
            errs = []
            codigo = codigo.strip().upper()
            if not cliente:
                errs.append(("Cliente", "Seleccione el cliente"))
            if not codigo:
                errs.append(("Código", "Indique el código del acuerdo"))
            elif codigo in ids:
                errs.append(("Código", "Ya existe un acuerdo con ese código"))
            if not monto:
                errs.append(("Monto", "El monto acordado debe ser mayor que 0"))
            elif monto < n:
                errs.append(("Cuotas", "El monto no alcanza para ese número de cuotas"))
            if primera < f_acuerdo:
                errs.append(("Vencimiento", "La primera cuota no puede vencer antes de la fecha del acuerdo"))
            id_caso = None
            if rol.strip():
                caso = db.leer("caso", "id_caso,id_cliente", rol_causa=rol.strip().upper())
                if not caso:
                    errs.append(("Rol", "No existe un caso con ese rol"))
                elif caso[0]["id_cliente"] != clientes.get(cliente):
                    errs.append(("Rol", "El caso pertenece a otro cliente"))
                else:
                    id_caso = caso[0]["id_caso"]
            if errs:
                ui.errores(errs)
            else:
                try:
                    db.insertar("acuerdo_pago", {"id_acuerdo": codigo, "id_cliente": clientes[cliente], "id_caso": id_caso,
                                                 "monto_acordado": int(monto), "total_cuotas": int(n),
                                                 "fecha_acuerdo": f_acuerdo, "estado": "Activo",
                                                 "observaciones": obs.strip() or None})
                    db.insertar("cuota", [{"id_acuerdo": codigo, **c, "estado": "Pendiente"}
                                          for c in cuotas_de_acuerdo(int(monto), int(n), primera)])
                    st.success(f"Acuerdo {codigo} creado con {n} cuotas.")
                except Exception as e:
                    st.error(db.mensaje_error(e))
