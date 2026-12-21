"""entradas del indicador de efectividad: la Proyecicón que se sube y el real del mes desde la base."""

import pandas as pd
from Scripts.comun import db
from Scripts.indicadores import config

def mes_evaluado(hoy=None):
    """El mes completo inmediatamente anterios a la fecha de ejecución."""
    return pd.Period(hoy or pd.Timestamp.today(), freq='M') - 1

def _codigo(serie):
    return serie.astype(str).str.strip().str.replace(r'\.0$', '', regex=True)

def leer_proyeccion(archivo):
    """Hoja 'Todo REST CEDI' (o 'TODO' si no está) de la proyección del mes evaluado."""
    libro = pd.ExcelFile(archivo)
    hoja = next((h for h in config.HOJAS_PROYECCION if h in libro.sheet_names), None)
    if hoja is None:
        raise ValueError("no trae la hoja 'Todo REST CEDI' ni 'Todo'")
    df = libro.parse(hoja, skiprows=1)
    for col in ('Codigo', 'Codigo_Molecula'):   # si falta alguna, la revisión de columnas lo avisa
        if col in df.columns:
            df[col] = _codigo(df[col])
    return df

def _por_codigo(df):
    """Suma por codigo solo lo que no se excluye. Costo del reporte = costo total / unidades entregadas."""
    df = df[df['Excluida'] == ''].copy()
    df['Codigo'] = _codigo(df['Codigo'])
    df = df.groupby('Codigo', as_index=False).agg(
        Nombre_Reporte=('Nombre_Reporte', 'first'), Real=('Real_Unidades', 'sum'), Entregado=('Entregado', 'sum'),
        Costo_Total=('Costo_Total', 'sum'))
    df['Costo_Reporte'] = (df['Costo_Total'] / df['Entregado']).where(df['Entregado'] > 0,0)
    return df.drop(columns='Costo_Total')

def _excluidas(df, canal):
    ex = df[df['Excluida'] != ''].groupby('Excluida', as_index=False)[['Filas', 'Real_Unidades']].sum()
    ex.insert(0, 'Canal', canal)
    return ex

def real_del_mes(mes):
    """Real del mes por código. Dispensación = Cantidad Prescrita; Distribución = Cantidad pedida por el cliente.
    Entregado solo de referencia. Devuelve (dispensacion, distribucion, excluidas)."""
    filtros = {'bodega': f'%{config.BODEGA_EXCLUIDA}%', 'sufijo': f'%{config.SUFIJO_EXCLUIDO}'}
    disp = db.consultar_real_dispensacion({**filtros, 'periodo': f'{mes.year}_{mes.month:02d}',
                                           'mes_fecha': f'{mes.month:02d}/{mes.year}'})
    sig = mes + 1
    dist = db.consultar_real_distribucion({**filtros, 'periodo': f'{mes.year}-{mes.month:02d}',
                                           'siguiente': f'{sig.year}-{sig.month:02d}',
                                           'mes_fecha': f'{mes.year}-{mes.month:02d}'})
    vacios = [canal for canal, df in (('dispensación', disp), ('distribución', dist)) if df.empty]
    if vacios:
        raise ValueError(f"La base no tiene datos de {' ni '.join(vacios)} de {mes}.")
    excluidas = pd.concat([_excluidas(disp, 'Dispensación'), _excluidas(dist, 'Distribución')], ignore_index=True)
    return _por_codigo(disp), _por_codigo(dist), excluidas