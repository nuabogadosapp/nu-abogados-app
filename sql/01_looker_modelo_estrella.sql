-- =====================================================================
-- NU Abogados · Modelo estrella para Looker Studio + usuario de solo lectura
-- Supabase → SQL Editor → ejecutar por partes (PARTE 1, luego PARTE 2).
-- Looker Studio NO debe conectarse con el usuario postgres: usa looker_lectura,
-- que solo puede leer estas vistas (no ve teléfonos ni correos).
-- =====================================================================


-- ---------------------------------------------------------------------
-- PARTE 1 · VISTAS DEL MODELO ESTRELLA (nombres en minúscula para Looker)
-- ---------------------------------------------------------------------

-- Hecho: 1 fila = 1 ingreso validado
create or replace view public.lk_hecho_ingreso as
select
  i.id_ingreso,
  i.fecha_ingreso                          as id_fecha,
  i.id_cliente,
  i.id_caso,
  i.id_cuota,
  cu.id_acuerdo,
  i.materia,
  i.tipo_gestion,
  i.concepto,
  i.medio_pago,
  i.origen,
  i.monto,
  1                                        as cantidad_ingreso
from public.ingreso i
left join public.cuota cu on cu.id_cuota = i.id_cuota;

-- Dimensión cliente (sin teléfono ni correo)
create or replace view public.lk_dim_cliente as
select id_cliente, rut, nombre_completo, fecha_registro::date as fecha_registro
from public.cliente;

-- Dimensión caso
create or replace view public.lk_dim_caso as
select id_caso, rol_causa, materia as materia_caso, coalesce(tribunal, 'Sin tribunal') as tribunal,
       fecha_inicio, estado as estado_caso
from public.caso;

-- Dimensión fecha (2026 y 2027)
create or replace view public.lk_dim_fecha as
select d::date                                   as id_fecha,
       extract(year from d)::int                 as anio,
       extract(month from d)::int                as mes,
       (array['enero','febrero','marzo','abril','mayo','junio','julio','agosto',
              'septiembre','octubre','noviembre','diciembre'])[extract(month from d)::int] as nombre_mes,
       to_char(d, 'YYYY-MM')                     as anio_mes,
       extract(quarter from d)::int              as trimestre,
       extract(isodow from d)::int               as dia_semana
from generate_series(date '2026-01-01', date '2027-12-31', interval '1 day') as d;

-- Dimensión cuota (con acuerdo; copo de nieve parcial cuota → acuerdo)
create or replace view public.lk_dim_cuota as
select v.id_cuota, v.id_acuerdo, v.numero_cuota, v.total_cuotas, v.fecha_vencimiento,
       v.monto_cuota, v.monto_pagado, v.saldo_cuota, v.estado_calculado,
       ap.monto_acordado, ap.fecha_acuerdo, ap.estado as estado_acuerdo, v.nombre_completo
from (
  select cu.id_cuota, cu.id_acuerdo, cu.numero_cuota, ap.total_cuotas, cu.fecha_vencimiento, cu.monto_cuota,
         cl.nombre_completo,
         coalesce(sum(i.monto), 0)                  as monto_pagado,
         cu.monto_cuota - coalesce(sum(i.monto), 0) as saldo_cuota,
         case when coalesce(sum(i.monto), 0) >= cu.monto_cuota then 'pagada'
              when cu.fecha_vencimiento < current_date        then 'vencida'
              else 'pendiente' end                  as estado_calculado
  from public.cuota cu
  join public.acuerdo_pago ap on ap.id_acuerdo = cu.id_acuerdo
  join public.cliente cl      on cl.id_cliente = ap.id_cliente
  left join public.ingreso i  on i.id_cuota = cu.id_cuota
  group by cu.id_cuota, ap.total_cuotas, cl.nombre_completo
) v
join public.acuerdo_pago ap on ap.id_acuerdo = v.id_acuerdo;

-- Tabla plana lista para Looker (hecho + dimensiones ya unidas)
create or replace view public.lk_ingresos_detalle as
select h.id_ingreso, h.id_fecha as fecha_ingreso, f.anio, f.mes, f.nombre_mes, f.anio_mes,
       c.nombre_completo as cliente, c.rut,
       k.rol_causa, k.tribunal,
       h.materia, h.tipo_gestion, h.concepto, h.medio_pago, h.origen,
       h.id_acuerdo, q.numero_cuota,
       h.monto, h.cantidad_ingreso
from public.lk_hecho_ingreso h
join public.lk_dim_cliente c   on c.id_cliente = h.id_cliente
left join public.lk_dim_caso k on k.id_caso = h.id_caso
left join public.lk_dim_cuota q on q.id_cuota = h.id_cuota
join public.lk_dim_fecha f     on f.id_fecha = h.id_fecha;

-- Estas vistas se leen con el dueño (postgres) y saltan RLS:
-- por eso se quitan TODOS los permisos de la API pública (anon / authenticated).
revoke all on public.lk_hecho_ingreso, public.lk_dim_cliente, public.lk_dim_caso,
              public.lk_dim_fecha, public.lk_dim_cuota, public.lk_ingresos_detalle
  from public, anon, authenticated;


-- ---------------------------------------------------------------------
-- PARTE 2 · USUARIO DE SOLO LECTURA PARA LOOKER STUDIO
-- Cambia la contraseña antes de ejecutar. No la pongas en el repositorio,
-- el informe ni la presentación: entrégasela a los docentes por un canal privado.
-- ---------------------------------------------------------------------

create role looker_lectura with login password 'CAMBIAR_POR_UNA_CLAVE_LARGA';

grant usage on schema public to looker_lectura;
grant select on public.lk_hecho_ingreso, public.lk_dim_cliente, public.lk_dim_caso,
                public.lk_dim_fecha, public.lk_dim_cuota, public.lk_ingresos_detalle
  to looker_lectura;


-- ---------------------------------------------------------------------
-- PARTE 3 · VERIFICACIÓN
-- ---------------------------------------------------------------------

-- Debe dar 8 ingresos y $820.000 con los datos de octubre
select count(*) as ingresos, sum(monto) as total from public.lk_ingresos_detalle;

-- Permisos: looker_lectura solo con SELECT; anon y authenticated sin nada
select grantee, table_name, privilege_type
from information_schema.role_table_grants
where table_name like 'lk_%' and grantee <> 'postgres' order by table_name, grantee;
