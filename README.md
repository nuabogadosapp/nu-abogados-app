# NU Abogados · Aplicación de gestión

Proyecto Integrador Transversal UCN 2026 · Grupo 9 (Fernanda Ortega, Millaray Rivera, Pía Campusano)
Socio comunitario: NU Abogados (Sergio Urra Pizarro)

Aplicación en **Streamlit** conectada a **Supabase** que implementa el prototipo de Figma:
reserva pública de horas, panel privado del abogado, carga validada de la planilla de ingresos,
control de cuotas y reportes descargables. Los indicadores se publican en **Looker Studio**.

Arquitectura (Clase 4): Figma (diseño) → Streamlit (interfaz y validación, capa 2) → Supabase (datos, RLS y restricciones, capa 3).
La capa 1 es la planilla con listas desplegables (`plantilla/plantilla_ingresos.xlsx`).

## Pantallas

| Rol | Página | Pantalla del Figma |
|---|---|---|
| Visitante | Inicio (sobre el estudio) | Pantalla 2 · versión cliente |
| Visitante | Reservar hora → confirmación con código | Sitio público |
| Visitante | Acceso abogados | Pantalla 1 · Acceso según rol |
| Abogado | Panel principal (indicadores del día) | Pantalla 2 · versión abogado |
| Abogado | Citas y disponibilidad (citas, bloqueos, generar bloques) | Agenda |
| Abogado | Audiencias y fechas (formulario con validación) | Pantalla 3 · Formulario de ingreso |
| Abogado | Clientes y expedientes (ficha, seguimiento, tareas, pagos) | Pantalla 4 · Consulta o listado |
| Abogado | Casos | Expedientes |
| Abogado | Ingresos (cargar planilla, registro manual, historial) | Pantalla 5 · Carga de planilla |
| Abogado | Acuerdos y cuotas | Control de cuotas |
| Abogado | Reportes (filtros, gráficos, descarga .xlsx) | Pantalla 6 · Descarga de reporte |

El menú cambia según el rol (`st.navigation`): sin sesión solo aparecen las 3 páginas públicas.
Aunque alguien llegue a una página privada, Supabase no le devuelve datos (RLS con `es_abogado()`).

## Estructura

```
app.py                     navegación por rol
lib/validaciones.py        capa 2: reglas y mensajes (sin Streamlit, con pruebas)
lib/db.py                  conexión supabase-py con st.secrets, sesión por visitante
lib/reporte.py             planilla de salida (resumen, detalle, cuotas)
lib/ui.py                  formato ($, fechas) y tablas
paginas/                   una página por pantalla
plantilla/                 plantilla de 12 columnas + ejemplo con errores para la demo
sql/01_looker_modelo_estrella.sql   vistas del modelo estrella + usuario de solo lectura
tests/test_validaciones.py pruebas de la capa 2
```

## Ejecutar en local

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # y completar url + anon_key
streamlit run app.py
```

Pruebas: `python tests/test_validaciones.py`

## Antes de usarla, en Supabase

1. El esquema, los ajustes del modelo estrella y los datos de octubre ya deben estar cargados.
2. **Authentication → Users → Add user**: crear la cuenta del abogado (correo y contraseña).
3. SQL Editor (reemplazando el UUID y los datos):
   ```sql
   insert into public.usuario (id_usuario, nombre, email)
   values ('UUID-DEL-USUARIO', 'Sergio Urra Pizarro', 'correo@ejemplo.cl');
   ```
4. Entrar a la app como abogado → *Citas y disponibilidad* → *Generar bloques* (crea los horarios que ve el público).
5. Para Looker Studio: ejecutar `sql/01_looker_modelo_estrella.sql` (cambiar la contraseña primero).

## Publicar en Streamlit Community Cloud

1. Subir esta carpeta a un repositorio de GitHub (el `.gitignore` deja fuera `secrets.toml`).
2. En share.streamlit.io → *Create app* → elegir el repositorio, rama `main`, archivo `app.py`.
3. *Advanced settings → Secrets*: pegar el contenido de `secrets.toml.example` con los valores reales.
4. *Deploy*. El link resultante es el que se entrega a los docentes.

## Looker Studio

Crear → Fuente de datos → **PostgreSQL**. Datos en Supabase → botón **Connect** → *Session pooler*
(el host directo `db.xxx.supabase.co` solo funciona con IPv6):

- Host: el del *Session pooler* (`aws-…pooler.supabase.com`), puerto `5432`, base `postgres`
- Usuario: `looker_lectura.<id-del-proyecto>` · Contraseña: la definida en el SQL
- Tabla: `lk_ingresos_detalle` (o el hecho y las dimensiones `lk_*` por separado)

## Demo sugerida (5 minutos)

1. Visitante: Inicio → Reservar hora → confirmar → código de reserva.
2. Acceso abogados con credenciales incorrectas (mensaje específico) y luego correctas.
3. Panel: la cita recién creada aparece en «Próximas citas».
4. Ingresos → subir `plantilla/ejemplo_noviembre_con_errores.xlsx`: 9 filas, 3 válidas ($225.000),
   6 con error con fila, columna y mensaje → guardar las válidas → la cuota 3 de AC_001 pasa a pagada.
5. Volver a subir el mismo archivo: las 3 filas ya guardadas aparecen como posible duplicado.
6. Reportes → noviembre → descargar .xlsx. Mostrar el tablero de Looker Studio.

## Seguridad

- La app usa solo la clave **anon**; la `service_role` nunca se usa ni se publica.
- Las claves van en `st.secrets`, fuera del repositorio.
- Toda tabla tiene RLS: solo un abogado autenticado lee y escribe. El público solo puede ejecutar
  `bloques_disponibles()` y `agendar_reunion()`.
- Looker Studio usa un usuario de solo lectura que ve vistas sin teléfono ni correo.
- Los datos de ejemplo son ficticios.
