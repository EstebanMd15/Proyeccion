"""Configuración del módulo Indicadores (efectividad de la Proyección)."""
from Scripts.comun.config import SUFIJO_EXCLUIDO  # documentos AA: el mismo que excluye la Proyección

META_DESEADO = 0.95 # Verde: nivel deseado
META_REVISAR = 0.90 # Amarillo: revisar. por debajo: Rojo, alarma
BODEGA_EXCLUIDA = 'BODEGA PENDIENTES NEPS' #bodega de pendientes
RESPONSABLE = 'Compras' # Responsable por defecto en las oportunidades de mejora

# Fase 5: Top y oportunidades de mejora
N_TOP = 20                    # códigos por lista (por encima y por debajo, en cada canal)
UMBRAL_SESGO = 0.10           # sesgo en unidades de una categoría A/M/B que se vuelve oportunidad (+/-)
UMBRAL_CONCENTRACION = 0.50   # si el Top concentra esta parte del error del canal, es oportunidad

# Acción sugerida de cada tecnología; {codigos} = los otros códigos de la misma molécula
ACCION_ENCIMA = 'Revisar rotación y tendencia: se proyectó de más.'
ACCION_ENCIMA_HERMANO = ('Otro código de la misma molécula quedó por debajo ({codigos}): la demanda pudo pasar '
                         'a ese código. Revisar la sustitución y proyectar por molécula.')
ACCION_DEBAJO = 'Revisar crecimiento de la demanda o pendientes no proyectados.'
ACCION_DEBAJO_HERMANO = ('Otro código de la misma molécula quedó por encima ({codigos}): la demanda pudo venir '
                         'de ese código. Revisar la sustitución y proyectar por molécula.')
ACCION_SIN_PROYECCION = 'Código nuevo o sin historia: incluirlo en la Proyección.'
HOJAS_PROYECCION = ['Todo REST CEDI', 'Todo']
COLS_PROYECCION = ['Codigo', 'Nombre', 'Codigo_Molecula', 'Categoria Medicamento', 'Rotacion_Dispensacion',
                   'Rotacion_Remisiones', 'Demanda_Disp_Mensual', 'Demanda_Rem_Mensual', 'Costo Promedio']
