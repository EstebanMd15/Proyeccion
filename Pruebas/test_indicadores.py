"""Pruebas del módulo Indicadores. Correr desde la raiz:  python -m pytest Pruebas"""
import io

import pandas as pd
import numpy as np
import pytest
from openpyxl import load_workbook
from  fastapi.testclient import TestClient

from Pruebas.conftest import DATOS, _faltan
from Scripts.comun import db
from Scripts.indicadores import config, entradas, exportar, motor
from Scripts.web import app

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


def test_detalle_ordenado_por_error_en_unidades(resultado):
    d = resultado[0][resultado[0]['Canal'] == 'Dispensación']
    assert list(d['Codigo']) == ['M003', 'M004', 'M001', 'M002'], 'error und 50, 40, 20 y 20 (empate: más $ primero)'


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

def test_nivel_en_el_limite():
    assert motor.nivel(1 - abs(2.2 - 2) / 2) == 'Revisar', '0,8999999999999999 es 90 %'


def test_proyeccion_deja_la_molecula_como_texto():
    archivo = io.BytesIO()
    pd.DataFrame({'Codigo': [123.0], 'Codigo_Molecula': [1137.0]}).to_excel(archivo, sheet_name='Todo',
                                                                           startrow=1, index=False)
    df = entradas.leer_proyeccion(archivo)
    assert (df.loc[0, 'Codigo'], df.loc[0, 'Codigo_Molecula']) == ('123', '1137')


# Fase 3: Excel.
def test_nombre_del_archivo():
    assert exportar.nombre_archivo(pd.Period('2026-11', 'M')) == 'Efectividad_Proyeccion_NOVIEMBRE2026.xlsx'


@pytest.fixture
def libro(resultado):
    detalle, _, moleculas = resultado
    archivo = io.BytesIO()
    exportar.exportar(detalle, moleculas, pd.Period('2026-11', 'M'), archivo)
    return load_workbook(archivo)


def test_excel_tiene_las_hojas(libro):
    assert libro.sheetnames == ['Resumen', 'Detalle_Dispensacion', 'Detalle_Distribucion', 'Resumen_Molecula']


def test_detalle_con_formulas(libro):
    ws = libro['Detalle_Dispensacion']
    titulos = [c.value for c in ws[1]]
    assert titulos[:13] == ['Código', 'Nombre', 'Molécula', 'Categoría ABC', 'Proyectado', 'Real', 'Entregado',
                            'Desviación %', 'Efectividad %', 'Cobertura %', 'Nivel Efectividad',
                            'Nivel Cobertura', 'Situación']
    assert [ws.cell(r, 1).value for r in range(2, ws.max_row + 1)] == ['M003', 'M004', 'M001', 'M002']
    assert ws['I2'].value == '=IF(F2>0,MAX(0,1-ABS(E2-F2)/F2),"")'
    assert 'Resumen!$B$3' in ws['K2'].value, 'el nivel usa la meta del Resumen'


def test_resumen_metas_y_filas(libro):
    ws = libro['Resumen']
    assert (ws['B3'].value, ws['B4'].value) == (config.META_DESEADO, config.META_REVISAR)
    assert ws['B3'].fill.fgColor.rgb.endswith('FFFF00')
    filas = [tuple(ws.cell(r, c).value for c in (1, 2, 3)) for r in range(7, ws.max_row + 1)]
    assert filas == [('Global', 'Todos', 'Todas'), ('Canal', 'Dispensación', 'Todas'),
                     ('Categoría', 'Dispensación', 'A'), ('Categoría', 'Dispensación', 'M'),
                     ('Categoría', 'Dispensación', 'B'), ('Categoría', 'Dispensación', motor.SIN_CATEGORIA),
                     ('Canal', 'Distribución', 'Todas'), ('Categoría', 'Distribución', 'B')]
    assert ws['H6'].value == 'Bien proyectado und (Numerador)' and ws['H7'].value == '=F7-G7'
    assert ws['R6'].value == 'Bien proyectado $ (Numerador)' and ws['R7'].value == '=P7-Q7'
    assert 'Detalle_Dispensacion' in ws['F7'].value and 'Detalle_Distribucion' in ws['F7'].value


def test_formato(libro):
    ws = libro['Detalle_Dispensacion']
    for celda in (ws['A1'], ws['B2'], ws['I2']):
        assert (celda.font.name, celda.font.sz, celda.font.i) == ('Calibri', 12, False)
    assert ws['A1'].fill.fgColor.rgb.endswith('D9EAD3')

# Fase 4: pantalla.
def _proyeccion_excel(df=PROYECCION, hoja='Todo REST CEDI'):
    archivo = io.BytesIO()
    df.to_excel(archivo, sheet_name=hoja, startrow=1, index=False)   # la Proyección trae una fila antes de los títulos
    archivo.seek(0)
    return archivo


@pytest.fixture
def pantalla(monkeypatch):
    """La app con el real del mes falso (sin MySQL). Anota qué mes se pidió."""
    pedidos = []
    excluidas = pd.DataFrame({'Canal': ['Dispensación'], 'Excluida': [config.BODEGA_EXCLUIDA], 'Filas': [3],
                              'Real_Unidades': [12]})

    def real_falso(mes):
        pedidos.append(str(mes))
        return REAL_DISP, REAL_DIST, excluidas
    monkeypatch.setattr(entradas, 'real_del_mes', real_falso)
    return TestClient(app), pedidos


def _calcular(cliente, mes='2026-11', archivo=None):
    files = {'proyeccion': ('proyeccion.xlsx', archivo or _proyeccion_excel())}
    return cliente.post('/compras/indicadores', files=files, data={'mes': mes})


def test_pagina_trae_el_mes_anterior(pantalla):
    cliente, _ = pantalla
    resp = cliente.get('/indicadores')
    assert resp.status_code == 200 and f'"{entradas.mes_evaluado()}"' in resp.text


def test_calcular_muestra_el_resumen_y_descarga(pantalla):
    cliente, pedidos = pantalla
    resp = _calcular(cliente)
    assert resp.status_code == 200 and pedidos == ['2026-11']
    pagina = cliente.get(f"/indicadores/resultado/{resp.json()['id']}")
    assert pagina.status_code == 200
    assert 'Noviembre 2026' in pagina.text
    assert '60.6%' in pagina.text and '800' in pagina.text and '1,320' in pagina.text   # efectividad $ disp.
    assert 'data-vista="unidades"' in pagina.text, 'abre en unidades'
    assert '35.0%' in pagina.text and '>200<' in pagina.text   # efectividad und disp.: 70 / 200
    assert config.BODEGA_EXCLUIDA in pagina.text
    excel = cliente.get(f"/indicadores/descargar/{resp.json()['id']}")
    assert 'Efectividad_Proyeccion_NOVIEMBRE2026.xlsx' in excel.headers['content-disposition']
    assert load_workbook(io.BytesIO(excel.content)).sheetnames[0] == 'Resumen'


def test_sin_proyeccion_da_error(pantalla):
    cliente, pedidos = pantalla
    resp = cliente.post('/compras/indicadores', data={'mes': '2026-11'})
    assert resp.status_code == 400 and resp.json()['error'] == 'Falta la Proyección.' and pedidos == []


def test_proyeccion_sin_columnas_da_error(pantalla):
    cliente, pedidos = pantalla
    resp = _calcular(cliente, archivo=_proyeccion_excel(PROYECCION.drop(columns='Demanda_Rem_Mensual')))
    assert resp.status_code == 400 and 'Demanda_Rem_Mensual' in resp.json()['error'] and pedidos == []


def test_mes_sin_cerrar_da_error(pantalla):
    cliente, pedidos = pantalla
    resp = _calcular(cliente, mes=str(entradas.mes_evaluado() + 1))
    assert resp.status_code == 400 and 'todavía no ha cerrado' in resp.json()['error'] and pedidos == []


def test_resultado_vencido(pantalla):
    cliente, _ = pantalla
    resp = cliente.get('/indicadores/resultado/no-existe')
    assert resp.status_code == 200 and 'ya no está disponible' in resp.text
    assert cliente.get('/indicadores/descargar/no-existe').status_code == 404
