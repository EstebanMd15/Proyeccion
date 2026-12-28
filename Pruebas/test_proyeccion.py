"""Pruebas de la proyeccion. Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import numpy as np
import pandas as pd
import pytest

from Pruebas.conftest import FOTOS, correr_proyeccion, hojas_proyeccion
from Pruebas.foto import comparar_con_foto
from Scripts.proyeccion import config

SUFIJOS = ['', ' sin CEDI', ' sin PUNTOS']


# ----------------------------------------------------------- 1. reglas que siempre deben cumplirse

def test_sin_contrato_fomag_da_error():
    with pytest.raises(ValueError, match='Contrato FOMAG'):
        correr_proyeccion(con_contrato=False)


def test_no_hay_pedidos_negativos(mc):
    cols = [c for c in mc.columns if c.startswith(('Pedir', 'Cantidad a Pedir'))]
    negativos = {c: int((mc[c] < 0).sum()) for c in cols if (mc[c] < 0).any()}
    assert not negativos, f'Columnas con negativos: {negativos}'


@pytest.mark.parametrize('suf', SUFIJOS)
def test_total_es_dispensacion_mas_remisiones(mc, suf):
    disp = mc['Pedir_Dispensacion_Total' if not suf else f'Pedir Dispensacion Total{suf}']
    remi = mc['Pedir_Remisiones' if not suf else f'Pedir Remisiones{suf}']
    malos = mc.index[mc['Cantidad a Pedir' + suf] != disp + remi]
    assert len(malos) == 0, f'{len(malos)} codigos no cuadran, ej: {list(malos[:5])}'


@pytest.mark.parametrize('suf', SUFIJOS)
def test_homologado_igual_a_cubierto_por_molecula(mc, suf):
    g = mc.groupby('Codigo_Molecula')[['Homologado Molecula' + suf, 'Cubierto Molecula' + suf]].sum()
    malas = g.index[g.iloc[:, 0] != g.iloc[:, 1]]
    assert len(malas) == 0, f'{len(malas)} moleculas no cuadran, ej: {list(malas[:5])}'


@pytest.mark.parametrize('suf', SUFIJOS)
def test_no_presta_mas_de_su_sobrante(mc, suf):
    sobrante = (-mc['Total Sobrantes' + suf]).clip(lower=0)
    malos = mc.index[mc['Homologado Molecula' + suf] > sobrante]
    assert len(malos) == 0, f'{len(malos)} codigos prestan de mas, ej: {list(malos[:5])}'


def test_consumo_3_meses_cuadra_con_la_fuente(proyeccion, mc):
    disp, rem = proyeccion.consumo_dispensacion, proyeccion.consumo_remisiones
    meses = sorted(disp['PERIODO'].unique())[-3:]
    c3m = proyeccion.cols_consumo_3m
    for i, mes in enumerate(meses):
        d = disp[disp['PERIODO'] == mes]
        esperado = {
            'NEPS': d[d['Segmento'].isin(['NEPS - CAPITA', 'NEPS - EVENTO'])]['Consumo_Dispensacion'].sum(),
            'FOMAG': d[d['Segmento'] == 'FOMAG - EVENTO']['Consumo_Dispensacion'].sum(),
            'REMISIONES': rem[rem['PERIODO'] == mes]['Consumo_Remisiones'].sum(),
        }
        for contrato, total in esperado.items():
            col = c3m[contrato][i]
            assert np.isclose(mc[col].sum(), total), f'{col}: {mc[col].sum()} vs fuente {total}'


# ----------------------------------------------------------- 2. comparacion con la foto

@pytest.mark.parametrize('canal, rotacion, pesos, ajuste', [
    ('Disp', 'Rotacion_Dispensacion', config.PESOS_DEMANDA_DISP, config.AJUSTE_DEMANDA_DISP),
    ('Rem', 'Rotacion_Remisiones', config.PESOS_DEMANDA_REM, config.AJUSTE_DEMANDA_REM)])
def test_demanda_igual_que_a_mano(mc, canal, rotacion, pesos, ajuste):
    """Los 3 ultimos meses por sus pesos y, encima, el aumento segun la rotacion del canal."""
    meses = [c for c in mc if c.startswith(f'Consumo_{canal}_')][-3:]
    mano = sum(mc[mes] * peso for mes, peso in zip(reversed(meses), pesos)) * mc[rotacion].map(ajuste).fillna(1)
    assert (mano - mc[f'Demanda_{canal}_Mensual']).abs().max() < 1e-6
    assert mc[rotacion].isin(list(ajuste)).any()


def test_igual_a_la_foto(proyeccion):
    # Pedido_Molecula: un mismo Codigo_Molecula puede venir con dos nombres
    comparar_con_foto(hojas_proyeccion(proyeccion), FOTOS['proyeccion'],
                      {'Pedido_Molecula': ['Codigo_Molecula', 'Molecula'], '*': 'Codigo'})
