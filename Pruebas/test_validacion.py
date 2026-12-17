"""Pruebas de la revision de archivos: cada casilla avisa si le subieron un archivo que no es el suyo.
Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import pytest

from Pruebas.conftest import ARCHIVOS, CONTRATO, _abrir, _faltan
from Scripts.proyeccion.carga import cargar_datos

# Casillas de la Proyeccion con su archivo de prueba, en el orden de cargar_datos
PROYECCION = dict(zip(['Archivo Maestro', 'Consumo Dispensación', 'Consumo Remisiones', 'Valorizado Bodega (CEDI)',
                       'Valorizado Puntos', 'Molécula de Compra', 'Pendientes Dispensación', 'Pendientes Comercial',
                       'Contrato Fomag'], ARCHIVOS + [CONTRATO]))


def _problemas(cambios):
    """Carga la Proyeccion cambiando el archivo de algunas casillas; devuelve los problemas reportados."""
    _faltan(PROYECCION.values())
    with pytest.raises(ValueError) as error:
        cargar_datos(*[_abrir(cambios.get(casilla, archivo)) for casilla, archivo in PROYECCION.items()])
    return [linea for linea in str(error.value).splitlines() if linea.startswith('•')]


def test_proyeccion_todas_las_casillas_avisan():
    """Cada casilla con el archivo de otra: deben salir las 9 casillas, juntas y una vez cada una."""
    nombres = list(PROYECCION.values())
    rotados = dict(zip(PROYECCION, nombres[1:] + nombres[:1]))
    problemas = _problemas(rotados)
    for casilla in PROYECCION:
        assert sum(p.startswith(f'• {casilla}:') for p in problemas) == 1, f'{casilla}: {problemas}'


def test_proyeccion_valorizados_cambiados():
    """El Valorizado CEDI y el de Puntos tienen las mismas columnas: se distinguen por la bodega."""
    problemas = _problemas({'Valorizado Bodega (CEDI)': 'valorizado_puntos.xls',
                            'Valorizado Puntos': 'valorizado_cedi.xls'})
    assert len(problemas) == 2, problemas
    assert '¿Subiste el Valorizado Puntos?' in problemas[0]
    assert '¿Subiste el Valorizado CEDI?' in problemas[1]