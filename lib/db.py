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


# ============================================================
# CLIENTE SUPABASE
# ============================================================

def sb() -> Client:
    """
    Devuelve el cliente Supabase correspondiente
    exclusivamente a la sesión actual de Streamlit.
    """

    if "sb" not in st.session_state:

        cfg = st.secrets["supabase"]

        st.session_state.sb = create_client(
            cfg["url"],
            cfg["anon_key"]
        )

    return st.session_state.sb


# ============================================================
# SESIÓN
# ============================================================

def iniciar_sesion(
    email: str,
    clave: str
) -> str | None:
    """
    Inicia sesión en Supabase.

    Devuelve:
    - None si el acceso es correcto.
    - Un mensaje de error si no puede ingresar.
    """

    try:

        respuesta = sb().auth.sign_in_with_password(
            {
                "email": email.strip(),
                "password": clave,
            }
        )

    except Exception as e:

        texto = str(e).lower()

        if (
            "invalid" in texto
            or "credentials" in texto
        ):

            return "Correo o contraseña incorrectos."

        if "confirm" in texto:

            return (
                "El correo aún no está confirmado "
                "en Supabase."
            )

        return (
            "No se pudo iniciar sesión. "
            "Revise su conexión e intente nuevamente."
        )


    # --------------------------------------------------------
    # VALIDAR QUE SEA ABOGADO
    # --------------------------------------------------------

    try:

        es_abogado = (
            sb()
            .rpc("es_abogado")
            .execute()
            .data
        )

    except Exception:

        try:
            sb().auth.sign_out()
        except Exception:
            pass

        return (
            "No se pudo verificar el permiso "
            "de acceso al panel."
        )


    if not es_abogado:

        sb().auth.sign_out()

        return (
            "Esta cuenta no tiene acceso "
            "al panel del estudio."
        )


    # --------------------------------------------------------
    # OBTENER PERFIL
    # --------------------------------------------------------

    try:

        perfil = (
            sb()
            .table("usuario")
            .select("nombre,email")
            .eq(
                "id_usuario",
                respuesta.user.id
            )
            .execute()
            .data
            or []
        )

    except Exception:

        perfil = []


    nombre = (
        perfil[0].get("nombre")
        if perfil
        else respuesta.user.email
    )


    # --------------------------------------------------------
    # GUARDAR USUARIO EN LA SESIÓN STREAMLIT
    # --------------------------------------------------------

    st.session_state.usuario = {
        "id": respuesta.user.id,
        "email": respuesta.user.email,
        "nombre": nombre,
    }


    return None


# ============================================================
# RECUPERAR CONTRASEÑA
# ============================================================

def enviar_codigo_recuperacion(
    email: str
) -> str | None:
    """
    Envía al correo el código/enlace de recuperación.
    """

    try:

        sb().auth.reset_password_for_email(
            email.strip()
        )

        return None

    except Exception:

        return (
            "No se pudo enviar el código. "
            "Revise el correo e intente nuevamente."
        )


def verificar_codigo_recuperacion(
    email: str,
    codigo: str
) -> str | None:
    """
    Verifica el código recibido por correo
    y abre una sesión de recuperación.
    """

    try:

        sb().auth.verify_otp(
            {
                "email": email.strip(),
                "token": codigo.strip(),
                "type": "recovery",
            }
        )

        return None

    except Exception:

        return (
            "El código es incorrecto "
            "o ya venció."
        )


def cambiar_contrasena(
    nueva_clave: str
) -> str | None:
    """
    Cambia la contraseña después de validar
    el proceso de recuperación.
    """

    try:

        sb().auth.update_user(
            {
                "password": nueva_clave
            }
        )

        sb().auth.sign_out()

        st.session_state.pop(
            "usuario",
            None
        )

        return None

    except Exception:

        return (
            "No se pudo cambiar la contraseña. "
            "Intente nuevamente."
        )


# ============================================================
# CERRAR SESIÓN
# ============================================================

def cerrar_sesion():

    try:

        sb().auth.sign_out()

    except Exception:

        pass

    finally:

        for clave in list(
            st.session_state.keys()
        ):

            del st.session_state[
                clave
            ]


# ============================================================
# USUARIO ACTUAL
# ============================================================

def usuario() -> dict | None:
    """
    Devuelve el abogado autenticado.

    Primero revisa session_state.

    Si por alguna razón no está guardado allí,
    intenta recuperar la sesión activa de Supabase.
    """

    usuario_guardado = (
        st.session_state.get(
            "usuario"
        )
    )


    if usuario_guardado:

        return usuario_guardado


    try:

        respuesta = (
            sb()
            .auth
            .get_user()
        )


        if (
            not respuesta
            or not respuesta.user
        ):

            return None


        usuario_auth = respuesta.user


    except Exception:

        return None


    try:

        es_abogado = (
            sb()
            .rpc("es_abogado")
            .execute()
            .data
        )

    except Exception:

        return None


    if not es_abogado:

        try:

            sb().auth.sign_out()

        except Exception:

            pass

        return None


    try:

        perfil = (
            sb()
            .table("usuario")
            .select(
                "nombre,email"
            )
            .eq(
                "id_usuario",
                usuario_auth.id
            )
            .execute()
            .data
            or []
        )

    except Exception:

        perfil = []


    nombre = (
        perfil[0].get("nombre")
        if perfil
        else usuario_auth.email
    )


    usuario_recuperado = {
        "id": usuario_auth.id,
        "email": usuario_auth.email,
        "nombre": nombre,
    }


    st.session_state.usuario = (
        usuario_recuperado
    )


    return usuario_recuperado


# ============================================================
# CONVERSIÓN DE DATOS
# ============================================================

def _json(v):

    if isinstance(
        v,
        (date, datetime)
    ):

        return v.isoformat()


    if isinstance(
        v,
        time
    ):

        return v.strftime(
            "%H:%M:%S"
        )


    return v


def limpio(
    d: dict
) -> dict:

    return {
        k: _json(v)
        for k, v in d.items()
    }


# ============================================================
# CONSULTAS
# ============================================================

def leer(
    tabla: str,
    select: str = "*",
    orden: str | None = None,
    desc: bool = False,
    **filtros
) -> list[dict]:

    q = (
        sb()
        .table(tabla)
        .select(select)
    )


    for col, val in filtros.items():

        q = q.eq(
            col,
            _json(val)
        )


    if orden:

        q = q.order(
            orden,
            desc=desc
        )


    return (
        q.execute().data
        or []
    )


def df(
    tabla: str,
    select: str = "*",
    orden: str | None = None,
    desc: bool = False,
    **filtros
) -> pd.DataFrame:

    return pd.DataFrame(
        leer(
            tabla,
            select,
            orden,
            desc,
            **filtros
        )
    )


# ============================================================
# INSERTAR
# ============================================================

def insertar(
    tabla: str,
    datos
):

    if isinstance(
        datos,
        list
    ):

        datos = [
            limpio(d)
            for d in datos
        ]

    else:

        datos = limpio(
            datos
        )


    return (
        sb()
        .table(tabla)
        .insert(datos)
        .execute()
        .data
    )


# ============================================================
# ACTUALIZAR
# ============================================================

def actualizar(
    tabla: str,
    col_id: str,
    valor_id,
    datos: dict
):

    return (
        sb()
        .table(tabla)
        .update(
            limpio(datos)
        )
        .eq(
            col_id,
            valor_id
        )
        .execute()
        .data
    )


# ============================================================
# RPC
# ============================================================

def rpc(
    funcion: str,
    params: dict | None = None
):

    return (
        sb()
        .rpc(
            funcion,
            limpio(
                params
                or {}
            )
        )
        .execute()
        .data
    )


# ============================================================
# CREAR ACUERDO DESDE PLANILLA
# ============================================================

def crear_acuerdo_desde_planilla(
    *,
    id_acuerdo: str,
    id_cliente: str,
    id_caso: str | None,
    monto_acordado: int,
    total_cuotas: int,
    monto_cuota: int,
    primer_vencimiento,
    numero_cuota: int,
    observaciones: str | None = None,
) -> dict:
    """
    Crea un acuerdo nuevo y todas sus cuotas mediante
    public.crear_acuerdo_desde_planilla().

    Si el acuerdo ya existe, la función SQL no lo duplica.

    Después recupera la cuota indicada por numero_cuota
    y devuelve su id_cuota para asociar el ingreso.
    """

    acuerdo = (
        str(id_acuerdo)
        .strip()
        .upper()
    )


    # --------------------------------------------------------
    # CREAR ACUERDO + CUOTAS EN SUPABASE
    # --------------------------------------------------------

    cuotas_creadas = rpc(
        "crear_acuerdo_desde_planilla",
        {
            "p_id_acuerdo":
                acuerdo,

            "p_id_cliente":
                id_cliente,

            "p_id_caso":
                id_caso,

            "p_monto_acordado":
                int(monto_acordado),

            "p_total_cuotas":
                int(total_cuotas),

            "p_monto_cuota":
                int(monto_cuota),

            "p_primer_vencimiento":
                primer_vencimiento,

            "p_observaciones":
                observaciones,
        }
    )


    # --------------------------------------------------------
    # RECUPERAR LA CUOTA QUE ESTÁ SIENDO PAGADA
    # --------------------------------------------------------

    cuotas = leer(
        "cuota",
        "id_cuota,id_acuerdo,numero_cuota",
        id_acuerdo=acuerdo,
        numero_cuota=int(numero_cuota),
    )


    if not cuotas:

        raise RuntimeError(
            (
                f"El acuerdo {acuerdo} fue procesado, "
                f"pero no se encontró la cuota "
                f"{numero_cuota}."
            )
        )


    return {
        "id_acuerdo": acuerdo,
        "id_cuota": cuotas[0]["id_cuota"],
        "numero_cuota": int(numero_cuota),
        "cuotas_creadas": (
            int(cuotas_creadas or 0)
        ),
    }


# ============================================================
# OBTENER CUOTA DE UN ACUERDO
# ============================================================

def obtener_cuota(
    id_acuerdo: str,
    numero_cuota: int
) -> dict | None:
    """
    Busca una cuota concreta dentro de un acuerdo.
    """

    acuerdo = (
        str(id_acuerdo)
        .strip()
        .upper()
    )


    filas = leer(
        "cuota",
        (
            "id_cuota,"
            "id_acuerdo,"
            "numero_cuota,"
            "monto_cuota,"
            "fecha_vencimiento,"
            "estado"
        ),
        id_acuerdo=acuerdo,
        numero_cuota=int(numero_cuota),
    )


    return (
        filas[0]
        if filas
        else None
    )


# ============================================================
# MENSAJES DE ERROR
# ============================================================

def mensaje_error(
    e: Exception
) -> str:
    """
    Traduce errores de Supabase
    a mensajes entendibles.
    """

    t = (
        getattr(
            e,
            "message",
            None
        )
        or str(e)
    )


    low = t.lower()


    if (
        "ya no está disponible"
        in low
    ):

        return (
            "El horario ya no está disponible. "
            "Elige otro bloque."
        )


    if (
        "solo un abogado autenticado"
        in low
        or "solo un abogado puede"
        in low
    ):

        return (
            "No tienes autorización para realizar "
            "esta operación. Vuelve a iniciar sesión."
        )


    if (
        "ya pertenece a otro cliente"
        in low
    ):

        return (
            "El ID del acuerdo ya está asociado "
            "a otro cliente."
        )


    if (
        "duplicate key" in low
        or "23505" in low
    ):

        return (
            "Ya existe un registro "
            "con esos datos "
            "(valor repetido)."
        )


    if (
        "violates check constraint"
        in low
        or "23514" in low
    ):

        return (
            "Un dato no cumple "
            "las reglas de la base: "
            f"{t}"
        )


    if (
        "violates foreign key"
        in low
        or "23503" in low
    ):

        return (
            "El registro está relacionado "
            "con otro que no existe "
            "o que tiene datos asociados."
        )


    if (
        "permission denied" in low
    ):

        return (
            "No tienes permiso para modificar "
            "esta información en Supabase."
        )


    if (
        "row-level security" in low
        or "42501" in low
        or "jwt" in low
    ):

        return (
            "Su sesión expiró "
            "o no tiene permiso. "
            "Vuelva a iniciar sesión."
        )


    return (
        f"No se pudo guardar: {t}"
    )


# ============================================================
# REFERENCIAS DE CARGA
# ============================================================

def referencias_planilla() -> dict:
    """
    Reúne las referencias necesarias para validar
    la carga de ingresos desde la planilla.

    Incluye:
    - clientes
    - casos
    - acuerdos
    - cuotas
    - ingresos existentes
    """

    # --------------------------------------------------------
    # CLIENTES
    # --------------------------------------------------------

    clientes = leer(
        "cliente",
        "id_cliente,rut,nombre_completo"
    )


    # --------------------------------------------------------
    # CASOS
    # --------------------------------------------------------

    casos = leer(
        "caso",
        "id_caso,id_cliente,rol_causa"
    )


    # --------------------------------------------------------
    # ACUERDOS DE PAGO
    # --------------------------------------------------------

    acuerdos = leer(
        "acuerdo_pago",
        (
            "id_acuerdo,"
            "id_cliente,"
            "id_caso,"
            "monto_acordado,"
            "total_cuotas,"
            "fecha_acuerdo,"
            "estado"
        )
    )


    # --------------------------------------------------------
    # CUOTAS
    # --------------------------------------------------------

    cuotas = leer(
        "cuota",
        (
            "id_cuota,"
            "id_acuerdo,"
            "numero_cuota,"
            "monto_cuota,"
            "fecha_vencimiento,"
            "estado,"
            "acuerdo_pago(id_cliente)"
        )
    )


    # --------------------------------------------------------
    # INGRESOS YA REGISTRADOS
    # --------------------------------------------------------

    ingresos = leer(
        "ingreso",
        (
            "id_cliente,"
            "fecha_ingreso,"
            "monto"
        )
    )


    return {

        # ----------------------------------------------------
        # RUT -> ID CLIENTE
        # ----------------------------------------------------

        "clientes": {

            str(c["rut"])
            .strip()
            .upper():
                c["id_cliente"]

            for c in clientes

            if c.get("rut")
        },


        # ----------------------------------------------------
        # ID CLIENTE -> NOMBRE
        # ----------------------------------------------------

        "nombres": {

            c["id_cliente"]:
                c["nombre_completo"]

            for c in clientes
        },


        # ----------------------------------------------------
        # ROL -> CASO
        # ----------------------------------------------------

        "casos": {

            str(c["rol_causa"])
            .strip()
            .upper():
                (
                    c["id_caso"],
                    c["id_cliente"]
                )

            for c in casos

            if c.get("rol_causa")
        },


        # ----------------------------------------------------
        # ACUERDOS EXISTENTES
        # ----------------------------------------------------

        "acuerdos": {

            str(a["id_acuerdo"])
            .strip()
            .upper(): {

                "id_acuerdo":
                    a["id_acuerdo"],

                "id_cliente":
                    a["id_cliente"],

                "id_caso":
                    a.get(
                        "id_caso"
                    ),

                "monto_acordado":
                    a.get(
                        "monto_acordado"
                    ),

                "total_cuotas":
                    a.get(
                        "total_cuotas"
                    ),

                "fecha_acuerdo":
                    a.get(
                        "fecha_acuerdo"
                    ),

                "estado":
                    a.get(
                        "estado"
                    ),
            }

            for a in acuerdos

            if a.get(
                "id_acuerdo"
            )
        },


        # ----------------------------------------------------
        # (ACUERDO, CUOTA) -> ID CUOTA + CLIENTE
        # ----------------------------------------------------

        "cuotas": {

            (
                str(
                    c["id_acuerdo"]
                ).strip().upper(),

                c["numero_cuota"]
            ):

                (
                    c["id_cuota"],

                    (
                        c.get(
                            "acuerdo_pago"
                        )
                        or {}
                    ).get(
                        "id_cliente"
                    )
                )

            for c in cuotas
        },


        # ----------------------------------------------------
        # INGRESOS EXISTENTES
        # ----------------------------------------------------

        "existentes": {

            (
                i["id_cliente"],
                i["fecha_ingreso"],
                i["monto"]
            )

            for i in ingresos
        },
    }


# ============================================================
# SINCRONIZAR CUOTAS
# ============================================================

def sincronizar_estado_cuotas(
    ids_cuota: list[str]
):
    """
    Deja cuota.estado igual al estado calculado
    en v_control_cuotas.
    """

    if not ids_cuota:

        return


    ids = list(
        set(
            ids_cuota
        )
    )


    filas = (
        sb()
        .table(
            "v_control_cuotas"
        )
        .select(
            "id_cuota,"
            "estado_calculado"
        )
        .in_(
            "id_cuota",
            ids
        )
        .execute()
        .data
        or []
    )


    for fila in filas:

        estado = fila.get(
            "estado_calculado"
        )


        if not estado:

            continue


        actualizar(
            "cuota",
            "id_cuota",
            fila["id_cuota"],
            {
                "estado":
                    estado.capitalize()
            }
        )
