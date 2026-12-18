"""Pruebas de la lectura de los exportes de Mantis (CSV separado por |) con un archivo pequeño hecho a mano.
Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import io

import pytest

from Scripts.comun.lectura import leer_csv_pipe
from Scripts.comun.validacion import Revision

# Exporte en miniatura: banner, encabezado y 4 filas.
#   fila 2: la Dirección trae un | adentro (1 campo de más)
#   fila 3: la Dirección trae dos | (2 campos de más)
#   fila 4: le faltan los campos del final (como las 'SIN ARTICULO' del Contrato FOMAG)
CSV = (
    'Reporte Pendientes|generado 18-12-2026\n'
    'Bodega|Cod. Artículo|Dirección|Cant. Pendiente|Ciudad\n'
    'B01|1001|CALLE 1|5|CALI\n'
    'B02|1002|CRA 2 | APTO 3|7|BOGOTA\n'
    'B03|1003|AV 4 | TORRE 5 | PISO 6|9|MEDELLIN\n'
    'B04|1004|CALLE 7\n'
)


@pytest.fixture
def csv_mantis(tmp_path):
    ruta = tmp_path / 'pendientes.csv'
    ruta.write_bytes(CSV.encode('latin-1'))
    return ruta


def test_las_columnas_despues_del_texto_quedan_en_su_sitio(csv_mantis):
    df = leer_csv_pipe(csv_mantis, 'Cod. Artículo', col_texto='Dirección')
    assert df['Cant. Pendiente'].tolist()[:3] == ['5', '7', '9']
    assert df['Ciudad'].tolist()[:3] == ['CALI', 'BOGOTA', 'MEDELLIN']


def test_la_columna_de_texto_conserva_el_pipe(csv_mantis):
    df = leer_csv_pipe(csv_mantis, 'Cod. Artículo', col_texto='Dirección')
    assert df.loc[1, 'Dirección'] == 'CRA 2 | APTO 3'
    assert df.loc[2, 'Dirección'] == 'AV 4 | TORRE 5 | PISO 6'


def test_cuenta_las_filas_reparadas(csv_mantis):
    df = leer_csv_pipe(csv_mantis, 'Cod. Artículo', col_texto='Dirección')
    assert df.attrs['filas_reparadas'] == 2


def test_la_cuenta_sobrevive_al_recorte_de_columnas(csv_mantis):
    df = leer_csv_pipe(csv_mantis, 'Cod. Artículo', cols=['Cod. Artículo', 'Ciudad'], col_texto='Dirección')
    assert df.attrs['filas_reparadas'] == 2


def test_fila_corta_queda_vacia_al_final(csv_mantis):
    df = leer_csv_pipe(csv_mantis, 'Cod. Artículo', col_texto='Dirección')
    assert df.loc[3, 'Cod. Artículo'] == '1004'
    assert df.loc[3, ['Cant. Pendiente', 'Ciudad']].isna().all()


def test_lee_el_archivo_subido(csv_mantis):
    """En la pantalla llega el archivo abierto (UploadFile.file), no la ruta"""
    df = leer_csv_pipe(io.BytesIO(csv_mantis.read_bytes()), 'Cod. Artículo', col_texto='Dirección')
    assert df['Ciudad'].tolist()[:3] == ['CALI', 'BOGOTA', 'MEDELLIN']


def test_sin_columna_de_texto_rechaza_el_archivo(csv_mantis):
    with pytest.raises(ValueError, match='2 filas traen campos de más'):
        leer_csv_pipe(csv_mantis, 'Cod. Artículo')


def test_columna_de_texto_que_no_existe(csv_mantis):
    with pytest.raises(ValueError, match="no se encontró la columna de texto 'Observación'"):
        leer_csv_pipe(csv_mantis, 'Cod. Artículo', col_texto='Observación')


def test_sin_la_columna_de_texto_un_archivo_sano_se_lee(tmp_path):
    """La columna de texto solo se exige si hay filas que reparar"""
    ruta = tmp_path / 'sin_direccion.csv'
    ruta.write_bytes('banner\nBodega|Cod. Artículo\nB01|1001\n'.encode('latin-1'))
    df = leer_csv_pipe(ruta, 'Cod. Artículo', col_texto='Dirección')
    assert df['Cod. Artículo'].tolist() == ['1001']


def test_primera_fila_con_un_pipe_de_mas(tmp_path):
    """Sin index_col=False pandas tomaría la Bodega como índice y correría todo el archivo"""
    ruta = tmp_path / 'primera_mala.csv'
    ruta.write_bytes(('banner\nBodega|Cod. Artículo|Dirección|Cant. Pendiente|Ciudad\n'
                      'B02|1002|CRA 2 | APTO 3|7|BOGOTA\n'
                      'B01|1001|CALLE 1|5|CALI\n').encode('latin-1'))
    df = leer_csv_pipe(ruta, 'Cod. Artículo', col_texto='Dirección')
    assert df['Bodega'].tolist() == ['B02', 'B01']
    assert df['Cant. Pendiente'].tolist() == ['7', '5']
    assert df.attrs['filas_reparadas'] == 1


def test_primera_fila_con_un_pipe_de_mas_sin_columna_de_texto(tmp_path):
    ruta = tmp_path / 'primera_mala.csv'
    ruta.write_bytes('banner\nBodega|Cod. Artículo\nB02|1002|X\nB01|1001\n'.encode('latin-1'))
    with pytest.raises(ValueError, match='1 filas traen campos de más'):
        leer_csv_pipe(ruta, 'Cod. Artículo')


def test_el_aviso_llega_a_la_casilla(csv_mantis):
    r = Revision()
    assert r.leer('Contrato FOMAG', leer_csv_pipe, csv_mantis, 'Cod. Artículo') is None
    assert 'Contrato FOMAG' in r.errores[0] and 'campos de más' in r.errores[0]


def test_archivo_sano_no_repara_nada(tmp_path):
    ruta = tmp_path / 'sano.csv'
    ruta.write_bytes('banner\nBodega|Cod. Artículo\nB01|1001\n'.encode('latin-1'))
    df = leer_csv_pipe(ruta, 'Cod. Artículo')
    assert df.attrs['filas_reparadas'] == 0
    assert df['Cod. Artículo'].tolist() == ['1001']
