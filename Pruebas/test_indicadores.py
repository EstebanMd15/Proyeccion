"""Pruebas del módulo Indicadores. Correr desde la raiz:  python -m pytest Pruebas"""
import pandas as pd
import pytest

from Pruebas.conftest import DATOS, _faltan
from Scripts.comun import db
from Scripts.indicadores import config, entradas

COLUMNAS = ['Codigo', 'Nombre_Reporte', 'Excluida', 'Filas', 'Real_Unidades', 'Entregado', 'Costo_Total']


@pytest.fixture
def base(monkeypatch):
    """Base falsa: anota con qué parámetros se consultó cada canal."""
    pedidos = {}

    def dispensacion(params):
        pedidos['disp'] = params
        return pd.DataFrame([['M001', 'A', '', 3, 100, 90, 900],
                             ['M001', 'A', 'Redispensación AA', 1, 20, 20, 200],
                             ['M002', 'B', 'Bodega pendientes', 1, 5, 5, 50]], columns=COLUMNAS)

    def distribucion(params):
        pedidos['dist'] = params
        return pd.DataFrame([['M001', 'A', '', 2, 40, 30, 600],
                             ['M003', 'C', '', 1, 10, 0, 0]], columns=COLUMNAS)

    monkeypatch.setattr(db, 'consultar_real_dispensacion', dispensacion)
    monkeypatch.setattr(db, 'consultar_real_distribucion', distribucion)
    return pedidos


def test_mes_evaluado_es_el_mes_anterior():
    assert str(entradas.mes_evaluado('2026-12-18')) == '2026-11'
    assert str(entradas.mes_evaluado('2027-01-02')) == '2026-12'


def test_real_excluye_lo_que_no_cuenta(base):
    disp, dist, excluidas = entradas.real_del_mes(pd.Period('2026-11', freq='M'))
    assert disp.set_index('Codigo')['Real'].to_dict() == {'M001': 100}, 'AA y bodega de pendientes no cuentan'
    assert disp.set_index('Codigo')['Costo_Reporte']['M001'] == 10          # 900 / 90
    assert dist.set_index('Codigo')['Costo_Reporte']['M003'] == 0           # sin entregas: sin costo
    assert set(excluidas['Excluida']) == {'Redispensación AA', 'Bodega pendientes'}


def test_real_consulta_los_periodos_del_mes(base):
    entradas.real_del_mes(pd.Period('2026-12', freq='M'))
    assert base['disp']['periodo'] == '2026_12' and base['disp']['mes_fecha'] == '12/2026'
    assert base['dist']['periodo'] == '2026-12' and base['dist']['siguiente'] == '2027-01'


def test_proyeccion_trae_las_columnas_del_indicador():
    _faltan(['proyeccion.xlsx'])
    df = entradas.leer_proyeccion(DATOS / 'proyeccion.xlsx')
    assert set(config.COLS_PROYECCION) <= set(df.columns)