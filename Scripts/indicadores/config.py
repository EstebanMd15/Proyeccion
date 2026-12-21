"""Configuración del módulo Indicadores (efectividad de la Proyección)."""
META_DESEADO = 0.95 # Verde: nivel deseado
META_REVISAR = 0.90 # Amarillo: revisar. por debajo: Rojo, alarma
BODEGA_EXCLUIDA = 'BODEGA PENDIENTES NEPS' #bodega de pendientes
SUFIJO_EXCLUIDO = 'AA'  # Dispensacion doble
RESPONSABLE = 'Compras' # Responsable por defecto en las oportunidades de mejora
HOJAS_PROYECCION = ['Todo REST CEDI', 'Todo']
COLS_PROYECCION = ['Codigo', 'Nombre', 'Codigo_Molecula', 'Categoria Medicamento', 'Rotacion_Dispensacion',
                   'Rotacion_Remisiones', 'Demanda_Disp_Mensual', 'Demanda_Rem_Mensual', 'Costo Promedio']
