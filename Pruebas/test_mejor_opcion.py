"""Pruebas de Mejor Opcion de Compra. Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import numpy as np
import pandas as pd
import pytest

from Pruebas.conftest import DATOS, FOTOS, MEJOR_OPCION, subir
from Pruebas.foto import comparar_con_foto
from Scripts.comun.lectura import leer_con_encabezado, leer_csv_pipe
from Scripts.comun.maestro import medicamentos_comerciales, codigos_fomag_desde_archivo
from Scripts.mejor_opcion.motor import INVIMA_EXCLUIDOS

ESCENARIOS = {'sin CEDI': 'Cantidad a Pedir sin CEDI', 'sin CEDI + Pend': 'Cant. a Pedir sin CEDI + Pend Total'}
OPCIONES = [1, 2, 3]


@pytest.fixture(scope='module')
def maestro():
    m = leer_con_encabezado(DATOS / MEJOR_OPCION['maestro'], 'Codigo')
    m['Codigo'] = m['Codigo'].astype(str).str.strip()
    return m


@pytest.fixture(scope='module')
def contrato(maestro):
    """Codigos habilitados por el contrato FOMAG vigente."""
    cto = leer_csv_pipe(DATOS / MEJOR_OPCION['cto_fomag'], 'Código Articulo',
                        cols=['Nro. Contrato', 'Código Articulo', 'Estado Referencia', 'Codigo Padre', 'Código Cum.1'])
    return set(codigos_fomag_desde_archivo(cto, maestro, medicamentos_comerciales(maestro)))


def _codigos_opciones(mo, filas=None):
    filas = mo.index if filas is None else filas
    cods = pd.concat([mo.loc[filas, f'Op{k} Código Mantis'] for k in OPCIONES]).dropna().astype(str)
    return set(cods[cods != ''])


# ----------------------------------------------------------- 1. reglas que siempre deben cumplirse

def test_sin_contrato_fomag_da_error():
    r = subir('/compras/mejor-opcion', MEJOR_OPCION, sin=['cto_fomag'])
    assert r.status_code == 400 and 'Contrato Fomag' in r.json()['error'], r.text


@pytest.mark.parametrize('esc', ESCENARIOS)
def test_necesidad_es_neps_mas_fomag(mejor_opcion, esc):
    mo = mejor_opcion
    malos = mo.loc[~np.isclose(mo[f'Nec. {esc}'], mo[f'Nec. NEPS-REM {esc}'] + mo[f'Nec. FOMAG {esc}']), 'Código Mantis']
    assert malos.empty, f'{len(malos)} filas no cuadran, ej: {list(malos[:5])}'


def test_toda_la_necesidad_de_la_proyeccion_queda_en_el_archivo(mejor_opcion):
    """Nada se pierde ni se duplica al agrupar por molecula."""
    todo = pd.read_excel(DATOS / MEJOR_OPCION['proyeccion'], sheet_name='Todo REST CEDI', skiprows=1)
    for esc, col in ESCENARIOS.items():
        archivo, proyeccion = mejor_opcion[f'Nec. {esc}'].sum(), todo[col].sum()
        assert np.isclose(archivo, proyeccion), f'Nec. {esc}: {archivo} vs Proyeccion {proyeccion}'


def test_opciones_de_la_mas_barata_a_la_mas_cara(mejor_opcion):
    for k in OPCIONES[:-1]:
        caro = mejor_opcion[f'Op{k} Costo Negociación'] > mejor_opcion[f'Op{k + 1} Costo Negociación']
        malos = mejor_opcion.loc[caro, 'Código Mantis']
        assert malos.empty, f'Opcion {k} mas cara que la {k + 1} en {len(malos)} filas, ej: {list(malos[:5])}'


def test_fomag_solo_con_codigos_del_contrato(mejor_opcion, contrato):
    """Si la fila lleva necesidad FOMAG, la opcion 1 debe estar en el contrato."""
    mo = mejor_opcion
    con_fomag = mo.index[(mo['Nec. FOMAG sin CEDI'] + mo['Nec. FOMAG sin CEDI + Pend'] > 0)
                         & mo['Op1 Código Mantis'].notna()]
    fuera = {str(c) for c in mo.loc[con_fomag, 'Op1 Código Mantis']} - contrato
    assert not fuera, f'{len(fuera)} codigos fuera del contrato reciben FOMAG, ej: {sorted(fuera)[:5]}'


def test_no_ofrece_descontinuados_ni_invima_excluido(mejor_opcion, maestro):
    excluido = (maestro['Descontinuado'].astype(str).str.strip().str.upper().eq('SI')
                | maestro['Estado Invima'].astype(str).str.strip().str.upper().isin(INVIMA_EXCLUIDOS))
    ofrecidos = _codigos_opciones(mejor_opcion) & set(maestro.loc[excluido, 'Codigo'])
    assert not ofrecidos, f'Se ofrecen codigos que no se pueden comprar: {sorted(ofrecidos)[:5]}'


def test_cantidades_sin_negativos_y_sin_lp_vacio(mejor_opcion):
    cols = [f'Op{k} Cant. {esc}' for k in OPCIONES for esc in ESCENARIOS]
    assert not (mejor_opcion[cols] < 0).any().any(), 'Hay cantidades negativas'
    sin_lp = mejor_opcion[mejor_opcion['Estado'] == 'SIN LP']
    assert sin_lp[cols].isna().all().all(), 'Filas SIN LP con cantidades'


# ----------------------------------------------------------- 2. comparacion con la foto

def test_igual_a_la_foto(mejor_opcion):
    comparar_con_foto({'Mejor Opcion': mejor_opcion}, FOTOS['mejor_opcion'],
                      {'*': ['Código Mantis', 'Códigos agrupados']})
