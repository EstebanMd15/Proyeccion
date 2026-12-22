"""Calculos del indicador de efectividad de la Proyeccion: por tecnología, agregados y por molécula"""
import numpy as np
import pandas as pd
from Scripts.indicadores import config


CANALES = {  # canal: (demanda proyectada, rotación del canal)
    'Dispensación': ('Demanda_Disp_Mensual', 'Rotacion_Dispensacion'),
    'Distribución': ('Demanda_Rem_Mensual', 'Rotacion_Remisiones'),
}
PROYECTADA_Y_DEMANDADA = 'Proyectada y demandada'
SIN_DEMANDA = 'Proyectada sin demanda'
SIN_PROYECCION = 'Demandada sin proyección'
SIN_CATEGORIA = 'Sin categoría'
SUMAS = ['Proyectado', 'Real', 'Cubierto', 'Error_Unidades',
         'Proyectado_Valor', 'Real_Valor', 'Cubierto_Valor', 'Error_Valor']

def nivel(valor):
    """Semáforo: deseas >= meta, Revisar => tolerancia, Alarma por debajo; sin valor: no aplica"""
    if pd.isna(valor):
        return "No aplica"
    valor = round(valor, 9)   # 0,8999999999999999 es 90 %, como lo ve Excel
    if valor >= config.META_DESEADO:
        return "Deseado"
    return "Revisar" if valor >= config.META_REVISAR else "Alarma"

def por_tecnologia(proy, real, canal):
    """Una fia por código del canal: lo proyectado contra lo real, con sus indicadores."""
    col_demanda, col_rotacion = CANALES[canal]
    p = proy[['Codigo', 'Nombre', 'Codigo_Molecula', 'Categoria Medicamento', col_rotacion, col_demanda, 'Costo Promedio']].rename(columns={
        col_rotacion: 'Categoria ABC', col_demanda: 'Proyectado'})
    df = p.merge(real, on='Codigo', how='outer')
    for c in ['Proyectado', 'Real', 'Entregado', 'Costo Promedio', 'Costo_Reporte']:
        df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
    df = df[(df['Proyectado'] > 0) | (df['Real'] > 0)].copy()   # sin proyeccion ni demanda: no se evalua
    df.insert(0, 'Canal', canal)
    df['Nombre'] = df['Nombre'].fillna(df['Nombre_Reporte'])
    df['Codigo_Molecula'] = df['Codigo_Molecula'].fillna(df['Codigo'])  # Sin proyeccion: es su propia molécula
    df['Categoria ABC'] = df['Categoria ABC'].replace('-', np.nan).fillna(SIN_CATEGORIA)
    df['Costo'] = df['Costo Promedio'].where(df['Costo Promedio'] > 0, df['Costo_Reporte'])

    P, R = df['Proyectado'], df['Real']
    hay_real = R > 0
    df['Situacion'] = np.select([hay_real & (P > 0), ~hay_real], [PROYECTADA_Y_DEMANDADA, SIN_DEMANDA], SIN_PROYECCION)
    df['Desviacion'] = ((P - R) / R).where(hay_real)
    df['Efectividad'] = (1 - (P - R).abs() / R).clip(lower=0).where(hay_real)
    df['Cobertura'] = (P / R).clip(upper=1).where(hay_real)
    df['Nivel_Efectividad'] = df['Efectividad'].map(nivel)
    df['Nivel_Cobertura'] = df['Cobertura'].map(nivel)
    df['Cubierto'] = np.minimum(P, R)
    df['Error_Unidades'] = (P - R).abs()
    df['Proyectado_Valor'] = P * df['Costo']
    df['Real_Valor'] = R * df['Costo']
    df['Cubierto_Valor'] = df['Cubierto'] * df['Costo']
    df['Error_Valor'] = df['Error_Unidades'] * df['Costo']
    df['Sobreproyectado_Valor'] = (P - R).clip(lower=0) * df['Costo']
    return df.drop(columns='Nombre_Reporte').sort_values(['Error_Unidades', 'Error_Valor'],
                                                                  ascending=False, ignore_index=True)


def _razon(numerador, denominador):
    return numerador / denominador if denominador else np.nan


def indicadores(df):
    """Indicadores agregados de un grupo de tecnologías. Las sumas son el numerador y el denominador."""
    fila = df[SUMAS].sum().to_dict()
    fila['Tecnologias'] = len(df)
    fila['Efectividad_Valor'] = 1 - _razon(fila['Error_Valor'], fila['Real_Valor'])
    fila['Efectividad_Unidades'] = 1 - _razon(fila['Error_Unidades'], fila['Real'])
    fila['Cobertura_Valor'] = _razon(fila['Cubierto_Valor'], fila['Real_Valor'])
    fila['Cobertura_Unidades'] = _razon(fila['Cubierto'], fila['Real'])
    fila['Sesgo_Valor'] = _razon(fila['Proyectado_Valor'], fila['Real_Valor']) - 1
    fila['Sesgo_Unidades'] = _razon(fila['Proyectado'], fila['Real']) - 1
    for c in ['Efectividad_Valor', 'Efectividad_Unidades', 'Cobertura_Valor', 'Cobertura_Unidades']:
        fila[f'Nivel_{c}'] = nivel(fila[c])
    return fila


def resumen(detalle):
    """Global (los dos canales juntos), por canal y por categoría A/M/B dentro de cada canal."""
    filas = [{'Agrupacion': 'Global', 'Canal': 'Todos', 'Categoria ABC': 'Todas', **indicadores(detalle)}]
    for canal, d in detalle.groupby('Canal', sort=False):
        filas.append({'Agrupacion': 'Canal', 'Canal': canal, 'Categoria ABC': 'Todas', **indicadores(d)})
        for categoria, dc in d.groupby('Categoria ABC'):
            filas.append({'Agrupacion': 'Categoría', 'Canal': canal, 'Categoria ABC': categoria,
                          **indicadores(dc)})
    return pd.DataFrame(filas)


def por_molecula(detalle):
    """Efectividad por molécula y canal, en valor: lo que un código no vendió lo pudo vender su hermano."""
    m = detalle.groupby(['Canal', 'Codigo_Molecula'], as_index=False)[['Proyectado_Valor', 'Real_Valor']].sum()
    hay_real = m['Real_Valor'] > 0
    m['Efectividad_Molecula'] = (1 - (m['Proyectado_Valor'] - m['Real_Valor']).abs() / m['Real_Valor']) \
        .clip(lower=0).where(hay_real)
    m['Cobertura_Molecula'] = (m['Proyectado_Valor'] / m['Real_Valor']).clip(upper=1).where(hay_real)
    m['Nivel_Molecula'] = m['Efectividad_Molecula'].map(nivel)
    return m.sort_values('Real_Valor', ascending=False, ignore_index=True)


def acciones(detalle):
    """Acción sugerida de cada tecnología: por encima, por debajo o sin proyección. Si otro código de la
    misma molécula (en el mismo canal) quedó al revés, lo nombra: la demanda pudo pasar de uno al otro."""
    d = detalle
    encima, debajo = d['Proyectado'] > d['Real'], d['Proyectado'] < d['Real']
    claves = list(zip(d['Canal'], d['Codigo_Molecula']))

    def hermanos(mascara):
        """Por cada fila, los códigos de su molécula que cumplen la máscara (hasta 3)."""
        g = d[mascara].groupby(['Canal', 'Codigo_Molecula'])['Codigo'].agg(
            lambda s: ', '.join(s.astype(str).head(3)))
        return pd.Series([g.get(k, '') for k in claves], index=d.index)

    hermanos_debajo, hermanos_encima = hermanos(debajo), hermanos(encima)
    accion = pd.Series('', index=d.index)
    accion[encima] = config.ACCION_ENCIMA
    accion[debajo] = config.ACCION_DEBAJO
    accion[d['Situacion'] == SIN_PROYECCION] = config.ACCION_SIN_PROYECCION
    con = encima & (hermanos_debajo != '')
    accion[con] = [config.ACCION_ENCIMA_HERMANO.format(codigos=c) for c in hermanos_debajo[con]]
    con = debajo & (hermanos_encima != '')
    accion[con] = [config.ACCION_DEBAJO_HERMANO.format(codigos=c) for c in hermanos_encima[con]]
    return accion


def evaluar(proy, real_disp, real_dist):
    """Devuelve (detalle por tecnología, resumen, por molécula)."""
    detalle = pd.concat([por_tecnologia(proy, real_disp, 'Dispensación'),
                         por_tecnologia(proy, real_dist, 'Distribución')], ignore_index=True)
    moleculas = por_molecula(detalle)
    detalle = detalle.merge(moleculas[['Canal', 'Codigo_Molecula', 'Efectividad_Molecula']],
                            on=['Canal', 'Codigo_Molecula'], how='left')
    detalle['Accion'] = acciones(detalle)
    return detalle, resumen(detalle), moleculas