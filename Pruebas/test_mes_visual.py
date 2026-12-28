"""La casilla 'Último mes solo visual': el último mes sale en el Excel pero no entra al cálculo."""
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from Pruebas.conftest import ARCHIVOS, CONTRATO, DATOS, PARAMETROS, REPARTO, _abrir, _faltan, hojas_del_excel, subir
from Scripts.abastecimiento.exportar import hoja_consumos
from Scripts.abastecimiento.motor import ponderar_prescrita
from Scripts.proyeccion.carga import cargar_datos
from Scripts.proyeccion.motor import ProyeccionProcessor
from Scripts.web import app


def proyectar(mes_visual, hasta=None):
    _faltan(ARCHIVOS + [CONTRATO])
    entradas = [_abrir(n) for n in ARCHIVOS]
    for i in (1, 2):   # Dispensación y Remisiones
        tabla = pd.read_excel(entradas[i])
        tabla['PERIODO'] = tabla['PERIODO'].astype(str).str.strip().str.replace('-', '_')
        entradas[i] = tabla if hasta is None else tabla[tabla['PERIODO'] < hasta]
    datos, codigos = cargar_datos(*entradas, _abrir(CONTRATO))
    ultimo = max(datos[1]['PERIODO'].max(), datos[2]['PERIODO'].max())
    proc = ProyeccionProcessor(*datos, codigos_fomag=codigos, mes_visual=mes_visual, **PARAMETROS)
    proc.procesar()
    return proc, ultimo


def test_proyeccion_igual_que_sin_ese_mes():
    con, ultimo = proyectar(True)
    sin, _ = proyectar(False, hasta=ultimo)
    a, b = con.maestro_consumo.set_index('Codigo'), sin.maestro_consumo.set_index('Codigo')
    nuevas = [c for c in a if c not in b]
    print('columnas del mes visual:', nuevas)
    assert len(nuevas) == 3 and all(con.etiqueta_mes_visual in c for c in nuevas)
    pd.testing.assert_frame_equal(a[b.columns], b, check_dtype=False)
    assert a[nuevas[0]].sum() > 0


def test_reparto_no_cuenta_el_mes_visual():
    _faltan([REPARTO['consumo']])
    df = pd.read_excel(DATOS / REPARTO['consumo'])
    df['PERIODO'] = df['PERIODO'].astype(str)
    ultimo = df['PERIODO'].max()
    if df['PERIODO'].nunique() < 4:   # el archivo de prueba trae 3 meses: se agrega uno
        df = pd.concat([df, df[df['PERIODO'] == ultimo].assign(PERIODO='2099_01')])
        ultimo = '2099_01'
    llaves = ['CODIGO', 'CODIGO BODEGA']
    con = ponderar_prescrita(df, mes_visual=True).sort_values(llaves).reset_index(drop=True)
    sin = ponderar_prescrita(df[df['PERIODO'] < ultimo]).sort_values(llaves).reset_index(drop=True)
    con = con[con['Ponderado'] > 0].reset_index(drop=True)
    pd.testing.assert_frame_equal(con, sin[sin['Ponderado'] > 0].reset_index(drop=True))
    info = pd.DataFrame({'CODIGO': df['CODIGO'].astype(str).unique(), 'Descripción': ''})
    hoja = hoja_consumos(df, set(), info, mes_visual=True)
    assert sum('(visual)' in c for c in hoja) == 1
    with pytest.raises(ValueError, match='3 periodos'):
        ponderar_prescrita(df[df['PERIODO'] >= sorted(df['PERIODO'].unique())[-3]], mes_visual=True)


def test_la_casilla_esta_en_las_dos_pantallas():
    web = TestClient(app)
    for pagina in ('/proyeccion', '/reparto'):
        assert 'name="mes_visual"' in web.get(pagina).text


def test_reparto_pide_4_meses():
    r = subir('/abastecimiento/reparto', {c: a for c, a in REPARTO.items() if c != 'consumo'},
              datos={'desde': '2026_09', 'hasta': '2026_11', 'mes_visual': 'on'})
    assert r.status_code == 400 and 'al menos 4 meses' in r.json()['error']
