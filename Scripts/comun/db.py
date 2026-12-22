import pandas as pd
from sqlalchemy import create_engine, text
from Scripts.comun import config

_engine = None

def get_engine():
    global _engine
    if _engine is None:
        if not config.DB_URL:
            raise RuntimeError("Falta la variable de entorno PROYECCION_DB_URL")
        _engine = create_engine(config.DB_URL, pool_pre_ping=True)
    return _engine

SQL_DISPENSACION = text("""
SELECT PERIODO, CODIGO_ARTICULO AS CODIGO , MAX(DESCRIPCION) AS DESCRIPCION, MAX(PRESENTACION) AS PRESENTACION,
    MAX(`GRUPO`) AS `GRUPO`, SIGLA_COMERCIAL_CLIENTE, TIPO_SERVICIO,
    SUM(CANTIDAD_PRESCRITA) AS CONSUMO_TOTAL 
FROM DISPENSACION_ACUM
    WHERE PERIODO BETWEEN :desde AND :hasta
      AND (DOCUMENTO IS NULL OR TRIM(DOCUMENTO) NOT LIKE :sufijo)
GROUP BY PERIODO, CODIGO_ARTICULO, SIGLA_COMERCIAL_CLIENTE, TIPO_SERVICIO
ORDER BY PERIODO ASC, CONSUMO_TOTAL DESC
""")

SQL_REMISIONES = text("""
SELECT PERIODO, CODIGO, MAX(DESCRIPCION) AS DESCRIPCION, MAX(PRESENTACION) AS PRESENTACION,
       SUM(CANTIDAD_PEDIDA_POR_EL_CLIENTE) AS CONSUMO_TOTAL_GENERAL
FROM REMISIONES_ACUM
WHERE PERIODO BETWEEN :desde AND :hasta
GROUP BY PERIODO, CODIGO
ORDER BY PERIODO ASC, CONSUMO_TOTAL_GENERAL DESC
""")

SQL_ABASTECIMIENTO = text("""
SELECT
PERIODO,
CODIGO_AUTORIZADO AS 'CODIGO PADRE', 
CODIGO_ARTICULO AS 'CODIGO', 
CODIGO_BODEGA AS 'CODIGO BODEGA', 
UPPER(TRIM(REGEXP_REPLACE(MAX(BODEGA_ENCABEZADO),'[[:space:]]+', ' '))) AS 'SUCURSAL', 
MAX(DESCRIPCION) AS DESCRIPCION,
MAX(PRESENTACION) AS PRESENTACION, 
MAX(`GRUPO`) AS `GRUPO`, 
MAX(SIGLA_COMERCIAL_CLIENTE) AS SIGLA_COMERCIAL_CLIENTE, 
MAX(TIPO_SERVICIO) AS TIPO_SERVICIO,
SUM(CANTIDAD_PRESCRITA) AS 'CONSUMO TOTAL',
SUM(SUM(CANTIDAD_PRESCRITA)) OVER(
PARTITION BY PERIODO, CODIGO_AUTORIZADO) AS 'CONSUMO TOTAL PADRE'
FROM DISPENSACION_ACUM WHERE PERIODO BETWEEN :desde AND :hasta
    AND (DOCUMENTO IS NULL OR TRIM(DOCUMENTO) NOT LIKE :sufijo)
GROUP BY PERIODO, CODIGO_AUTORIZADO, CODIGO_ARTICULO, CODIGO_BODEGA 
ORDER BY PERIODO, `CONSUMO TOTAL` DESC;""")

SQL_REAL_DISPENSACION = text("""
SELECT codigo_articulo AS Codigo, MAX(descripcion) AS Nombre_Reporte,
CASE WHEN bodega_encabezado LIKE :bodega OR BODEGA_DETALLE LIKE :bodega THEN 'BODEGA PENDIENTES NEPS'
WHEN TRIM(DOCUMENTO) LIKE :sufijo THEN 'AA' 
WHEN ESTADO <> 'Activo' THEN 'Anulado'
ELSE '' END AS Excluida,
COUNT(*) AS Filas, SUM(cantidad_prescrita) AS Real_Unidades,
       SUM(unidades) AS Entregado, SUM(costo_total) AS Costo_Total
FROM DISPENSACION_ACUM
WHERE periodo = :periodo AND SUBSTRING(fecha_origen_dispensacion, 4, 7) = :mes_fecha
GROUP BY codigo_articulo, Excluida
""")

SQL_REAL_DISTRIBUCION = text("""
SELECT codigo AS Codigo, MAX(descripcion) AS Nombre_Reporte,
       CASE WHEN estado <> 'A' THEN 'Anulado' ELSE '' END AS Excluida,
       COUNT(*) AS Filas, SUM(cantidad_pedida_por_el_cliente) AS Real_Unidades,
       SUM(unidades_remisionadas_al_cliente) AS Entregado, SUM(total_costo) AS Costo_Total
FROM REMISIONES_ACUM
WHERE periodo IN (:periodo, :siguiente)
  AND (LEFT(fecha_y_hora_remision, 7) = :mes_fecha
       OR ((fecha_y_hora_remision IS NULL OR fecha_y_hora_remision = '') AND periodo = :periodo))
GROUP BY codigo, Excluida
""")

def consultar_abastecimiento(desde, hasta):
    """Consumo por bodega sin los documentos AA, igual que la Proyeccion."""
    return pd.read_sql(SQL_ABASTECIMIENTO, get_engine(),
                       params={'desde': desde, 'hasta': hasta, 'sufijo': f'%{config.SUFIJO_EXCLUIDO}'})

def consultar_dispensacion(desde, hasta):
    """Consumo de Dispensacion sin los documentos AA. Una fila sin documento si cuenta."""
    return pd.read_sql(SQL_DISPENSACION, get_engine(),
                       params={'desde': desde, 'hasta': hasta, 'sufijo': f'%{config.SUFIJO_EXCLUIDO}'})

def consultar_remisiones(desde, hasta):
    desde = desde.replace('_','-')
    hasta = hasta.replace('_','-')
    return pd.read_sql(SQL_REMISIONES, get_engine(), params={'desde': desde, 'hasta': hasta})

def periodos_cargados():
    eng = get_engine()
    disp = pd.read_sql(text("SELECT DISTINCT PERIODO FROM DISPENSACION_ACUM ORDER BY PERIODO"),eng)["PERIODO"].astype(str).tolist()
    rem = pd.read_sql(text("SELECT DISTINCT PERIODO FROM REMISIONES_ACUM ORDER BY PERIODO"), eng)["PERIODO"].astype(str).tolist()
    return {"dispensacion": disp, "remisiones": rem}

def consultar_real_dispensacion(params):
    return pd.read_sql(SQL_REAL_DISPENSACION, get_engine(), params=params)

def consultar_real_distribucion(params):
    return pd.read_sql(SQL_REAL_DISTRIBUCION, get_engine(), params=params)
