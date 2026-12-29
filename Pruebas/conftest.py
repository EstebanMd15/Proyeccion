"""Carga los datos y corre cada modulo una sola vez para todas las pruebas.
Los archivos de prueba viven en Datos/PRUEBAS (no se versionan: son datos del negocio)."""
import io
from functools import partial
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from Scripts.proyeccion.carga import cargar_datos
from Scripts.proyeccion.exportar import construir_hojas
from Scripts.proyeccion.motor import ProyeccionProcessor
from Scripts.abastecimiento import motor as motor_abastecimiento, entradas
from Scripts.web import app

DATOS = Path('Datos/PRUEBAS')
FOTOS = {m: DATOS / f'foto_{m}.pkl' for m in ('proyeccion', 'abastecimiento', 'mejor_opcion')}

# ---------------------------------------------------------------- Proyeccion
# Archivos de entrada con nombre FIJO, en el orden de cargar_datos
ARCHIVOS = ['maestro.xls', 'dispensacion.xlsx', 'remisiones.xlsx', 'valorizado_cedi.xls', 'valorizado_puntos.xls',
            'molecula.xlsx', 'pendientes_disp.csv', 'pendientes_com.xls']
CONTRATO = 'cto_fomag.csv'

# Parametros fijos: si cambian en config.py, la foto no cambia por eso
PARAMETROS = dict(cobertura_dias_DISP={'A': 30, 'M': 30, 'B': 25}, lead_time_dias_DISP=6, dias_seguridad_DISP=6,
                  cobertura_dias_REMI={'A': 40, 'M': 30, 'B': 30}, lead_time_dias_REMI=20, dias_seguridad_REMI=20,
                  umbral_A=80, umbral_M=95)

# ---------------------------------------------------------------- Abastecimiento y Mejor Opcion
# Se suben a sus pantallas igual que desde el navegador: {campo del formulario: archivo}
# proyeccion.xlsx es la Proyeccion generada con los archivos de arriba
REPARTO = {'consumo': 'abast_consumo.xlsx', 'cedi': 'abast_valorizado_cedi.xls', 'proyeccion': 'proyeccion.xlsx',
           'transito': 'abast_transito.xls', 'maestro': 'abast_maestro.xls', 'cto_fomag': CONTRATO,
           'recibidos': 'abast_recibidos.xls', 'pendientes': 'abast_pendientes.csv',
           'valorizado_puntos': 'abast_valorizado_puntos.xls'}
# El Reparto descarta los lotes vencidos a la fecha de hoy: se fija la fecha de los archivos
# para que el resultado no cambie con los dias
HOY_ABASTECIMIENTO = '2026-12-03'
MEJOR_OPCION = {'proyeccion': 'proyeccion.xlsx', 'maestro': 'maestro.xls', 'lp': 'lista_precios.xlsx',
                'cto_fomag': CONTRATO}


def _abrir(nombre):
    return io.BytesIO((DATOS / nombre).read_bytes())


def _faltan(nombres):
    """Si falta algun archivo de prueba, la prueba se salta (no falla)."""
    faltan = [n for n in nombres if not (DATOS / n).exists()]
    if faltan:
        pytest.skip(f"Faltan archivos de prueba en {DATOS}: {', '.join(faltan)}")


def correr_proyeccion(con_contrato=True):
    contrato = _abrir(CONTRATO) if con_contrato else None
    datos, codigos = cargar_datos(*[_abrir(n) for n in ARCHIVOS], contrato)
    proc = ProyeccionProcessor(*datos, codigos_fomag=codigos, **PARAMETROS)
    proc.procesar()
    return proc


def hojas_proyeccion(proc):
    """Hojas del Excel de la Proyeccion, sin Parametros (trae la fecha de generacion: cambia en cada corrida)."""
    hojas = construir_hojas(proc)
    hojas.pop('Parametros', None)
    return hojas


def subir(ruta, archivos, sin=(), datos=None):
    """Sube los archivos a una pantalla de la app, igual que el navegador.
    sin = campos que NO se suben; datos = los demas campos del formulario. Devuelve la respuesta (el Excel o el mensaje de error)."""
    archivos = {campo: nombre for campo, nombre in archivos.items() if campo not in sin}
    _faltan(archivos.values())
    files = {campo: (nombre, _abrir(nombre)) for campo, nombre in archivos.items()}
    return TestClient(app).post(ruta, files=files, data=datos)


def hojas_del_excel(respuesta, **leer):
    """Hojas del Excel que devolvio la pantalla, tal como las ve el usuario."""
    assert respuesta.status_code == 200, respuesta.text
    return pd.read_excel(io.BytesIO(respuesta.content), sheet_name=None, **leer)


def correr_abastecimiento():
    lotes_a_la_fecha = partial(entradas.lotes_repartibles_desde_archivo, hoy=HOY_ABASTECIMIENTO)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(motor_abastecimiento, 'lotes_repartibles_desde_archivo', lotes_a_la_fecha)
        hojas = hojas_del_excel(subir('/abastecimiento/reparto', REPARTO))
    hojas.pop('Parametros', None)   # trae la fecha de generacion: cambia en cada corrida
    return hojas


def correr_mejor_opcion():
    # La hoja trae el titulo de cada opcion en la fila 1 y los encabezados en la 2
    return hojas_del_excel(subir('/compras/mejor-opcion', MEJOR_OPCION), skiprows=1)


@pytest.fixture(scope='session')
def proyeccion():
    """Corre la proyeccion UNA vez para todas las pruebas."""
    _faltan(ARCHIVOS + [CONTRATO])
    return correr_proyeccion()


@pytest.fixture(scope='session')
def mc(proyeccion):
    """maestro_consumo de la proyeccion, indexado por codigo"""
    return proyeccion.maestro_consumo.set_index('Codigo')


@pytest.fixture(scope='session')
def abastecimiento():
    """Hojas del Excel de Abastecimiento (Reparto). Se genera UNA vez."""
    return correr_abastecimiento()


@pytest.fixture(scope='session')
def mejor_opcion():
    """Hoja del Excel de Mejor Opcion. Se genera UNA vez."""
    return correr_mejor_opcion()['Mejor Opcion']
