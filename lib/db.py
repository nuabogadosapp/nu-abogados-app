"""Conexión a Supabase con la clave pública (anon) guardada en st.secrets.

Cada visitante tiene su propio cliente en st.session_state, así la sesión
de un abogado nunca se comparte con otra persona. La seguridad real la pone
Supabase con RLS: sin sesión de abogado, las tablas no devuelven datos.
"""
from __future__ import annotations

from datetime import date, datetime, time

import pandas as pd
import streamlit as st
from supabase import Client, create_client


def sb() -> Client:
    if "sb" not in st.session_state:
        cfg = st.secrets["supabase"]
        st.session_state.sb = create_client(cfg["url"], cfg["anon_key"])
    return st.session_state.sb


# ------------------------------------------------------------- sesión
def iniciar_sesion(email: str, clave: str) -> str | None:
    """Devuelve None si entra, o el mensaje de error para mostrar."""
    try:
        r = sb().auth.sign_in_with_password({"email": email.strip(), "password": clave})
    except Exception as e:  # AuthApiError
        texto = str(e).lower()
        if "invalid" in texto or "credentials" in texto:
            return "Correo o contraseña incorrectos."
        if "confirm" in texto:
            return "El correo aún no está confirmado en Supabase."
        return "No se pudo iniciar sesión. Revise su conexión e intente nuevamente."
    es_abogado = sb().rpc("es_abogado").execute().data
    if not es_abogado:
        sb().auth.sign_out()
        return "Esta cuenta no tiene acceso al panel del estudio."
    perfil = sb().table("usuario").select("nombre,email").eq("id_usuario", r.user.id).execute().data
    st.session_state.usuario = {
        "id": r.user.id,
        "email": r.user.email,
        "nombre": perfil[0]["nombre"] if perfil else r.user.email,
    }
    return None

def enviar_codigo_recuperacion(email: str) -> str | None:
    """Envía al correo el código OTP para recuperar la contraseña."""
    try:
        sb().auth.reset_password_for_email(email.strip())
        return None
    except Exception:
        return "No se pudo enviar el código. Revise el correo e intente nuevamente."


def verificar_codigo_recuperacion(email: str, codigo: str) -> str | None:
    """Verifica el código recibido por correo y abre una sesión de recuperación."""
    try:
        sb().auth.verify_otp({
            "email": email.strip(),
            "token": codigo.strip(),
            "type": "recovery",
        })
        return None
    except Exception:
        return "El código es incorrecto o ya venció."


def cambiar_contrasena(nueva_clave: str) -> str | None:
    """Cambia la contraseña después de validar el código de recuperación."""
    try:
        sb().auth.update_user({"password": nueva_clave})
        sb().auth.sign_out()
        return None
    except Exception:
        return "No se pudo cambiar la contraseña. Intente nuevamente."
        
def cerrar_sesion():
    try:
        sb().auth.sign_out()
    finally:
        for k in list(st.session_state.keys()):
            del st.session_state[k]


def usuario() -> dict | None:
    return st.session_state.get("usuario")


# ------------------------------------------------------------- datos
def _json(v):
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    if isinstance(v, time):
        return v.strftime("%H:%M:%S")
    return v


def limpio(d: dict) -> dict:
    return {k: _json(v) for k, v in d.items()}


def leer(tabla: str, select: str = "*", orden: str | None = None, desc: bool = False, **filtros) -> list[dict]:
    q = sb().table(tabla).select(select)
    for col, val in filtros.items():
        q = q.eq(col, _json(val))
    if orden:
        q = q.order(orden, desc=desc)
    return q.execute().data or []


def df(tabla: str, select: str = "*", orden: str | None = None, desc: bool = False, **filtros) -> pd.DataFrame:
    return pd.DataFrame(leer(tabla, select, orden, desc, **filtros))


def insertar(tabla: str, datos):
    if isinstance(datos, list):
        datos = [limpio(d) for d in datos]
    else:
        datos = limpio(datos)
    return sb().table(tabla).insert(datos).execute().data


def actualizar(tabla: str, col_id: str, valor_id, datos: dict):
    return sb().table(tabla).update(limpio(datos)).eq(col_id, valor_id).execute().data


def rpc(funcion: str, params: dict | None = None):
    return sb().rpc(funcion, limpio(params or {})).execute().data


def mensaje_error(e: Exception) -> str:
    """Traduce errores de Supabase (capa 3) a un mensaje entendible."""
    t = getattr(e, "message", None) or str(e)
    low = t.lower()
    if "ya no está disponible" in low:
        return "El horario ya no está disponible. Elige otro bloque."
    if "duplicate key" in low or "23505" in low:
        return "Ya existe un registro con esos datos (valor repetido)."
    if "violates check constraint" in low or "23514" in low:
        return f"Un dato no cumple las reglas de la base: {t}"
    if "violates foreign key" in low or "23503" in low:
        return "El registro está relacionado con otro que no existe o que tiene datos asociados."
    if "row-level security" in low or "42501" in low or "jwt" in low:
        return "Su sesión expiró o no tiene permiso. Vuelva a iniciar sesión."
    return f"No se pudo guardar: {t}"


# --------------------------------------------------- referencias de carga
def referencias_planilla() -> dict:
    clientes = leer("cliente", "id_cliente,rut,nombre_completo")
    casos = leer("caso", "id_caso,id_cliente,rol_causa")
    cuotas = leer("cuota", "id_cuota,id_acuerdo,numero_cuota,acuerdo_pago(id_cliente)")
    ingresos = leer("ingreso", "id_cliente,fecha_ingreso,monto")
    return {
        "clientes": {c["rut"].upper(): c["id_cliente"] for c in clientes},
        "nombres": {c["id_cliente"]: c["nombre_completo"] for c in clientes},
        "casos": {c["rol_causa"].upper(): (c["id_caso"], c["id_cliente"]) for c in casos},
        "cuotas": {(c["id_acuerdo"].upper(), c["numero_cuota"]):
                   (c["id_cuota"], (c.get("acuerdo_pago") or {}).get("id_cliente")) for c in cuotas},
        "existentes": {(i["id_cliente"], i["fecha_ingreso"], i["monto"]) for i in ingresos},
    }


def sincronizar_estado_cuotas(ids_cuota: list[str]):
    """Deja cuota.estado igual al estado calculado en v_control_cuotas."""
    if not ids_cuota:
        return
    filas = sb().table("v_control_cuotas").select("id_cuota,estado_calculado") \
        .in_("id_cuota", list(set(ids_cuota))).execute().data or []
    for f in filas:
        actualizar("cuota", "id_cuota", f["id_cuota"], {"estado": f["estado_calculado"].capitalize()})
