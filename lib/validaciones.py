"""Capa 2 de validación (Python), igual a las reglas de Supabase (capa 3).

No depende de Streamlit para poder probarse por separado (tests/).
Cada regla devuelve mensajes específicos: fila, columna y qué está mal.
"""

from __future__ import annotations

import math
import re
import unicodedata
from datetime import date, datetime, timedelta


# ============================================================
# LISTAS CERRADAS
# ============================================================

MATERIAS = [
    "Familia",
    "Civil",
    "Penal",
    "Laboral",
    "Comercial",
    "Administrativo",
    "Otra",
]

TIPOS_GESTION = [
    "Juicio",
    "Consulta jurídica",
    "Redacción de documentos",
    "Trámite extrajudicial",
    "Audiencia",
    "Reunión",
]

CONCEPTOS = [
    "honorarios",
    "consulta",
    "trámite",
    "otro",
]

MEDIOS_PAGO = [
    "Transferencia",
    "Efectivo",
    "Tarjeta",
    "Otro",
]

MODALIDADES = [
    "presencial",
    "online",
]

ESTADOS_REUNION = [
    "agendada",
    "realizada",
    "cancelada",
    "no_asistio",
]

ESTADOS_CASO = [
    "activo",
    "suspendido",
    "cerrado",
]

TIPOS_EVENTO = [
    "audiencia",
    "plazo",
    "fecha_importante",
]

ESTADOS_EVENTO = [
    "pendiente",
    "realizado",
    "cancelado",
]

TIPOS_SEGUIMIENTO = [
    "nota_reunion",
    "avance",
    "acuerdo",
    "proxima_accion",
]


# ============================================================
# COLUMNAS DE LA PLANILLA DE INGRESOS
# ============================================================

COLUMNAS_PLANILLA = [
    "fecha_ingreso",
    "rut_cliente",
    "materia",
    "tipo_gestion",
    "tribunal",
    "rol_causa",
    "concepto",
    "monto",
    "id_acuerdo",
    "numero_cuota",
    "medio_pago",
    "observaciones",
    "monto_acordado",
    "total_cuotas",
    "monto_cuota",
    "primer_vencimiento",
]


OBLIGATORIAS = [
    "fecha_ingreso",
    "rut_cliente",
    "materia",
    "tipo_gestion",
    "concepto",
    "monto",
    "medio_pago",
]


# Textos que en la planilla significan «sin dato»
_VACIOS = {
    "",
    "no aplica",
    "vacio",
    "vacío",
    "-",
    "n/a",
    "na",
    "sin dato",
    "none",
    "nan",
}


RE_TELEFONO = re.compile(
    r"^\+56 ?9 ?[0-9]{4} ?[0-9]{4}$"
)

RE_EMAIL = re.compile(
    r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    re.IGNORECASE,
)

RE_RUT = re.compile(
    r"^[0-9]{7,8}-[0-9K]$"
)


# ============================================================
# UTILIDADES
# ============================================================

def es_vacio(v) -> bool:

    if v is None:
        return True

    if (
        isinstance(v, float)
        and math.isnan(v)
    ):
        return True

    return (
        isinstance(v, str)
        and v.strip().lower() in _VACIOS
    )


def texto(v) -> str | None:

    return (
        None
        if es_vacio(v)
        else str(v).strip()
    )


def _sin_tildes(s: str) -> str:

    return "".join(
        c
        for c in unicodedata.normalize(
            "NFD",
            s
        )
        if unicodedata.category(c) != "Mn"
    )


def en_lista(
    v,
    opciones: list[str]
) -> str | None:
    """Devuelve la opción oficial si coincide
    sin importar mayúsculas ni tildes.
    """

    if es_vacio(v):
        return None

    clave = _sin_tildes(
        str(v).strip().lower()
    )

    for op in opciones:

        if _sin_tildes(
            op.lower()
        ) == clave:

            return op

    return None


def normalizar_rut(rut) -> str:
    """'11.111.111-1 ' -> '11111111-1';
    'k' -> 'K'.
    """

    if es_vacio(rut):
        return ""

    return re.sub(
        r"[.\s]",
        "",
        str(rut)
    ).upper()


def rut_valido(rut) -> bool:
    """Mismo algoritmo que public.validar_rut()
    en Supabase.
    """

    r = normalizar_rut(
        rut
    )

    if not RE_RUT.match(r):
        return False

    cuerpo, dv = r.split("-")

    suma = 0
    mult = 2

    for d in reversed(
        cuerpo
    ):

        suma += int(d) * mult

        mult = (
            2
            if mult == 7
            else mult + 1
        )

    resto = 11 - (
        suma % 11
    )

    esperado = {
        11: "0",
        10: "K",
    }.get(
        resto,
        str(resto)
    )

    return dv == esperado


def a_fecha(v) -> date | None:
    """Acepta fecha de Excel, datetime,
    número de serie o texto dd-mm-aaaa /
    aaaa-mm-dd.
    """

    if es_vacio(v):
        return None

    if isinstance(
        v,
        datetime
    ):
        return v.date()

    if isinstance(
        v,
        date
    ):
        return v

    if hasattr(
        v,
        "to_pydatetime"
    ):

        return (
            v.to_pydatetime()
            .date()
        )

    if (
        isinstance(
            v,
            (int, float)
        )
        and 20000
        < float(v)
        < 80000
    ):

        return (
            date(
                1899,
                12,
                30
            )
            + timedelta(
                days=int(v)
            )
        )

    s = str(v).strip()

    for fmt in (
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y-%m-%d %H:%M:%S",
    ):

        try:

            return datetime.strptime(
                s,
                fmt
            ).date()

        except ValueError:

            pass

    return None


def a_entero(v) -> int | None:
    """100000 / 100000.0 / '$100.000'
    -> 100000.
    Devuelve None si no es entero.
    """

    if es_vacio(v):
        return None

    if isinstance(
        v,
        bool
    ):
        return None

    if isinstance(
        v,
        (int, float)
    ):

        return (
            int(v)
            if float(v).is_integer()
            else None
        )

    s = re.sub(
        r"[$\s.]",
        "",
        str(v)
    ).replace(
        ",",
        "."
    )

    try:

        f = float(
            s
        )

    except ValueError:

        return None

    return (
        int(f)
        if f.is_integer()
        else None
    )


def _acuerdo_existe(
    ref: dict,
    id_acuerdo: str
) -> bool:
    """Determina si un acuerdo ya existe
    en las referencias cargadas desde Supabase.

    Soporta referencias con una colección
    explícita 'acuerdos' y también versiones
    antiguas que solo traen 'cuotas'.
    """

    acuerdo = (
        id_acuerdo
        .strip()
        .upper()
    )


    acuerdos = (
        ref.get(
            "acuerdos",
            {}
        )
        or {}
    )


    if acuerdo in acuerdos:
        return True


    cuotas = (
        ref.get(
            "cuotas",
            {}
        )
        or {}
    )


    for clave in cuotas.keys():

        try:

            acuerdo_ref = str(
                clave[0]
            ).strip().upper()

        except (
            TypeError,
            IndexError,
        ):

            continue


        if acuerdo_ref == acuerdo:
            return True


    return False


# ============================================================
# CARGA DE PLANILLA
# ============================================================

def validar_planilla(
    filas: list[dict],
    ref: dict,
    hoy: date | None = None
):
    """Valida las filas de la hoja «ingresos».

    ref:
        clientes:
            {rut: id_cliente}

        casos:
            {rol_causa: (id_caso, id_cliente)}

        cuotas:
            {
                (id_acuerdo, numero_cuota):
                (id_cuota, id_cliente)
            }

        acuerdos:
            colección opcional con acuerdos
            existentes en Supabase.

        existentes:
            set de:
            (
                id_cliente,
                'aaaa-mm-dd',
                monto
            )

    Un acuerdo nuevo puede venir directamente
    desde la planilla cuando contiene:

        id_acuerdo
        numero_cuota
        monto_acordado
        total_cuotas
        monto_cuota
        primer_vencimiento

    Devuelve:

        validas:
            lista de dicts preparados para el
            proceso de incorporación.

        errores:
            lista de:
            {
                fila,
                columna,
                valor,
                mensaje
            }

        resumen:
            información para la vista previa.
    """

    hoy = (
        hoy
        or date.today()
    )

    validas = []
    errores = []
    resumen = []

    vistos = set()


    for i, f in enumerate(
        filas
    ):

        fila = i + 2

        if all(
            es_vacio(
                f.get(c)
            )
            for c in COLUMNAS_PLANILLA
        ):

            continue


        errs = []


        def err(
            col,
            msg
        ):

            errs.append(
                {
                    "fila": fila,
                    "columna": col,
                    "valor": (
                        ""
                        if es_vacio(
                            f.get(col)
                        )
                        else str(
                            f.get(col)
                        )
                    ),
                    "mensaje": msg,
                }
            )


        # ====================================================
        # CAMPOS OBLIGATORIOS
        # ====================================================

        for col in OBLIGATORIAS:

            if es_vacio(
                f.get(col)
            ):

                err(
                    col,
                    f"{col} es obligatorio"
                )


        # ====================================================
        # FECHA INGRESO
        # ====================================================

        fecha = a_fecha(
            f.get(
                "fecha_ingreso"
            )
        )


        if not es_vacio(
            f.get(
                "fecha_ingreso"
            )
        ):

            if fecha is None:

                err(
                    "fecha_ingreso",
                    (
                        "fecha_ingreso debe ser "
                        "una fecha válida "
                        "(dd-mm-aaaa)"
                    )
                )

            elif fecha > hoy:

                err(
                    "fecha_ingreso",
                    (
                        "fecha_ingreso no puede "
                        "ser una fecha futura"
                    )
                )


        # ====================================================
        # CLIENTE / RUT
        # ====================================================

        rut = normalizar_rut(
            f.get(
                "rut_cliente"
            )
        )

        id_cliente = None


        if rut:

            if not rut_valido(
                rut
            ):

                err(
                    "rut_cliente",
                    (
                        "rut_cliente no es un RUT válido "
                        "(formato 12345678-9, "
                        "dígito verificador correcto)"
                    )
                )

            else:

                id_cliente = (
                    ref.get(
                        "clientes",
                        {}
                    ).get(
                        rut
                    )
                )


                if id_cliente is None:

                    err(
                        "rut_cliente",
                        (
                            "RUT no encontrado en CLIENTE: "
                            "registre primero al cliente"
                        )
                    )


        # ====================================================
        # LISTAS CERRADAS
        # ====================================================

        materia = en_lista(
            f.get(
                "materia"
            ),
            MATERIAS
        )


        if (
            not es_vacio(
                f.get(
                    "materia"
                )
            )
            and materia is None
        ):

            err(
                "materia",
                (
                    "materia debe ser una de: "
                    + ", ".join(
                        MATERIAS
                    )
                )
            )


        gestion = en_lista(
            f.get(
                "tipo_gestion"
            ),
            TIPOS_GESTION
        )


        if (
            not es_vacio(
                f.get(
                    "tipo_gestion"
                )
            )
            and gestion is None
        ):

            err(
                "tipo_gestion",
                (
                    "tipo_gestion debe ser una de: "
                    + ", ".join(
                        TIPOS_GESTION
                    )
                )
            )


        concepto = en_lista(
            f.get(
                "concepto"
            ),
            CONCEPTOS
        )


        if (
            not es_vacio(
                f.get(
                    "concepto"
                )
            )
            and concepto is None
        ):

            err(
                "concepto",
                (
                    "concepto debe ser uno de: "
                    + ", ".join(
                        CONCEPTOS
                    )
                )
            )


        medio = en_lista(
            f.get(
                "medio_pago"
            ),
            MEDIOS_PAGO
        )


        if (
            not es_vacio(
                f.get(
                    "medio_pago"
                )
            )
            and medio is None
        ):

            err(
                "medio_pago",
                (
                    "medio_pago debe ser uno de: "
                    + ", ".join(
                        MEDIOS_PAGO
                    )
                )
            )


        # ====================================================
        # MONTO DEL INGRESO
        # ====================================================

        monto = a_entero(
            f.get(
                "monto"
            )
        )


        if not es_vacio(
            f.get(
                "monto"
            )
        ):

            if monto is None:

                err(
                    "monto",
                    (
                        "monto debe ser un número "
                        "entero, sin decimales"
                    )
                )

            elif monto <= 0:

                err(
                    "monto",
                    (
                        "monto debe ser "
                        "mayor que 0"
                    )
                )


        # ====================================================
        # CASO / ROL CAUSA
        # ====================================================

        id_caso = None

        rol = texto(
            f.get(
                "rol_causa"
            )
        )


        if rol:

            caso = (
                ref.get(
                    "casos",
                    {}
                ).get(
                    rol.upper()
                )
            )


            if caso is None:

                err(
                    "rol_causa",
                    (
                        "rol_causa no existe en CASO "
                        "(déjelo vacío si el pago "
                        "no tiene causa)"
                    )
                )

            else:

                id_caso = (
                    caso[0]
                )


                if (
                    id_cliente
                    and caso[1]
                    != id_cliente
                ):

                    err(
                        "rol_causa",
                        (
                            "rol_causa pertenece "
                            "a otro cliente"
                        )
                    )


        # ====================================================
        # ACUERDO Y CUOTA
        # ====================================================

        id_cuota = None

        nuevo_acuerdo = False

        acuerdo = texto(
            f.get(
                "id_acuerdo"
            )
        )

        ncuota_raw = f.get(
            "numero_cuota"
        )

        ncuota = None

        monto_acordado = None
        total_cuotas = None
        monto_cuota = None
        primer_vencimiento = None


        if (
            acuerdo
            or not es_vacio(
                ncuota_raw
            )
        ):

            ncuota = a_entero(
                ncuota_raw
            )


            if not acuerdo:

                err(
                    "id_acuerdo",
                    (
                        "id_acuerdo es obligatorio "
                        "si se indica numero_cuota"
                    )
                )


            elif es_vacio(
                ncuota_raw
            ):

                err(
                    "numero_cuota",
                    (
                        "numero_cuota es obligatorio "
                        "si se indica id_acuerdo"
                    )
                )


            elif (
                ncuota is None
                or ncuota <= 0
            ):

                err(
                    "numero_cuota",
                    (
                        "numero_cuota debe ser "
                        "un entero mayor que 0"
                    )
                )


            else:

                acuerdo = (
                    acuerdo
                    .strip()
                    .upper()
                )


                existe = _acuerdo_existe(
                    ref,
                    acuerdo
                )


                # ============================================
                # ACUERDO YA EXISTENTE
                # ============================================

                if existe:

                    cu = (
                        ref.get(
                            "cuotas",
                            {}
                        ).get(
                            (
                                acuerdo,
                                ncuota,
                            )
                        )
                    )


                    if cu is None:

                        err(
                            "numero_cuota",
                            (
                                f"la cuota {ncuota} "
                                f"no existe en el acuerdo "
                                f"{acuerdo}"
                            )
                        )

                    else:

                        id_cuota = (
                            cu[0]
                        )


                        if (
                            id_cliente
                            and cu[1]
                            != id_cliente
                        ):

                            err(
                                "id_acuerdo",
                                (
                                    "el acuerdo de pago "
                                    "pertenece a otro cliente"
                                )
                            )


                # ============================================
                # ACUERDO NUEVO
                # ============================================

                else:

                    nuevo_acuerdo = True


                    monto_acordado = a_entero(
                        f.get(
                            "monto_acordado"
                        )
                    )

                    total_cuotas = a_entero(
                        f.get(
                            "total_cuotas"
                        )
                    )

                    monto_cuota = a_entero(
                        f.get(
                            "monto_cuota"
                        )
                    )

                    primer_vencimiento = a_fecha(
                        f.get(
                            "primer_vencimiento"
                        )
                    )


                    # ----------------------------------------
                    # MONTO ACORDADO
                    # ----------------------------------------

                    if es_vacio(
                        f.get(
                            "monto_acordado"
                        )
                    ):

                        err(
                            "monto_acordado",
                            (
                                "monto_acordado es obligatorio "
                                "para crear un acuerdo nuevo"
                            )
                        )

                    elif (
                        monto_acordado is None
                        or monto_acordado <= 0
                    ):

                        err(
                            "monto_acordado",
                            (
                                "monto_acordado debe ser "
                                "un entero mayor que 0"
                            )
                        )


                    # ----------------------------------------
                    # TOTAL CUOTAS
                    # ----------------------------------------

                    if es_vacio(
                        f.get(
                            "total_cuotas"
                        )
                    ):

                        err(
                            "total_cuotas",
                            (
                                "total_cuotas es obligatorio "
                                "para crear un acuerdo nuevo"
                            )
                        )

                    elif (
                        total_cuotas is None
                        or total_cuotas <= 0
                    ):

                        err(
                            "total_cuotas",
                            (
                                "total_cuotas debe ser "
                                "un entero mayor que 0"
                            )
                        )


                    # ----------------------------------------
                    # MONTO CUOTA
                    # ----------------------------------------

                    if es_vacio(
                        f.get(
                            "monto_cuota"
                        )
                    ):

                        err(
                            "monto_cuota",
                            (
                                "monto_cuota es obligatorio "
                                "para crear un acuerdo nuevo"
                            )
                        )

                    elif (
                        monto_cuota is None
                        or monto_cuota <= 0
                    ):

                        err(
                            "monto_cuota",
                            (
                                "monto_cuota debe ser "
                                "un entero mayor que 0"
                            )
                        )


                    # ----------------------------------------
                    # PRIMER VENCIMIENTO
                    # ----------------------------------------

                    if es_vacio(
                        f.get(
                            "primer_vencimiento"
                        )
                    ):

                        err(
                            "primer_vencimiento",
                            (
                                "primer_vencimiento es obligatorio "
                                "para crear un acuerdo nuevo"
                            )
                        )

                    elif primer_vencimiento is None:

                        err(
                            "primer_vencimiento",
                            (
                                "primer_vencimiento debe ser "
                                "una fecha válida"
                            )
                        )


                    # ----------------------------------------
                    # NÚMERO DE CUOTA DENTRO DEL ACUERDO
                    # ----------------------------------------

                    if (
                        total_cuotas
                        and ncuota
                        and ncuota > total_cuotas
                    ):

                        err(
                            "numero_cuota",
                            (
                                f"numero_cuota {ncuota} "
                                f"no puede superar las "
                                f"{total_cuotas} cuotas "
                                "del acuerdo"
                            )
                        )


                    # ----------------------------------------
                    # CONSISTENCIA DEL MONTO
                    # ----------------------------------------

                    if (
                        monto_acordado
                        and total_cuotas
                        and monto_cuota
                    ):

                        total_calculado = (
                            total_cuotas
                            * monto_cuota
                        )


                        if (
                            total_calculado
                            != monto_acordado
                        ):

                            err(
                                "monto_cuota",
                                (
                                    "el monto de las cuotas "
                                    "no coincide con el monto acordado: "
                                    f"{total_cuotas} × "
                                    f"{monto_cuota} = "
                                    f"{total_calculado}, "
                                    f"pero monto_acordado es "
                                    f"{monto_acordado}"
                                )
                            )


        # ====================================================
        # DUPLICADOS
        # ====================================================

        if (
            not errs
            and id_cliente
            and fecha
            and monto
        ):

            clave = (
                id_cliente,
                fecha.isoformat(),
                monto,
            )


            if clave in ref.get(
                "existentes",
                set()
            ):

                err(
                    "monto",
                    (
                        "posible duplicado: ya existe "
                        "un ingreso de este cliente "
                        "con la misma fecha y monto"
                    )
                )


            elif clave in vistos:

                err(
                    "monto",
                    (
                        "fila repetida dentro "
                        "de la misma planilla"
                    )
                )


            vistos.add(
                clave
            )


        # ====================================================
        # RESUMEN
        # ====================================================

        estado = (
            "Válida"
            if not errs
            else "Con error"
        )


        detalle = (
            "; ".join(
                e["mensaje"]
                for e in errs
            )
        )


        if (
            not errs
            and nuevo_acuerdo
        ):

            detalle = (
                f"Acuerdo nuevo {acuerdo}: "
                f"se crearán "
                f"{total_cuotas} cuotas"
            )


        resumen.append(
            {
                "fila": fila,
                "rut_cliente": rut or "",
                "fecha_ingreso": fecha,
                "monto": monto,
                "estado": estado,
                "detalle": detalle,
            }
        )


        # ====================================================
        # ERRORES / FILA VÁLIDA
        # ====================================================

        if errs:

            errores.extend(
                errs
            )

        else:

            validas.append(
                {
                    # ----------------------------------------
                    # CAMPOS DE INGRESO
                    # ----------------------------------------
                    "id_cliente": id_cliente,
                    "id_caso": id_caso,
                    "id_cuota": id_cuota,
                    "fecha_ingreso": (
                        fecha.isoformat()
                    ),
                    "materia": materia,
                    "tipo_gestion": gestion,
                    "concepto": concepto,
                    "monto": monto,
                    "medio_pago": medio,
                    "observaciones": texto(
                        f.get(
                            "observaciones"
                        )
                    ),
                    "origen": "google_sheets",

                    # ----------------------------------------
                    # METADATOS DEL ACUERDO
                    # No se insertan directamente en INGRESO.
                    # ingresos.py los usará para crear primero
                    # el acuerdo y sus cuotas.
                    # ----------------------------------------
                    "_nuevo_acuerdo": nuevo_acuerdo,
                    "_id_acuerdo": acuerdo,
                    "_numero_cuota": ncuota,
                    "_monto_acordado": monto_acordado,
                    "_total_cuotas": total_cuotas,
                    "_monto_cuota": monto_cuota,
                    "_primer_vencimiento": (
                        primer_vencimiento.isoformat()
                        if primer_vencimiento
                        else None
                    ),
                }
            )


    return (
        validas,
        errores,
        resumen
    )


# ============================================================
# FORMULARIOS
# ============================================================

def validar_cliente(
    d: dict
) -> list[tuple[str, str]]:

    e = []


    if not rut_valido(
        d.get(
            "rut"
        )
    ):

        e.append(
            (
                "RUT",
                (
                    "RUT inválido: use el formato "
                    "12345678-9 con dígito "
                    "verificador correcto"
                ),
            )
        )


    if len(
        (
            d.get(
                "nombre_completo"
            )
            or ""
        ).strip()
    ) < 3:

        e.append(
            (
                "Nombre",
                (
                    "El nombre debe tener "
                    "al menos 3 caracteres"
                ),
            )
        )


    if not RE_TELEFONO.match(
        (
            d.get(
                "telefono"
            )
            or ""
        ).strip()
    ):

        e.append(
            (
                "Teléfono",
                (
                    "Teléfono inválido: use el formato "
                    "+56 9 1234 5678"
                ),
            )
        )


    if not RE_EMAIL.match(
        (
            d.get(
                "email"
            )
            or ""
        ).strip()
    ):

        e.append(
            (
                "Correo",
                (
                    "Correo inválido: debe tener el formato "
                    "nombre@dominio.cl"
                ),
            )
        )


    return e


def validar_reserva(
    d: dict
) -> list[tuple[str, str]]:

    e = []


    if not d.get(
        "id_bloque"
    ):

        e.append(
            (
                "Horario",
                "Seleccione un horario disponible",
            )
        )


    e += validar_cliente(
        d
    )


    if d.get(
        "modalidad"
    ) not in MODALIDADES:

        e.append(
            (
                "Modalidad",
                "Seleccione presencial u online",
            )
        )


    motivo = (
        d.get(
            "motivo"
        )
        or ""
    ).strip()


    if not motivo:

        e.append(
            (
                "Motivo",
                (
                    "Describa brevemente el motivo "
                    "de la consulta"
                ),
            )
        )


    elif len(
        motivo
    ) > 500:

        e.append(
            (
                "Motivo",
                (
                    "El motivo no puede "
                    "superar 500 caracteres"
                ),
            )
        )


    return e


def validar_evento(
    d: dict
) -> list[tuple[str, str]]:

    e = []


    if not d.get(
        "id_caso"
    ):

        e.append(
            (
                "Caso",
                "Seleccione el caso",
            )
        )


    if d.get(
        "tipo_evento"
    ) not in TIPOS_EVENTO:

        e.append(
            (
                "Tipo",
                (
                    "Seleccione el tipo "
                    "de evento"
                ),
            )
        )


    if not d.get(
        "fecha"
    ):

        e.append(
            (
                "Fecha",
                "La fecha es obligatoria",
            )
        )


    if (
        d.get(
            "tipo_evento"
        )
        == "audiencia"
        and not d.get(
            "hora"
        )
    ):

        e.append(
            (
                "Hora",
                (
                    "Una audiencia debe "
                    "tener hora"
                ),
            )
        )


    mod = d.get(
        "modalidad"
    )


    if (
        mod == "presencial"
        and not (
            d.get(
                "lugar"
            )
            or ""
        ).strip()
    ):

        e.append(
            (
                "Lugar",
                (
                    "Indique el lugar "
                    "(tribunal y sala) "
                    "de la audiencia presencial"
                ),
            )
        )


    enlace = (
        d.get(
            "enlace"
        )
        or ""
    ).strip()


    if (
        mod == "online"
        and not enlace
    ):

        e.append(
            (
                "Enlace",
                (
                    "Indique el enlace "
                    "de la audiencia online"
                ),
            )
        )


    if (
        enlace
        and not enlace.startswith(
            "https://"
        )
    ):

        e.append(
            (
                "Enlace",
                (
                    "El enlace debe comenzar "
                    "con https://"
                ),
            )
        )


    return e


def validar_bloqueo(
    d: dict
) -> list[tuple[str, str]]:

    e = []


    fi = d.get(
        "fecha_inicio"
    )

    ff = d.get(
        "fecha_fin"
    )


    if (
        not fi
        or not ff
    ):

        e.append(
            (
                "Fechas",
                (
                    "Indique fecha de inicio "
                    "y de término"
                ),
            )
        )


    elif ff < fi:

        e.append(
            (
                "Fechas",
                (
                    "La fecha de término no puede "
                    "ser anterior a la de inicio"
                ),
            )
        )


    hi = d.get(
        "hora_inicio"
    )

    hf = d.get(
        "hora_fin"
    )


    if (
        (hi is None)
        != (hf is None)
    ):

        e.append(
            (
                "Horas",
                (
                    "Indique hora de inicio y de término, "
                    "o ninguna para bloquear "
                    "el día completo"
                ),
            )
        )


    elif hi is not None:

        if not hf > hi:

            e.append(
                (
                    "Horas",
                    (
                        "La hora de término debe ser "
                        "posterior a la de inicio"
                    ),
                )
            )


        if (
            hi.hour < 9
            or (
                hf.hour,
                hf.minute,
            ) > (
                16,
                0,
            )
        ):

            e.append(
                (
                    "Horas",
                    (
                        "El bloqueo debe estar "
                        "entre 09:00 y 16:00"
                    ),
                )
            )


    if len(
        d.get(
            "motivo"
        )
        or ""
    ) > 200:

        e.append(
            (
                "Motivo",
                (
                    "El motivo no puede "
                    "superar 200 caracteres"
                ),
            )
        )


    return e


def validar_caso(
    d: dict,
    roles_existentes: set[str]
) -> list[tuple[str, str]]:

    e = []


    if not d.get(
        "id_cliente"
    ):

        e.append(
            (
                "Cliente",
                "Seleccione el cliente",
            )
        )


    rol = (
        d.get(
            "rol_causa"
        )
        or ""
    ).strip().upper()


    if not rol:

        e.append(
            (
                "Rol",
                (
                    "El rol de la causa es obligatorio "
                    "(ej.: C-1234-2026)"
                ),
            )
        )


    elif rol in roles_existentes:

        e.append(
            (
                "Rol",
                (
                    "Ya existe un caso "
                    "con ese rol"
                ),
            )
        )


    if d.get(
        "materia"
    ) not in MATERIAS:

        e.append(
            (
                "Materia",
                "Seleccione la materia",
            )
        )


    if not d.get(
        "fecha_inicio"
    ):

        e.append(
            (
                "Fecha",
                (
                    "La fecha de inicio "
                    "es obligatoria"
                ),
            )
        )


    return e


def cuotas_de_acuerdo(
    monto: int,
    n: int,
    primera: date
) -> list[dict]:
    """Reparte el monto en n cuotas mensuales;
    la última absorbe la diferencia.
    """

    base = (
        monto // n
    )

    out = []


    for k in range(
        1,
        n + 1
    ):

        mes = (
            primera.month
            - 1
            + (
                k - 1
            )
        )

        anio = (
            primera.year
            + mes // 12
        )

        mes = (
            mes % 12
            + 1
        )


        dias_mes = [
            31,
            (
                29
                if (
                    anio % 4 == 0
                    and (
                        anio % 100
                        or anio % 400 == 0
                    )
                )
                else 28
            ),
            31,
            30,
            31,
            30,
            31,
            31,
            30,
            31,
            30,
            31,
        ]


        dia = min(
            primera.day,
            dias_mes[
                mes - 1
            ]
        )


        out.append(
            {
                "numero_cuota": k,
                "monto_cuota": (
                    base
                    if k < n
                    else (
                        monto
                        - base
                        * (
                            n - 1
                        )
                    )
                ),
                "fecha_vencimiento": date(
                    anio,
                    mes,
                    dia
                ).isoformat(),
            }
        )


    return out
