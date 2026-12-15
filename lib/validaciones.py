"""Capa de validación de datos de NU Abogados.

Este archivo centraliza las reglas utilizadas por formularios
y por la carga de ingresos desde Excel / Google Sheets.
"""

from __future__ import annotations

import math
import re
import unicodedata
from datetime import date, datetime, timedelta, time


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
    "Otro",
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

RE_ROL_CAUSA = re.compile(
    r"^[A-Z]{1,3}-[0-9]{1,6}-[0-9]{4}$",
    re.IGNORECASE,
)


def es_vacio(v) -> bool:
    if v is None:
        return True

    if isinstance(v, float) and math.isnan(v):
        return True

    if isinstance(v, str):
        return v.strip().lower() in _VACIOS

    return False


def texto(v) -> str | None:
    if es_vacio(v):
        return None

    return str(v).strip()


def _sin_tildes(s: str) -> str:
    return "".join(
        c
        for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )


def en_lista(v, opciones: list[str]) -> str | None:
    if es_vacio(v):
        return None

    clave = _sin_tildes(
        str(v).strip().lower()
    )

    for opcion in opciones:
        if _sin_tildes(opcion.lower()) == clave:
            return opcion

    return None


# ============================================================
# FECHAS, FERIADOS Y AGENDA
# ============================================================

def es_feriado_chile(fecha: date) -> bool:
    """Feriados nacionales fijos relevantes para impedir reservas."""

    if not isinstance(fecha, date):
        return False

    fijos = {
        (1, 1),
        (5, 1),
        (5, 21),
        (6, 20),
        (7, 16),
        (8, 15),
        (9, 18),
        (9, 19),
        (10, 31),
        (11, 1),
        (12, 8),
        (12, 25),
    }

    return (
        fecha.month,
        fecha.day,
    ) in fijos


def fecha_hora_pasada(
    fecha: date,
    hora: time | None,
    ahora: datetime | None = None,
) -> bool:

    if not fecha:
        return False

    ahora = ahora or datetime.now()

    if fecha < ahora.date():
        return True

    if (
        fecha > ahora.date()
        or hora is None
    ):
        return False

    return (
        datetime.combine(
            fecha,
            hora,
        )
        <= ahora
    )


def rol_causa_valido(
    rol: str | None
) -> bool:

    valor = (
        rol
        or ""
    ).strip().upper()

    if (
        not valor
        or not RE_ROL_CAUSA.fullmatch(
            valor
        )
    ):
        return False

    try:
        anio = int(
            valor.rsplit(
                "-",
                1,
            )[1]
        )

    except Exception:
        return False

    return (
        2000
        <= anio
        <= 2100
    )


# ============================================================
# RUT
# ============================================================

def normalizar_rut(rut) -> str:

    if es_vacio(rut):
        return ""

    return re.sub(
        r"[.\s]",
        "",
        str(rut),
    ).upper()


def rut_valido(rut) -> bool:

    r = normalizar_rut(
        rut
    )

    if not RE_RUT.match(r):
        return False

    cuerpo, dv = r.split("-")

    suma = 0
    multiplicador = 2

    for digito in reversed(
        cuerpo
    ):

        suma += (
            int(digito)
            * multiplicador
        )

        multiplicador = (
            2
            if multiplicador == 7
            else multiplicador + 1
        )

    resto = (
        11
        - suma % 11
    )

    esperado = {
        11: "0",
        10: "K",
    }.get(
        resto,
        str(resto),
    )

    return (
        dv
        == esperado
    )


# ============================================================
# CONVERSIONES
# ============================================================

def a_fecha(v) -> date | None:

    if es_vacio(v):
        return None

    if isinstance(
        v,
        datetime,
    ):
        return v.date()

    if isinstance(
        v,
        date,
    ):
        return v

    if hasattr(
        v,
        "to_pydatetime",
    ):
        return (
            v.to_pydatetime()
            .date()
        )

    if (
        isinstance(
            v,
            (int, float),
        )
        and 20000
        < float(v)
        < 80000
    ):

        return (
            date(
                1899,
                12,
                30,
            )
            + timedelta(
                days=int(v)
            )
        )

    valor = str(
        v
    ).strip()

    formatos = (
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y-%m-%d %H:%M:%S",
    )

    for formato in formatos:

        try:

            return datetime.strptime(
                valor,
                formato,
            ).date()

        except ValueError:
            pass

    return None


def a_entero(v) -> int | None:

    if es_vacio(v):
        return None

    if isinstance(
        v,
        bool,
    ):
        return None

    if isinstance(
        v,
        (int, float),
    ):

        return (
            int(v)
            if float(v).is_integer()
            else None
        )

    valor = re.sub(
        r"[$\s.]",
        "",
        str(v),
    ).replace(
        ",",
        ".",
    )

    try:

        numero = float(
            valor
        )

    except ValueError:
        return None

    return (
        int(numero)
        if numero.is_integer()
        else None
    )


# ============================================================
# VALIDACIÓN DE PLANILLA
# ============================================================

def validar_planilla(
    filas: list[dict],
    ref: dict,
    hoy: date | None = None,
):

    hoy = (
        hoy
        or date.today()
    )

    validas = []
    errores = []
    resumen = []

    vistos = set()

    for indice, fila_excel in enumerate(
        filas
    ):

        numero_fila = (
            indice + 2
        )

        if all(
            es_vacio(
                fila_excel.get(
                    columna
                )
            )
            for columna in COLUMNAS_PLANILLA
        ):
            continue

        errs = []

        def err(
            columna,
            mensaje,
        ):

            errs.append(
                {
                    "fila":
                        numero_fila,

                    "columna":
                        columna,

                    "valor":
                        ""
                        if es_vacio(
                            fila_excel.get(
                                columna
                            )
                        )
                        else str(
                            fila_excel.get(
                                columna
                            )
                        ),

                    "mensaje":
                        mensaje,
                }
            )

        for columna in OBLIGATORIAS:

            if es_vacio(
                fila_excel.get(
                    columna
                )
            ):

                mensajes = {
                    "fecha_ingreso":
                        "Debe ingresar la fecha del pago.",

                    "rut_cliente":
                        "Debe ingresar el RUT del cliente.",

                    "materia":
                        "Debe seleccionar la materia.",

                    "tipo_gestion":
                        "Debe seleccionar el tipo de gestión.",

                    "concepto":
                        "Debe seleccionar el concepto del ingreso.",

                    "monto":
                        "Debe ingresar el monto.",

                    "medio_pago":
                        "Debe seleccionar el medio de pago.",
                }

                err(
                    columna,
                    mensajes.get(
                        columna,
                        "Este campo es obligatorio.",
                    ),
                )

        fecha = a_fecha(
            fila_excel.get(
                "fecha_ingreso"
            )
        )

        if not es_vacio(
            fila_excel.get(
                "fecha_ingreso"
            )
        ):

            if fecha is None:

                err(
                    "fecha_ingreso",
                    (
                        "La fecha de ingreso no es válida. "
                        "Utilice formato día-mes-año."
                    ),
                )

            elif fecha > hoy:

                err(
                    "fecha_ingreso",
                    (
                        "La fecha del ingreso no puede "
                        "ser posterior a hoy."
                    ),
                )

        rut = normalizar_rut(
            fila_excel.get(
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
                        "El RUT ingresado no es válido. "
                        "Revise el número y el dígito verificador."
                    ),
                )

            else:

                id_cliente = (
                    ref.get(
                        "clientes",
                        {},
                    ).get(
                        rut
                    )
                )

                if id_cliente is None:

                    err(
                        "rut_cliente",
                        (
                            "El cliente no está registrado "
                            "en la app. Créelo primero en Clientes."
                        ),
                    )

        materia = en_lista(
            fila_excel.get(
                "materia"
            ),
            MATERIAS,
        )

        if (
            not es_vacio(
                fila_excel.get(
                    "materia"
                )
            )
            and materia is None
        ):

            err(
                "materia",
                (
                    "La materia ingresada no corresponde "
                    "a una de las opciones permitidas."
                ),
            )

        gestion = en_lista(
            fila_excel.get(
                "tipo_gestion"
            ),
            TIPOS_GESTION,
        )

        if (
            not es_vacio(
                fila_excel.get(
                    "tipo_gestion"
                )
            )
            and gestion is None
        ):

            err(
                "tipo_gestion",
                (
                    "El tipo de gestión ingresado "
                    "no corresponde a una opción válida."
                ),
            )

        concepto = en_lista(
            fila_excel.get(
                "concepto"
            ),
            CONCEPTOS,
        )

        if (
            not es_vacio(
                fila_excel.get(
                    "concepto"
                )
            )
            and concepto is None
        ):

            err(
                "concepto",
                (
                    "El concepto ingresado "
                    "no corresponde a una opción válida."
                ),
            )

        medio = en_lista(
            fila_excel.get(
                "medio_pago"
            ),
            MEDIOS_PAGO,
        )

        if (
            not es_vacio(
                fila_excel.get(
                    "medio_pago"
                )
            )
            and medio is None
        ):

            err(
                "medio_pago",
                (
                    "El medio de pago ingresado "
                    "no corresponde a una opción válida."
                ),
            )

        monto = a_entero(
            fila_excel.get(
                "monto"
            )
        )

        if not es_vacio(
            fila_excel.get(
                "monto"
            )
        ):

            if monto is None:

                err(
                    "monto",
                    (
                        "El monto debe ser un número "
                        "entero sin decimales."
                    ),
                )

            elif monto <= 0:

                err(
                    "monto",
                    (
                        "El monto debe ser "
                        "mayor que $0."
                    ),
                )

        if (
            not errs
            and id_cliente
            and fecha
            and monto
        ):

            clave_ingreso = (
                id_cliente,
                fecha.isoformat(),
                monto,
            )

            if (
                clave_ingreso
                in ref.get(
                    "existentes",
                    set(),
                )
            ):

                resumen.append(
                    {
                        "fila":
                            numero_fila,

                        "rut_cliente":
                            rut,

                        "fecha_ingreso":
                            fecha,

                        "monto":
                            monto,

                        "estado":
                            "Ya registrada",

                        "detalle":
                            (
                                "Este ingreso ya existe "
                                "en Supabase."
                            ),
                    }
                )

                continue

        id_caso = None

        rol = texto(
            fila_excel.get(
                "rol_causa"
            )
        )

        if rol:

            caso = (
                ref.get(
                    "casos",
                    {},
                ).get(
                    rol.upper()
                )
            )

            if caso is None:

                err(
                    "rol_causa",
                    (
                        "El rol de causa no está registrado "
                        "en la app. Revíselo o déjelo vacío "
                        "si el pago no corresponde a una causa."
                    ),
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
                            "El rol de causa pertenece "
                            "a otro cliente."
                        ),
                    )

        id_cuota = None

        acuerdo = texto(
            fila_excel.get(
                "id_acuerdo"
            )
        )

        numero_cuota_raw = (
            fila_excel.get(
                "numero_cuota"
            )
        )

        numero_cuota = None

        if (
            acuerdo
            or not es_vacio(
                numero_cuota_raw
            )
        ):

            numero_cuota = a_entero(
                numero_cuota_raw
            )

            if not acuerdo:

                err(
                    "id_acuerdo",
                    (
                        "Debe indicar el ID de acuerdo "
                        "cuando se informa un número de cuota."
                    ),
                )

            elif es_vacio(
                numero_cuota_raw
            ):

                err(
                    "numero_cuota",
                    (
                        "Debe indicar el número de cuota "
                        "cuando se informa un acuerdo."
                    ),
                )

            elif (
                numero_cuota is None
                or numero_cuota <= 0
            ):

                err(
                    "numero_cuota",
                    (
                        "El número de cuota debe ser "
                        "un número entero mayor que 0."
                    ),
                )

            else:

                acuerdo = (
                    acuerdo
                    .strip()
                    .upper()
                )

                acuerdo_ref = (
                    ref.get(
                        "acuerdos",
                        {},
                    ).get(
                        acuerdo
                    )
                )

                if acuerdo_ref is None:

                    err(
                        "id_acuerdo",
                        (
                            f"El acuerdo {acuerdo} no existe. "
                            "Créelo primero en Acuerdos y cuotas."
                        ),
                    )

                else:

                    if (
                        id_cliente
                        and acuerdo_ref.get(
                            "id_cliente"
                        )
                        != id_cliente
                    ):

                        err(
                            "id_acuerdo",
                            (
                                "El acuerdo de pago "
                                "pertenece a otro cliente."
                            ),
                        )

                    cuota = (
                        ref.get(
                            "cuotas",
                            {},
                        ).get(
                            (
                                acuerdo,
                                numero_cuota,
                            )
                        )
                    )

                    if cuota is None:

                        err(
                            "numero_cuota",
                            (
                                f"La cuota {numero_cuota} "
                                f"no existe en el acuerdo "
                                f"{acuerdo}."
                            ),
                        )

                    else:

                        id_cuota = (
                            cuota[0]
                        )

                        if (
                            id_cliente
                            and cuota[1]
                            and cuota[1]
                            != id_cliente
                        ):

                            err(
                                "id_acuerdo",
                                (
                                    "La cuota indicada pertenece "
                                    "a otro cliente."
                                ),
                            )

        repetida = False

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

            if clave in vistos:
                repetida = True

            else:
                vistos.add(
                    clave
                )

        if errs:

            estado = (
                "Con error"
            )

            detalle = "; ".join(
                error[
                    "mensaje"
                ]
                for error in errs
            )

        elif repetida:

            estado = (
                "Ya registrada"
            )

            detalle = (
                "Esta fila está repetida "
                "dentro de la misma planilla."
            )

        else:

            estado = (
                "Nueva"
            )

            detalle = ""

        resumen.append(
            {
                "fila":
                    numero_fila,

                "rut_cliente":
                    rut or "",

                "fecha_ingreso":
                    fecha,

                "monto":
                    monto,

                "estado":
                    estado,

                "detalle":
                    detalle,
            }
        )

        if errs:

            errores.extend(
                errs
            )

        elif not repetida:

            validas.append(
                {
                    "id_cliente":
                        id_cliente,

                    "id_caso":
                        id_caso,

                    "id_cuota":
                        id_cuota,

                    "fecha_ingreso":
                        fecha.isoformat(),

                    "materia":
                        materia,

                    "tipo_gestion":
                        gestion,

                    "concepto":
                        concepto,

                    "monto":
                        monto,

                    "medio_pago":
                        medio,

                    "observaciones":
                        texto(
                            fila_excel.get(
                                "observaciones"
                            )
                        ),

                    "origen":
                        "google_sheets",

                    "_id_acuerdo":
                        acuerdo,

                    "_numero_cuota":
                        numero_cuota,
                }
            )

    return (
        validas,
        errores,
        resumen,
    )


# ============================================================
# VALIDACIÓN CLIENTE
# ============================================================

def validar_cliente(
    d: dict
) -> list[tuple[str, str]]:

    errores = []

    if not rut_valido(
        d.get(
            "rut"
        )
    ):

        errores.append(
            (
                "RUT",
                (
                    "RUT inválido. Utilice formato "
                    "12345678-9 con dígito "
                    "verificador correcto."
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

        errores.append(
            (
                "Nombre",
                (
                    "El nombre debe tener "
                    "al menos 3 caracteres."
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

        errores.append(
            (
                "Teléfono",
                (
                    "Teléfono inválido. Utilice "
                    "el formato +56 9 1234 5678."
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

        errores.append(
            (
                "Correo",
                (
                    "Correo inválido. Utilice formato "
                    "nombre@dominio.cl."
                ),
            )
        )

    return errores


# ============================================================
# VALIDACIÓN RESERVA
# ============================================================

def validar_reserva(
    d: dict
) -> list[tuple[str, str]]:

    errores = []

    if not d.get(
        "id_bloque"
    ):

        errores.append(
            (
                "Horario",
                (
                    "Seleccione un horario "
                    "disponible."
                ),
            )
        )

    errores += validar_cliente(
        d
    )

    if d.get(
        "modalidad"
    ) not in MODALIDADES:

        errores.append(
            (
                "Modalidad",
                (
                    "Seleccione modalidad "
                    "presencial u online."
                ),
            )
        )

    motivo = (
        d.get(
            "motivo"
        )
        or ""
    ).strip()

    if not motivo:

        errores.append(
            (
                "Motivo",
                (
                    "Describa brevemente "
                    "el motivo de la consulta."
                ),
            )
        )

    elif len(
        motivo
    ) > 500:

        errores.append(
            (
                "Motivo",
                (
                    "El motivo no puede superar "
                    "500 caracteres."
                ),
            )
        )

    return errores


# ============================================================
# VALIDACIÓN EVENTO / AUDIENCIA
# ============================================================

def validar_evento(
    d: dict
) -> list[tuple[str, str]]:

    errores = []

    if not d.get(
        "id_caso"
    ):

        errores.append(
            (
                "Caso",
                "Seleccione el caso.",
            )
        )

    if d.get(
        "tipo_evento"
    ) not in TIPOS_EVENTO:

        errores.append(
            (
                "Tipo",
                (
                    "Seleccione el tipo "
                    "de evento."
                ),
            )
        )

    if not d.get(
        "fecha"
    ):

        errores.append(
            (
                "Fecha",
                (
                    "La fecha es "
                    "obligatoria."
                ),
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

        errores.append(
            (
                "Hora",
                (
                    "Una audiencia debe "
                    "tener hora."
                ),
            )
        )

    modalidad = d.get(
        "modalidad"
    )

    if (
        modalidad == "presencial"
        and not (
            d.get(
                "lugar"
            )
            or ""
        ).strip()
    ):

        errores.append(
            (
                "Lugar",
                (
                    "Indique tribunal, sala "
                    "o lugar de la audiencia."
                ),
            )
        )

    acceso = (
        d.get(
            "enlace"
        )
        or ""
    ).strip()

    if (
        modalidad == "online"
        and not acceso
    ):

        errores.append(
            (
                "Acceso online",
                (
                    "Indique enlace, ID, código "
                    "o instrucciones de acceso."
                ),
            )
        )

    if len(
        acceso
    ) > 500:

        errores.append(
            (
                "Acceso online",
                (
                    "La información de acceso "
                    "no puede superar 500 caracteres."
                ),
            )
        )

    descripcion = (
        d.get(
            "descripcion"
        )
        or ""
    ).strip()

    if len(
        descripcion
    ) > 1000:

        errores.append(
            (
                "Descripción",
                (
                    "La descripción no puede "
                    "superar 1000 caracteres."
                ),
            )
        )

    return errores


# ============================================================
# VALIDACIÓN BLOQUEO
# ============================================================

def validar_bloqueo(
    d: dict
) -> list[tuple[str, str]]:

    errores = []

    fecha_inicio = d.get(
        "fecha_inicio"
    )

    fecha_fin = d.get(
        "fecha_fin"
    )

    if (
        not fecha_inicio
        or not fecha_fin
    ):

        errores.append(
            (
                "Fechas",
                (
                    "Indique fecha de inicio "
                    "y fecha de término."
                ),
            )
        )

    elif (
        fecha_fin
        < fecha_inicio
    ):

        errores.append(
            (
                "Fechas",
                (
                    "La fecha de término no puede "
                    "ser anterior a la de inicio."
                ),
            )
        )

    hora_inicio = d.get(
        "hora_inicio"
    )

    hora_fin = d.get(
        "hora_fin"
    )

    if (
        (hora_inicio is None)
        != (hora_fin is None)
    ):

        errores.append(
            (
                "Horas",
                (
                    "Indique hora de inicio y término, "
                    "o ninguna para bloquear "
                    "el día completo."
                ),
            )
        )

    elif hora_inicio is not None:

        if not (
            hora_fin
            > hora_inicio
        ):

            errores.append(
                (
                    "Horas",
                    (
                        "La hora de término debe "
                        "ser posterior a la de inicio."
                    ),
                )
            )

        if (
            hora_inicio.hour < 9
            or (
                hora_fin.hour,
                hora_fin.minute,
            )
            > (
                16,
                0,
            )
        ):

            errores.append(
                (
                    "Horas",
                    (
                        "El bloqueo debe estar "
                        "entre 09:00 y 16:00."
                    ),
                )
            )

    if len(
        d.get(
            "motivo"
        )
        or ""
    ) > 200:

        errores.append(
            (
                "Motivo",
                (
                    "El motivo no puede superar "
                    "200 caracteres."
                ),
            )
        )

    return errores


# ============================================================
# VALIDACIÓN CASO
# ============================================================

def validar_caso(
    d: dict,
    roles_existentes: set[str],
) -> list[tuple[str, str]]:

    errores = []

    if not d.get(
        "id_cliente"
    ):

        errores.append(
            (
                "Cliente",
                "Seleccione el cliente.",
            )
        )

    rol = (
        d.get(
            "rol_causa"
        )
        or ""
    ).strip().upper()

    if not rol:

        errores.append(
            (
                "Rol",
                (
                    "El rol de la causa "
                    "es obligatorio."
                ),
            )
        )

    elif not rol_causa_valido(
        rol
    ):

        errores.append(
            (
                "Rol",
                (
                    "Ingrese un rol válido, "
                    "por ejemplo C-1234-2026."
                ),
            )
        )

    elif (
        rol
        in roles_existentes
    ):

        errores.append(
            (
                "Rol",
                (
                    "Ya existe un caso "
                    "con ese rol."
                ),
            )
        )

    if d.get(
        "materia"
    ) not in MATERIAS:

        errores.append(
            (
                "Materia",
                "Seleccione la materia.",
            )
        )

    if not d.get(
        "fecha_inicio"
    ):

        errores.append(
            (
                "Fecha",
                (
                    "La fecha de inicio "
                    "es obligatoria."
                ),
            )
        )

    return errores


# ============================================================
# GENERACIÓN DE CUOTAS
# ============================================================

def cuotas_de_acuerdo(
    monto: int,
    n: int,
    primera: date,
) -> list[dict]:

    base = (
        monto
        // n
    )

    cuotas = []

    for numero in range(
        1,
        n + 1,
    ):

        mes_calculado = (
            primera.month
            - 1
            + (
                numero
                - 1
            )
        )

        anio = (
            primera.year
            + mes_calculado
            // 12
        )

        mes = (
            mes_calculado
            % 12
            + 1
        )

        dias_mes = [
            31,
            (
                29
                if (
                    anio % 4 == 0
                    and (
                        anio % 100 != 0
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
            ],
        )

        cuotas.append(
            {
                "numero_cuota":
                    numero,

                "monto_cuota":
                    (
                        base
                        if numero < n
                        else (
                            monto
                            - base
                            * (
                                n - 1
                            )
                        )
                    ),

                "fecha_vencimiento":
                    date(
                        anio,
                        mes,
                        dia,
                    ).isoformat(),
            }
        )

    return cuotas
