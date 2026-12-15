"""Carga los datos y corre la proyeccion una sola vez para todas las pruebas"""
import io
from pathlib import Path

import pytest

from Scripts.proyeccion.carga import cargar_datos, cargar_codigos_fomag
from Scripts.proyeccion.motor import ProyeccionProcessor

DATOS = Path('Datos/PRUEBAS')
FOTO = DATOS / 'foto_proyeccion.pkl'

#Archivo de entrada con nombre FIJO, en el orden de cargar_datos
ARCHIVOS = ['maestro.xls', 'dispensacion.xlsx', 'remisiones.xlsx', 'valorizado_cedi.xls', 'valorizado_puntos.xls', 'molecula.xlsx',
            'pendientes_disp.csv', 'pendientes_com.xls']
CONTRATO = 'cto_fomag.csv'

#Parametros fijos: si cambian en config.py, la foto no cambia por eso
PARAMETROS = dict(cobertura_dias_DISP={'A': 30, 'M': 30, 'B': 25}, lead_time_dias_DISP=6,
                  dias_seguridad_DISP=6,
                  cobertura_dias_REMI={'A':40, 'M':30, 'B': 30}, lead_time_dias_REMI=20, dias_seguridad_REMI=20,
                  umbral_A=80, umbral_M=95,)

def _abrir(nombre):
    return io.BytesIO((DATOS / nombre).read_bytes())

def correr_proyeccion(con_contrato=True):
    datos = cargar_datos(*[_abrir(n) for n in ARCHIVOS])
    codigos = cargar_codigos_fomag(_abrir(CONTRATO), datos[0]) if con_contrato else None
    proc = ProyeccionProcessor(*datos, codigos_fomag=codigos, **PARAMETROS)
    proc.procesar()
    return proc


@pytest.fixture(scope='session')
def proyeccion():
    """Corre la proyeccion UNA vez para todas las pruebas."""
    faltan = [n for n in ARCHIVOS + [CONTRATO] if not (DATOS / n).exists()]
    if faltan:
        pytest.skip(f"Faltan archivos de prueba en {DATOS}: {", ".join(faltan)}")
    return correr_proyeccion()

@pytest.fixture(scope='session')
def mc(proyeccion):
    """maestro_consumo de la proyeccion, indexado por código"""
    return proyeccion.maestro_consumo.set_index('Codigo')