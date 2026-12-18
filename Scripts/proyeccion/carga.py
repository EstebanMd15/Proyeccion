import pandas as pd
from Scripts.comun.lectura import leer_con_encabezado, leer_csv_pipe
from Scripts.comun.maestro import medicamentos_comerciales, codigos_fomag_desde_archivo, COLS_CTO_FOMAG
from Scripts.comun.validacion import Revision

COLS_PEND_DISP = ['Cod. Artículo', 'Cant. Pendiente', 'Npmbre EPS']
COLS_PEND_REM = ['Código Articulo', 'Pendientes Und']

def _excel_o_tabla(fuente):
    """El consumo llega como archivo subido o como tabla ya consultada en la base."""
    return fuente.copy() if isinstance(fuente, pd.DataFrame) else pd.read_excel(fuente)

def cargar_datos(RUTA_MAESTRO, RUTA_DISPENSACION, RUTA_REMISIONES, RUTA_STOCK_BODEGA, RUTA_STOCK_PUNTOS, RUTA_MOLECULAS,
                 RUTA_PENDIENTES_DISP=None, RUTA_PENDIENTES_REM=None, RUTA_CTO_FOMAG=None):
    """Lee y revisa los archivos de la Proyeccion ANTES de calcular. Si alguno no sirve, sale un error con los problemas de todas las casillas.
    Devuelve (datos para ProyeccionProcessor, codigos del contrato FOMAGo None si no se cargó"""
    r = Revision()
    # Lectura Mestro
    maestro = r.leer('Archivo Maestro', leer_con_encabezado, RUTA_MAESTRO, 'Codigo', columnas=['Codigo', 'Categoria', 'Categoria Medicamento'])

    # Lectura Consumo Dispensacion
    consumo_dispensacion = r.leer('Consumo Dispensación', _excel_o_tabla, RUTA_DISPENSACION, columnas=[
        'PERIODO', 'CODIGO', 'SIGLA_COMERCIAL_CLIENTE', 'TIPO_SERVICIO', 'CONSUMO_TOTAL'])

    # Lectura Consumo Remisiones
    consumo_remisiones = r.leer('Consumo Remisiones', _excel_o_tabla, RUTA_REMISIONES, columnas=['PERIODO', 'CODIGO',
                                                                                               'CONSUMO_TOTAL_GENERAL'])
    # Lectura Stock Bodega
    stock_bodega = r.leer('Valorizado Bodega (CEDI)', leer_con_encabezado, RUTA_STOCK_BODEGA, 'Codigo Articulo',
                          columnas=['Codigo Articulo', 'Unidades', 'Bodega'])
    r.bodega_cedi('Valorizado Bodega (CEDI)', stock_bodega, es_cedi=True) # Revisión si trae CEDI (debe leer CEDI)

    # Lectura Stock Puntos
    stock_puntos = r.leer('Valorizado Puntos', leer_con_encabezado, RUTA_STOCK_PUNTOS, 'Codigo Articulo',
                          columnas=['Codigo Articulo', 'Unidades', 'Bodega'])
    r.bodega_cedi('Valorizado Puntos', stock_puntos, es_cedi=False) # Revision si trea Puntos (debe leer PUNTOS)

    # Lectura Molecula de Compra
    molecula_compra = r.leer('Molécula de Compra', leer_con_encabezado, RUTA_MOLECULAS, 'Codigo Articulo',
                             columnas=['Codigo Articulo', 'Codigo Molecula', 'Descripcion Molecula'])

    # Opcionales: sin archivo quedan vacíos; un archivo sin filas también se acepta
    # Lectura opcional Pendientes Dispensación
    pendientes_disp = pd.DataFrame(columns=COLS_PEND_DISP)
    if RUTA_PENDIENTES_DISP is not None:
        # la Dirección es texto libre: si trae un |, ahí se unen los pedazos
        pendientes_disp = r.leer('Pendientes Dispensación', leer_csv_pipe, RUTA_PENDIENTES_DISP, 'Cod. Artículo',
                                 col_texto='Dirección', columnas=COLS_PEND_DISP, recortar=True, vacio_ok=True)

    # Lectura opcional Pendientes Remisiones
    pendientes_rem = pd.DataFrame(columns=COLS_PEND_REM)
    if RUTA_PENDIENTES_REM is not None:
        pendientes_rem = r.leer('Pendientes Comercial', leer_con_encabezado, RUTA_PENDIENTES_REM, 'Código Articulo',
                                columnas=COLS_PEND_REM, recortar=True, vacio_ok=True)

    # Lectura opcional contrato FOMAG
    cto = None
    if RUTA_CTO_FOMAG is not None:
        cto = r.leer('Contrato Fomag', leer_csv_pipe, RUTA_CTO_FOMAG, 'Código Articulo',
                     columnas=COLS_CTO_FOMAG, recortar=True)
    r.terminar()

    codigos_fomag = (codigos_fomag_desde_archivo(cto, maestro, medicamentos_comerciales(maestro))
                     if cto is not None else None)
    datos = (maestro, consumo_dispensacion, consumo_remisiones, stock_bodega, stock_puntos, molecula_compra, pendientes_disp, pendientes_rem)

    return datos, codigos_fomag
