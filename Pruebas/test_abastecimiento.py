"""Pruebas de Abastecimiento (Reparto). Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import numpy as np
import pandas as pd

from Pruebas.conftest import FOTOS, REPARTO, hojas_del_excel, subir
from Pruebas.foto import comparar_con_foto
from Scripts.abastecimiento import config


def _zonas(hojas):
    """Las hojas de zona juntas en una sola tabla."""
    return pd.concat([hojas[zona[:31]] for zona in config.ZONAS_ABASTECIMIENTO])


def _bodegas(glob):
    """Columnas de bodega de la hoja Global ('280 - DISP. ...')."""
    return [c for c in glob.columns if str(c).split(' - ')[0] in config.BODEGAS_ABASTECIMIENTO]


# ----------------------------------------------------------- 1. reglas que siempre deben cumplirse

def test_sin_contrato_fomag_da_error():
    r = subir('/abastecimiento/reparto', REPARTO, sin=['cto_fomag'])
    assert r.status_code == 400 and 'Contrato FOMAG' in r.json()['error'], r.text


def test_global_tiene_todas_las_bodegas_de_config(abastecimiento):
    en_global = {c.split(' - ')[0] for c in _bodegas(abastecimiento['Global'])}
    faltan = set(config.BODEGAS_ABASTECIMIENTO) - en_global
    assert not faltan, f'Bodegas de config que no salen en Global: {sorted(faltan)}'


def test_total_control_es_la_suma_de_las_bodegas(abastecimiento):
    g = abastecimiento['Global']
    malos = g.loc[g[_bodegas(g)].sum(axis=1) != g['Total control'], 'CODIGO']
    assert malos.empty, f'{len(malos)} codigos no cuadran, ej: {list(malos[:5])}'


def test_no_hay_cantidades_negativas(abastecimiento):
    z = _zonas(abastecimiento)
    cantidades = {
        'Global': abastecimiento['Global'][_bodegas(abastecimiento['Global'])],
        'Reservas': abastecimiento['Reservas'][['Disponible', 'Repartido']],
        'Lotes': abastecimiento['Lotes'][['Unidades']],
        'Zonas': z[['Sugerido + Pendiente', 'Solo Sugerido', 'Solo Pendiente']],
    }
    negativos = {h: int((df < 0).sum().sum()) for h, df in cantidades.items() if (df < 0).any().any()}
    assert not negativos, f'Hojas con negativos: {negativos}'


def test_no_reparte_mas_de_lo_disponible(abastecimiento):
    r = abastecimiento['Reservas']
    malos = r.loc[r['Repartido'] > r['Disponible'], 'CODIGO']
    assert malos.empty, f'{len(malos)} codigos reparten de mas, ej: {list(malos[:5])}'


def test_repartido_igual_en_todas_las_hojas(abastecimiento):
    """Lo repartido de cada codigo es lo mismo en Global, Reservas, Lotes y la suma de las zonas."""
    total = abastecimiento['Global'].set_index('CODIGO')['Total control']
    otras = {
        'Reservas': abastecimiento['Reservas'].set_index('CODIGO')['Repartido'],
        'Lotes': abastecimiento['Lotes'].groupby('CODIGO')['Unidades'].sum(),
        'Zonas': _zonas(abastecimiento).groupby('CODIGO')['Sugerido + Pendiente'].sum(),
    }
    for hoja, serie in otras.items():
        codigos = total.index.union(serie.index)
        dif = serie.reindex(codigos, fill_value=0) != total.reindex(codigos, fill_value=0)
        malos = codigos[dif]
        assert len(malos) == 0, f'{hoja} no cuadra con Global en {len(malos)} codigos, ej: {list(malos[:5])}'


def test_sugerido_es_solo_sugerido_mas_solo_pendiente(abastecimiento):
    z = _zonas(abastecimiento)
    malos = z.loc[z['Solo Sugerido'] + z['Solo Pendiente'] != z['Sugerido + Pendiente'], 'CODIGO']
    assert malos.empty, f'{len(malos)} filas no cuadran, ej: {list(malos[:5])}'


def test_pesos_suman_100(abastecimiento):
    total = abastecimiento['Pesos']['% Global'].sum()
    assert np.isclose(total, 100, atol=0.5), f'Los pesos suman {total}'


def test_solo_pendiente_con_dias_distintos_de_30():
    """Donde no hay stock ni envios y se manda todo lo necesario, los pendientes salen completos en Solo Pendiente."""
    dias = {'A': 15, 'M': 20, 'B': 45}
    hojas = hojas_del_excel(subir('/abastecimiento/reparto', REPARTO,
                                  datos={'dias_a': dias['A'], 'dias_m': dias['M'], 'dias_b': dias['B']}))
    z = _zonas(hojas)
    consumo = z['Demanda Mensual'] * z['Rotacion'].map(dias) / 30
    completas = z[(z['Pendientes'] > 0) & (z['Stock Punto'] == 0) & (z['Enviado'] == 0)
                  & (z['Sugerido + Pendiente'] >= consumo + z['Pendientes'] - 1)]
    assert len(completas) > 0
    malos = completas.loc[completas['Solo Pendiente'] < completas['Pendientes'] - 1, 'CODIGO']
    assert malos.empty, f'{len(malos)} filas con pendientes incompletos, ej: {list(malos[:5])}'


# ----------------------------------------------------------- 2. comparacion con la foto

def test_igual_a_la_foto(abastecimiento):
    comparar_con_foto(abastecimiento, FOTOS['abastecimiento'], {
        'Reservas': 'CODIGO', 'Global': 'CODIGO', 'Tránsito': 'CODIGO',
        'Lotes': ['CODIGO', 'CODIGO BODEGA', 'Lote'], 'Pesos': 'CODIGO BODEGA',
        '*': ['CODIGO', 'CODIGO BODEGA'],   # hojas de zona y Consumos
    })
