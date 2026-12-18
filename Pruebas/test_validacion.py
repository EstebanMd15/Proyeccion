"""Pruebas de la revision de archivos: cada casilla avisa si le subieron un archivo que no es el suyo.
Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import pytest

from Pruebas.conftest import ARCHIVOS, CONTRATO, _abrir, _faltan, REPARTO, MEJOR_OPCION, subir
from Scripts.proyeccion.carga import cargar_datos

# Casillas de la Proyeccion con su archivo de prueba, en el orden de cargar_datos
PROYECCION = dict(zip(['Archivo Maestro', 'Consumo Dispensación', 'Consumo Remisiones', 'Valorizado Bodega (CEDI)',
                       'Valorizado Puntos', 'Molécula de Compra', 'Pendientes Dispensación', 'Pendientes Comercial',
                       'Contrato Fomag'], ARCHIVOS + [CONTRATO]))
# Casilla de la pantalla de cada campo del formulario
CASILLAS_REPARTO = {'consumo': 'Consumo Abastecimiento', 'cedi': 'Valorizado CEDI con Lotes',
                    'proyeccion': 'Excel Proyección', 'transito': 'Traslados en Transito', 'maestro': 'Archivo Maestro',
                    'cto_fomag': 'Contrato FOMAG', 'recibidos': 'Traslados Recibidos',
                    'pendientes': 'Pendientes Dispensación', 'valorizado_puntos': 'Valorizado Puntos'}
CASILLAS_MEJOR_OPCION = {'proyeccion': 'Proyección', 'maestro': 'Maestro', 'lp': 'Lista de Precios',
                         'cto_fomag': 'Contrato Fomag'}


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

def _rotar(archivos):
    """Cada campo recibe el archivo del siguiente."""
    nombres = list(archivos.values())
    return dict(zip(archivos, nombres[1:] + nombres[:1]))


def _problemas_pantalla(ruta, archivos):
    r = subir(ruta, archivos)
    assert r.status_code == 400, r.text[:300]
    return [linea for linea in r.json()['error'].splitlines() if linea.startswith('•')]


@pytest.mark.parametrize('ruta, archivos, casillas', [
    ('/abastecimiento/reparto', REPARTO, CASILLAS_REPARTO),
    ('/compras/mejor-opcion', MEJOR_OPCION, CASILLAS_MEJOR_OPCION)], ids=['reparto', 'mejor_opcion'])
def test_pantalla_todas_las_casillas_avisan(ruta, archivos, casillas):
    """Cada casilla con el archivo de otra: deben salir todas, juntas y una vez cada una."""
    problemas = _problemas_pantalla(ruta, _rotar(archivos))
    for casilla in casillas.values():
        assert sum(p.startswith(f'• {casilla}:') for p in problemas) == 1, f'{casilla}: {problemas}'


def test_reparto_valorizados_cambiados():
    """Valorizado CEDI y Puntos cambiados: avisan las dos casillas."""
    problemas = _problemas_pantalla('/abastecimiento/reparto', {
        **REPARTO, 'cedi': REPARTO['valorizado_puntos'], 'valorizado_puntos': REPARTO['cedi']})
    assert len(problemas) == 2, problemas
    assert problemas[0].startswith('• Valorizado CEDI con Lotes:')
    assert '¿Subiste el Valorizado CEDI?' in problemas[1]

def test_reparto_transito_en_recibidos():
    """El archivo de Transito en la casilla de Recibidos avisa (al reves si se permite)."""
    problemas = _problemas_pantalla('/abastecimiento/reparto', {**REPARTO, 'recibidos': REPARTO['transito']})
    assert len(problemas) == 1, problemas
    assert '¿Subiste los Traslados en Tránsito?' in problemas[0]