import pandas as pd
from Scripts.comun.lectura import leer_con_encabezado, leer_csv_pipe

def cargar_datos(RUTA_MAESTRO, RUTA_DISPENSACION, RUTA_REMISIONES, RUTA_STOCK_BODEGA,
                 RUTA_STOCK_PUNTOS, RUTA_MOLECULAS, RUTA_PENDIENTES_DISP=None, RUTA_PENDIENTES_REM=None,):
    maestro = leer_con_encabezado(RUTA_MAESTRO, 'Codigo')
    molecula_compra = leer_con_encabezado(RUTA_MOLECULAS, 'Codigo Articulo')
    consumo_dispensacion = pd.read_excel(RUTA_DISPENSACION)
    consumo_remisiones = pd.read_excel(RUTA_REMISIONES)
    stock_bodega = leer_con_encabezado(RUTA_STOCK_BODEGA, 'Codigo Articulo')
    stock_puntos = leer_con_encabezado(RUTA_STOCK_PUNTOS, 'Codigo Articulo')

    cols_pend_disp = ['Cod. Artículo', 'Cant. Pendiente', 'Npmbre EPS']
    if RUTA_PENDIENTES_DISP is not None:
        pendientes_disp = leer_csv_pipe(RUTA_PENDIENTES_DISP, 'Cod. Artículo',
                                        cols=cols_pend_disp)
    else:
        pendientes_disp = pd.DataFrame(columns=cols_pend_disp)

    cols_pend_rem = ['Código Articulo', 'Pendientes Und']
    if RUTA_PENDIENTES_REM is not None:
        pendientes_rem = leer_con_encabezado(RUTA_PENDIENTES_REM, 'Código Articulo')[cols_pend_rem]
    else:
        pendientes_rem = pd.DataFrame(columns=cols_pend_rem)

    return (maestro, consumo_dispensacion, consumo_remisiones, stock_bodega, stock_puntos,
            molecula_compra, pendientes_disp, pendientes_rem)