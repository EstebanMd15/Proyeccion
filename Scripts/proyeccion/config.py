RUTA_MAESTRO = 'Datos/Maestras/ListaArticulos_31-08-2026.xls'
RUTA_DISPENSACION = 'Datos/Dispensacion/ROTACION CON AGOSTO - PRUEBA.xlsx'
RUTA_REMISIONES = 'Datos/Remisiones/Rotacion_Remisiones_A_Julio.xlsx'
RUTA_STOCK_BODEGA = 'Datos/Valorizados/Valorizado_CEDI_21-08-2026.xls'
RUTA_STOCK_PUNTOS = 'Datos/Valorizado_Puntos/Valorizado_Puntos_21-08-2026.xls'
RUTA_MOLECULAS = 'Datos/Molecula_Compra/Molecula_Compra_14-08-2026.xlsx'
RUTA_PENDIENTES_DISP = 'Datos/Pendientes Dispensacion/Pendientes Dispensacion 28-09-2026.csv'
RUTA_PENDIENTES_REM = 'Datos/Pendientes Comercial/Pendientes Comercial 28-09-2026.xls'
RUTA_CTO_FOMAG = 'Datos/ABASTECIMIENTO/CTO Fomag/CTO FOMAG 20-11-2026.csv'

COBERTURA_DIAS_DISP = {'A': 30, 'M': 30, 'B': 25,}
LEAD_TIME_DIAS_DISP = 6
DIAS_SEGURIDAD_DISP = 6

COBERTURA_DIAS_REMI = {'A': 40, 'M': 30, 'B': 30,}
LEAD_TIME_DIAS_REMI = 20
DIAS_SEGURIDAD_REMI = 20
# --- Umbrales de la clasificacion de rotacion ABC (metodo de Pareto), en %.
#         A = productos que acumulan hasta UMBRAL_A % del consumo total
#         M = hasta UMBRAL_M %      B = todo el resto
UMBRAL_A = 80
UMBRAL_M = 95
PORCENTAJE_REDONDEO_EMPAQUE = 0.75

# --- Demanda mensual: pesos (ultimo mes, anterior, antepenultimo) de cada canal.
#         En Dispensacion el ultimo mes pesa 80 %: debe estar CERRADO. Con un mes a medias la demanda se hunde.
PESOS_DEMANDA_DISP = (0.80, 0.15, 0.05)
PESOS_DEMANDA_REM = (0.80, 0.15, 0.05)
# --- Aumento de la demanda de Dispensacion segun su rotacion en el canal; la que no este aqui no cambia.
AJUSTE_DEMANDA_DISP = {'A': 1.05, 'M': 1.05}
# --- Lo mismo para Remisiones, segun la rotacion de ese canal.
AJUSTE_DEMANDA_REM = {'A': 1.05, 'M': 1.05}

# --- Criterio de rotacion:  'volumen' (recomendado)  o  'formulas' (obsoleto).
CRITERIO_ROTACION = 'volumen'

# --- Codigos que NO son productos y se excluyen de toda la proyeccion.
#         PREFIJOS = se excluye todo codigo que EMPIECE por alguno de estos.
#         EXACTOS  = se excluye el codigo completo, tal cual.
CODIGOS_EXCLUIDOS_PREFIJOS = ('CONT','PR',)
CODIGOS_EXCLUIDOS_EXACTOS = ('M99999',)
CODIGOS_EXCLUIDOS_NEPS = ('M02272', 'M02948', 'M03146', 'M03176')