"""Capa de validación de datos de NU Abogados.

Este archivo centraliza las reglas utilizadas por formularios
y por la carga de ingresos desde Excel / Google Sheets.
"""

from __future__ import annotations

import math
import re
import unicodedata
from datetime import date, datetime, timedelta


# ============================================================
# CATÁLOGOS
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


# ============================================================
# COLUMNAS OFICIALES DE LA PLANILLA DE INGRESOS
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


# ============================================================
# VALORES CONSIDERADOS VACÍOS
# ============================================================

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


# ============================================================
# EXPRESIONES REGULARES
# ============================================================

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
# FUNCIONES GENERALES
# ============================================================

def es_vacio(v) -> bool:

    if v is None:
        return True

    if isinstance(v, float) and math.isnan(v):
        return True

    if isinstance(v, str):
        return (
            v.strip().lower()
            in _VACIOS
        )

    return False


def texto(v) -> str | None:

    if es_vacio(v):
        return None

    return str(v).strip()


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

    if es_vacio(v):
        return None

    clave = _sin_tildes(
        str(v).strip().lower()
    )

    for opcion in opciones:

        if (
            _sin_tildes(
                opcion.lower()
            )
            == clave
        ):
            return opcion

    return None


# ============================================================
# RUT
# ============================================================

def normalizar_rut(rut) -> str:

    if es_vacio(rut):
        return ""

    return re.sub(
        r"[.\s]",
        "",
        str(rut)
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

    for digito in reversed(cuerpo):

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
        - (
            suma % 11
        )
    )

    esperado = {
        11: "0",
        10: "K",
    }.get(
        resto,
        str(resto)
    )

    return dv == esperado


# ============================================================
# CONVERSIONES
# ============================================================

def a_fecha(v) -> date | None:

    if es_vacio(v):
        return None

    if isinstance(v, datetime):
        return v.date()

    if isinstance(v, date):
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
                formato
            ).date()

        except ValueError:
            pass

    return None


def a_entero(v) -> int | None:

    if es_vacio(v):
        return None

    if isinstance(v, bool):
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

    valor = re.sub(
        r"[$\s.]",
        "",
        str(v)
    ).replace(
        ",",
        "."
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
    hoy: date | None = None
):
    """
    Valida la hoja de ingresos.

    Estados posibles:

    Nueva
        El ingreso es correcto y todavía no existe en Supabase.

    Ya registrada
        El ingreso ya existe o está repetido dentro de la misma
        planilla. Se omite automáticamente.

    Con error
        Existe un problema real que debe corregirse.

    Los acuerdos y cuotas NO se crean desde Excel.
    Deben existir previamente en la aplicación.
    """

    hoy = (
        hoy
        or date.today()
    )

    validas = []
    errores = []
    resumen = []

    vistos = set()

    # --------------------------------------------------------
    # RECORRER FILAS
    # --------------------------------------------------------

    for indice, fila_excel in enumerate(
        filas
    ):

        numero_fila = (
            indice + 2
        )

        # Ignorar filas completamente vacías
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

        # ----------------------------------------------------
        # FUNCIÓN PARA AGREGAR ERROR
        # ----------------------------------------------------

        def err(
            columna,
            mensaje
        ):

            errs.append(
                {
                    "fila":
                        numero_fila,

                    "columna":
                        columna,

                    "valor":
                        (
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
                            )
                        ),

                    "mensaje":
                        mensaje,
                }
            )

        # ====================================================
        # CAMPOS OBLIGATORIOS
        # ====================================================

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
                        "Este campo es obligatorio."
                    )
                )

        # ====================================================
        # FECHA
        # ====================================================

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

        # ====================================================
        # RUT Y CLIENTE
        # ====================================================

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
                        {}
                    ).get(
                        rut
                    )
                )

                if id_cliente is None:

                    err(
                        "rut_cliente",
                        (
                            "El cliente no está registrado "
                            "en la app. Créelo primero "
                            "en Clientes."
                        ),
                    )

        # ====================================================
        # MATERIA
        # ====================================================

        materia = en_lista(
            fila_excel.get(
                "materia"
            ),
            MATERIAS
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

        # ====================================================
        # TIPO DE GESTIÓN
        # ====================================================

        gestion = en_lista(
            fila_excel.get(
                "tipo_gestion"
            ),
            TIPOS_GESTION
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

        # ====================================================
        # CONCEPTO
        # ====================================================

        concepto = en_lista(
            fila_excel.get(
                "concepto"
            ),
            CONCEPTOS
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

        # ====================================================
        # MEDIO DE PAGO
        # ====================================================

        medio = en_lista(
            fila_excel.get(
                "medio_pago"
            ),
            MEDIOS_PAGO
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

        # ====================================================
        # MONTO
        # ====================================================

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

        # ====================================================
        # DETECTAR SI YA EXISTE
        # ====================================================

        clave_ingreso = None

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

            # ------------------------------------------------
            # YA EXISTE EN SUPABASE
            # ------------------------------------------------

            if (
                clave_ingreso
                in ref.get(
                    "existentes",
                    set()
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

        # ====================================================
        # ROL DE CAUSA
        # ====================================================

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
                    {}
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

        # ====================================================
        # ACUERDO Y CUOTA
        # ====================================================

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

            # ------------------------------------------------
            # CUOTA SIN ACUERDO
            # ------------------------------------------------

            if not acuerdo:

                err(
                    "id_acuerdo",
                    (
                        "Debe indicar el ID de acuerdo "
                        "cuando se informa un número de cuota."
                    ),
                )

            # ------------------------------------------------
            # ACUERDO SIN CUOTA
            # ------------------------------------------------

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

            # ------------------------------------------------
            # NÚMERO INVÁLIDO
            # ------------------------------------------------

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
                        {}
                    ).get(
                        acuerdo
                    )
                )

                # --------------------------------------------
                # ACUERDO NO EXISTE
                # --------------------------------------------

                if acuerdo_ref is None:

                    err(
                        "id_acuerdo",
                        (
                            f"El acuerdo {acuerdo} no existe. "
                            "Créelo primero en "
                            "Acuerdos y cuotas."
                        ),
                    )

                else:

                    # ----------------------------------------
                    # ACUERDO DE OTRO CLIENTE
                    # ----------------------------------------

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
                            {}
                        ).get(
                            (
                                acuerdo,
                                numero_cuota
                            )
                        )
                    )

                    # ----------------------------------------
                    # CUOTA NO EXISTE
                    # ----------------------------------------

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

        # ====================================================
        # REPETIDA DENTRO DEL MISMO EXCEL
        # ====================================================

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

        # ====================================================
        # RESULTADO DE LA FILA
        # ====================================================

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

        # ====================================================
        # RESUMEN
        # ====================================================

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

        # ====================================================
        # ERRORES REALES
        # ====================================================

        if errs:

            errores.extend(
                errs
            )

        # ====================================================
        # SOLO FILAS NUEVAS SE GUARDAN
        # ====================================================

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
        modalidad
        == "presencial"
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
                hora_fin.minute
            )
            > (
                16,
                0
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
    roles_existentes: set[str]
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

    elif rol in roles_existentes:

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
    primera: date
) -> list[dict]:

    base = (
        monto
        // n
    )

    cuotas = []

    for numero in range(
        1,
        n + 1
    ):

        mes_calculado = (
            primera.month
            - 1
            + (
                numero - 1
            )
        )

        anio = (
            primera.year
            + mes_calculado // 12
        )

        mes = (
            mes_calculado % 12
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
            ]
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
                        dia
                    ).isoformat(),
            }
        )

    return cuotas
