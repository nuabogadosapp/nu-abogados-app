"""Ayudas de presentación compartidas por las páginas."""
from __future__ import annotations

from datetime import date, datetime

import pandas as pd
import streamlit as st

from lib import db

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def clp(n) -> str:
    try:
        return "$" + f"{int(n):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "$0"


def a_date(v) -> date | None:
    if v is None or v == "":
        return None
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    return date.fromisoformat(str(v)[:10])


def fecha_larga(v) -> str:
    d = a_date(v)
    return f"{DIAS[d.weekday()].capitalize()} {d.day} de {MESES[d.month - 1]}" if d else ""


def fecha_corta(v) -> str:
    d = a_date(v)
    return d.strftime("%d-%m-%Y") if d else ""


def hora(v) -> str:
    return str(v)[:5] if v else ""


def errores(lista: list[tuple[str, str]]):
    """Muestra los errores de validación campo por campo."""
    st.error("Revise los siguientes campos:\n\n" + "\n".join(f"- **{c}:** {m}" for c, m in lista))


def requiere_abogado() -> dict:
    u = db.usuario()
    if not u:
        st.warning("Debe iniciar sesión como abogado para ver esta página.")
        st.stop()
    return u


def opciones_clientes() -> dict[str, str]:
    """{'Ana Pérez · 11111111-1': id_cliente} ordenado por nombre."""
    filas = db.leer("cliente", "id_cliente,nombre_completo,rut", orden="nombre_completo")
    return {f"{c['nombre_completo']} · {c['rut']}": c["id_cliente"] for c in filas}


def opciones_casos(solo_activos: bool = False) -> dict[str, str]:
    filas = db.leer("caso", "id_caso,rol_causa,materia,estado,cliente(nombre_completo)", orden="rol_causa")
    if solo_activos:
        filas = [f for f in filas if f["estado"] == "activo"]
    return {f"{c['rol_causa']} · {c['materia']} · {(c.get('cliente') or {}).get('nombre_completo', '')}": c["id_caso"]
            for c in filas}


def tabla(datos, columnas: dict[str, str], **kw):
    """st.dataframe con nombres de columna legibles."""
    d = pd.DataFrame(datos)
    if d.empty:
        st.info(kw.pop("vacio", "Sin registros."))
        return
    kw.pop("vacio", None)
    d = d[[c for c in columnas if c in d.columns]].rename(columns=columnas)
    st.dataframe(d, hide_index=True, width="stretch", **kw)
