"""Pruebas del módulo Indicadores. Correr desde la raiz:  python -m pytest Pruebas"""
import pandas as pd
import numpy as np
import pytest

from Pruebas.conftest import DATOS, _faltan
from Scripts.comun import db
from Scripts.indicadores import config, entradas, motor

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

# Fase 2: cálculos. Datos hechos a mano para poder verificar cada número.
PROYECCION = pd.DataFrame({
    'Codigo': ['M001', 'M002', 'M003', 'M005'], 'Nombre': ['Uno', 'Dos', 'Tres', 'Cinco'],
    'Codigo_Molecula': ['MOL1', 'MOL1', 'MOL2', 'MOL3'], 'Categoria Medicamento': ['Institucional'] * 4,
    'Rotacion_Dispensacion': ['A', 'M', 'B', '-'], 'Rotacion_Remisiones': ['-', 'B', '-', '-'],
    'Demanda_Disp_Mensual': [100, 60, 50, 0], 'Demanda_Rem_Mensual': [0, 20, 0, 0],
    'Costo Promedio': [10, 0, 2, 5]})
REAL_DISP = pd.DataFrame({'Codigo': ['M001', 'M002', 'M004'], 'Nombre_Reporte': ['Uno', 'Dos', 'Cuatro'],
                          'Real': [80, 80, 40], 'Entregado': [70, 80, 40], 'Costo_Reporte': [9, 5, 3]})
REAL_DIST = pd.DataFrame({'Codigo': ['M002'], 'Nombre_Reporte': ['Dos'], 'Real': [25], 'Entregado': [25],
                          'Costo_Reporte': [5]})


@pytest.fixture
def resultado():
    return motor.evaluar(PROYECCION, REAL_DISP, REAL_DIST)


def _fila(detalle, canal, codigo):
    return detalle[(detalle['Canal'] == canal) & (detalle['Codigo'] == codigo)].iloc[0]


def test_por_encima_y_por_debajo(resultado):
    detalle = resultado[0]
    encima, debajo = _fila(detalle, 'Dispensación', 'M001'), _fila(detalle, 'Dispensación', 'M002')
    assert (encima['Desviacion'], encima['Efectividad'], encima['Cobertura']) == (0.25, 0.75, 1)
    assert (debajo['Desviacion'], debajo['Efectividad'], debajo['Cobertura']) == (-0.25, 0.75, 0.75)
    assert encima['Nivel_Efectividad'] == 'Alarma' and encima['Nivel_Cobertura'] == 'Deseado'
    assert debajo['Costo'] == 5, 'sin Costo Promedio usa el costo del reporte'


def test_proyectada_sin_demanda(resultado):
    f = _fila(resultado[0], 'Dispensación', 'M003')
    assert f['Situacion'] == motor.SIN_DEMANDA and np.isnan(f['Efectividad'])
    assert f['Nivel_Efectividad'] == 'No aplica' and f['Sobreproyectado_Valor'] == 100   # 50 x $2


def test_demandada_sin_proyeccion(resultado):
    f = _fila(resultado[0], 'Dispensación', 'M004')
    assert f['Situacion'] == motor.SIN_PROYECCION and (f['Efectividad'], f['Cobertura']) == (0, 0)
    assert (f['Nombre'], f['Codigo_Molecula'], f['Categoria ABC'], f['Costo']) == \
           ('Cuatro', 'M004', motor.SIN_CATEGORIA, 3)


def test_sin_proyeccion_ni_demanda_no_se_evalua(resultado):
    detalle = resultado[0]
    assert 'M005' not in set(detalle['Codigo'])
    assert list(detalle.loc[detalle['Canal'] == 'Distribución', 'Codigo']) == ['M002']


def test_detalle_ordenado_por_error_en_valor(resultado):
    d = resultado[0][resultado[0]['Canal'] == 'Dispensación']
    assert d['Error_Valor'].is_monotonic_decreasing and d.iloc[0]['Codigo'] == 'M001'


def test_indicadores_agregados(resultado):
    r = resultado[1].set_index(['Agrupacion', 'Canal', 'Categoria ABC'])
    disp = r.loc[('Canal', 'Dispensación', 'Todas')]
    assert disp['Error_Valor'] == 520 and disp['Real_Valor'] == 1320           # numerador y denominador
    assert disp['Efectividad_Valor'] == pytest.approx(1 - 520 / 1320)
    assert disp['Efectividad_Unidades'] == pytest.approx(0.35)                 # 1 - 130 / 200
    assert disp['Cobertura_Unidades'] == pytest.approx(0.7)                    # 140 / 200
    assert disp['Cobertura_Valor'] == pytest.approx(1100 / 1320)
    assert disp['Sesgo_Unidades'] == pytest.approx(0.05)                       # 210 / 200 - 1
    glob = r.loc[('Global', 'Todos', 'Todas')]
    assert glob['Efectividad_Unidades'] == pytest.approx(1 - 135 / 225)
    assert glob['Efectividad_Valor'] == pytest.approx(1 - 545 / 1445)
    assert r.loc[('Categoría', 'Dispensación', 'A'), 'Efectividad_Unidades'] == pytest.approx(0.75)
    assert r.loc[('Categoría', 'Distribución', 'B'), 'Efectividad_Unidades'] == pytest.approx(0.8)


def test_por_molecula(resultado):
    detalle, _, moleculas = resultado
    mol1 = moleculas.set_index(['Canal', 'Codigo_Molecula']).loc[('Dispensación', 'MOL1')]
    assert mol1['Efectividad_Molecula'] == pytest.approx(1 - 100 / 1200)       # 1300 proyectado vs 1200 real
    assert mol1['Nivel_Molecula'] == 'Revisar'
    assert _fila(detalle, 'Dispensación', 'M001')['Efectividad_Molecula'] == pytest.approx(1 - 100 / 1200)