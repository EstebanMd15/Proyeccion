"""Pruebas de los consumos desde la base, sin conectarse a MySQL: la consulta se reemplaza por una falsa.
Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import re

import pandas as pd
import pytest
from sqlalchemy import create_engine, event

from Pruebas.conftest import ARCHIVOS, CONTRATO, DATOS, REPARTO, _abrir, _faltan, subir
from Scripts.proyeccion.carga import cargar_datos
from Scripts.comun import consumos, db

HOY = '2026-12-18'   # mes en curso: 2026_12; el anterior: 2026_11


@pytest.fixture
def base(monkeypatch, tmp_path):
    """Base falsa con datos de 2026_08 a 2026_12. Anota cada mes que se consulta."""
    consultados = []

    def consultar(desde, hasta):
        consultados.append(desde)
        filas = 1 if '2026_08' <= desde <= '2026_12' else 0
        return pd.DataFrame({'PERIODO': [desde] * filas, 'CODIGO': ['M00001'] * filas, 'CONSUMO_TOTAL': [10] * filas})

    monkeypatch.setattr(consumos, 'CARPETA', tmp_path)
    monkeypatch.setattr(consumos, 'CONSULTAS', {'dispensacion': consultar, 'remisiones': consultar,
                                                'abastecimiento': consultar})
    return consultados


def test_consulta_mes_por_mes(base):
    tabla, sin_datos = consumos.consumo('dispensacion', '2026_09', '2026_11', hoy=HOY)
    assert base == ['2026_09', '2026_10', '2026_11']
    assert sorted(tabla['PERIODO']) == ['2026_09', '2026_10', '2026_11'] and sin_datos == []


def test_solo_se_guardan_los_meses_de_hace_2_meses_o_mas(base):
    consumos.consumo('dispensacion', '2026_09', '2026_12', hoy=HOY)
    base.clear()
    consumos.consumo('dispensacion', '2026_09', '2026_12', hoy=HOY)
    assert base == ['2026_11', '2026_12'], 'septiembre y octubre ya debian leerse de lo guardado'


def test_avisa_los_meses_sin_datos(base):
    tabla, sin_datos = consumos.consumo('remisiones', '2026_06', '2026_09', hoy=HOY)
    assert sin_datos == ['2026_06', '2026_07']
    assert not any(p.name.startswith('remisiones_2026_06') for p in consumos.CARPETA.iterdir()), \
        'un mes vacio no se guarda'


@pytest.mark.parametrize('fuente', ['dispensacion', 'abastecimiento'])
def test_no_lee_los_meses_guardados_con_los_documentos_AA(base, fuente):
    viejo = pd.DataFrame({'PERIODO': ['2026_09'], 'CODIGO': ['M00001'], 'CONSUMO_TOTAL': [999]})
    viejo.to_pickle(consumos.CARPETA / f'{fuente}_2026_09.pkl')
    tabla, _ = consumos.consumo(fuente, '2026_09', '2026_09', hoy=HOY)
    assert base == ['2026_09'] and tabla['CONSUMO_TOTAL'].tolist() == [10]


def test_la_proyeccion_y_el_reparto_excluyen_los_documentos_AA(monkeypatch):
    """Corre las consultas reales en una base de prueba (SQLite), no en MySQL."""
    documentos = {'F-100': 1, 'F-100AA': 10, 'F-101AA ': 100, 'AA-102': 1000, None: 10000, '': 100000}
    motor = create_engine('sqlite://')

    @event.listens_for(motor, 'connect')
    def _regexp_replace(conexion, _):   # MySQL la trae; SQLite no
        conexion.create_function('REGEXP_REPLACE', 3, lambda t, patron, por: re.sub(r'\s+', por, t))

    pd.DataFrame({'PERIODO': '2026_08', 'CODIGO_ARTICULO': 'M00001', 'DESCRIPCION': 'X', 'PRESENTACION': 'TAB',
                  'GRUPO': 'G', 'SIGLA_COMERCIAL_CLIENTE': 'NEPS', 'TIPO_SERVICIO': 'EVENTO',
                  'CODIGO_AUTORIZADO': 'M00001', 'CODIGO_BODEGA': '01', 'BODEGA_ENCABEZADO': 'BODEGA  UNO',
                  'DOCUMENTO': list(documentos), 'CANTIDAD_PRESCRITA': list(documentos.values())}
                 ).to_sql('DISPENSACION_ACUM', motor, index=False)
    monkeypatch.setattr(db, 'get_engine', lambda: motor)
    # Solo salen los que terminan en AA; sin documento sí cuenta
    assert db.consultar_dispensacion('2026_08', '2026_08')['CONSUMO_TOTAL'].tolist() == [111001]
    reparto = db.consultar_abastecimiento('2026_08', '2026_08')
    assert reparto['CONSUMO TOTAL'].tolist() == [111001]
    assert reparto['CONSUMO TOTAL PADRE'].tolist() == [111001]


def test_desde_despues_de_hasta_da_error(base):
    with pytest.raises(ValueError, match='posterior'):
        consumos.consumo('dispensacion', '2026_11', '2026_09', hoy=HOY)


# Pantalla: sin los archivos de consumo, la Proyeccion toma la base
PROYECCION_SIN_CONSUMO = {'maestro': ARCHIVOS[0], 'stock_bodega': ARCHIVOS[3], 'stock_puntos': ARCHIVOS[4],
                          'moleculas': ARCHIVOS[5], 'cto_fomag': CONTRATO}
PARAMETROS_PANTALLA = dict(cob_disp_a=30, cob_disp_m=30, cob_disp_b=25, lead_disp=6, seg_disp=6, cob_rem_a=40,
                           cob_rem_m=30, cob_rem_b=30, lead_rem=20, seg_rem=20, umbral_a=80, umbral_m=95,
                           accion='descargar')


def test_pantalla_avisa_los_meses_que_no_estan_en_la_base(base):
    r = subir('/generar', PROYECCION_SIN_CONSUMO, datos={**PARAMETROS_PANTALLA, 'desde': '2026_06', 'hasta': '2026_09'})
    assert r.status_code == 400, r.text[:300]
    error = r.json()['error']
    assert 'Consumo Dispensación: la base no tiene datos de 2026_06, 2026_07.' in error
    assert 'Consumo Remisiones: la base no tiene datos de 2026_06, 2026_07.' in error


def test_pantalla_sin_meses_ni_archivos_da_error(base):
    r = subir('/generar', PROYECCION_SIN_CONSUMO, datos=PARAMETROS_PANTALLA)
    assert r.status_code == 400 and 'Elige los meses de consumo' in r.json()['error'], r.text[:300]


def test_carga_igual_con_la_tabla_de_la_base_que_con_el_archivo():
    """La Proyeccion recibe el consumo como tabla (base) o como archivo: debe quedar igual."""
    _faltan(ARCHIVOS + [CONTRATO])
    tablas = [pd.read_excel(DATOS / n) for n in ARCHIVOS[1:3]]
    con_archivo, _ = cargar_datos(*[_abrir(n) for n in ARCHIVOS], _abrir(CONTRATO))
    con_tabla, _ = cargar_datos(_abrir(ARCHIVOS[0]), *tablas, *[_abrir(n) for n in ARCHIVOS[3:]], _abrir(CONTRATO))
    for i in (1, 2):
        pd.testing.assert_frame_equal(con_archivo[i], con_tabla[i])


# Pantalla del Reparto: sin el archivo de Consumo Abastecimiento toma la base
def test_reparto_avisa_los_meses_que_no_estan_en_la_base(base):
    r = subir('/abastecimiento/reparto', REPARTO, sin=('consumo',), datos={'desde': '2026_06', 'hasta': '2026_09'})
    assert r.status_code == 400, r.text[:300]
    assert 'Consumo Abastecimiento: la base no tiene datos de 2026_06, 2026_07.' in r.json()['error']


def test_reparto_sin_meses_ni_archivo_da_error(base):
    r = subir('/abastecimiento/reparto', REPARTO, sin=('consumo',))
    assert r.status_code == 400 and 'Elige los meses de consumo' in r.json()['error'], r.text[:300]


def test_reparto_pide_al_menos_3_meses(base):
    r = subir('/abastecimiento/reparto', REPARTO, sin=('consumo',), datos={'desde': '2026_10', 'hasta': '2026_11'})
    assert r.status_code == 400 and 'al menos 3 meses' in r.json()['error'], r.text[:300]
    assert base == [], 'no debió consultar la base'
