"""Pruebas de la proyeccion. Correr desde la raiz del proyecto:  python -m pytest Pruebas"""
import numpy as np
import pandas as pd
import pytest

from Pruebas.conftest import FOTO, correr_proyeccion
from Scripts.proyeccion.exportar import construir_hojas

SUFIJOS = ['', ' sin CEDI', ' sin PUNTOS']


# ----------------------------------------------------------- 1. reglas que siempre deben cumplirse

def test_sin_contrato_fomag_da_error():
    with pytest.raises(ValueError, match='Contrato FOMAG'):
        correr_proyeccion(con_contrato=False)


def test_no_hay_pedidos_negativos(mc):
    cols = [c for c in mc.columns if c.startswith(('Pedir', 'Cantidad a Pedir'))]
    negativos = {c: int((mc[c] < 0).sum()) for c in cols if (mc[c] < 0).any()}
    assert not negativos, f'Columnas con negativos: {negativos}'


@pytest.mark.parametrize('suf', SUFIJOS)
def test_total_es_dispensacion_mas_remisiones(mc, suf):
    disp = mc['Pedir_Dispensacion_Total' if not suf else f'Pedir Dispensacion Total{suf}']
    remi = mc['Pedir_Remisiones' if not suf else f'Pedir Remisiones{suf}']
    malos = mc.index[mc['Cantidad a Pedir' + suf] != disp + remi]
    assert len(malos) == 0, f'{len(malos)} codigos no cuadran, ej: {list(malos[:5])}'


@pytest.mark.parametrize('suf', SUFIJOS)
def test_homologado_igual_a_cubierto_por_molecula(mc, suf):
    g = mc.groupby('Codigo_Molecula')[['Homologado Molecula' + suf, 'Cubierto Molecula' + suf]].sum()
    malas = g.index[g.iloc[:, 0] != g.iloc[:, 1]]
    assert len(malas) == 0, f'{len(malas)} moleculas no cuadran, ej: {list(malas[:5])}'


@pytest.mark.parametrize('suf', SUFIJOS)
def test_no_presta_mas_de_su_sobrante(mc, suf):
    sobrante = (-mc['Total Sobrantes' + suf]).clip(lower=0)
    malos = mc.index[mc['Homologado Molecula' + suf] > sobrante]
    assert len(malos) == 0, f'{len(malos)} codigos prestan de mas, ej: {list(malos[:5])}'


def test_consumo_3_meses_cuadra_con_la_fuente(proyeccion, mc):
    disp, rem = proyeccion.consumo_dispensacion, proyeccion.consumo_remisiones
    meses = sorted(disp['PERIODO'].unique())[-3:]
    c3m = proyeccion.cols_consumo_3m
    for i, mes in enumerate(meses):
        d = disp[disp['PERIODO'] == mes]
        esperado = {
            'NEPS': d[d['Segmento'].isin(['NEPS - CAPITA', 'NEPS - EVENTO'])]['Consumo_Dispensacion'].sum(),
            'FOMAG': d[d['Segmento'] == 'FOMAG - EVENTO']['Consumo_Dispensacion'].sum(),
            'REMISIONES': rem[rem['PERIODO'] == mes]['Consumo_Remisiones'].sum(),
        }
        for contrato, total in esperado.items():
            col = c3m[contrato][i]
            assert np.isclose(mc[col].sum(), total), f'{col}: {mc[col].sum()} vs fuente {total}'


# ----------------------------------------------------------- 2. comparacion con la foto

def test_igual_a_la_foto(proyeccion):
    if not FOTO.exists():
        pytest.skip('No hay foto: correr  python -m Pruebas.tomar_foto')
    foto = pd.read_pickle(FOTO)
    hojas = construir_hojas(proyeccion)
    hojas.pop('Parametros', None)

    errores = []
    if list(hojas) != list(foto):
        errores.append(f'Hojas distintas: ahora {list(hojas)} / foto {list(foto)}')
    for nombre in foto:
        if nombre not in hojas:
            continue
        a, f = hojas[nombre], foto[nombre]
        if list(a.columns) != list(f.columns):
            nuevas = [c for c in a.columns if c not in f.columns]
            faltan = [c for c in f.columns if c not in a.columns]
            errores.append(f'{nombre}: columnas distintas. Nuevas: {nuevas} | Faltan: {faltan}'
                           + ('' if nuevas or faltan else ' | Cambió el orden'))
            continue
        # Se compara codigo contra codigo (las hojas se ordenan por cantidad: el orden puede cambiar)
        # Pedido_Molecula: un mismo Codigo_Molecula puede venir con dos nombres
        llave = 'Codigo' if 'Codigo' in f.columns else ['Codigo_Molecula', 'Molecula']
        a, f = a.set_index(llave), f.set_index(llave)
        nuevos, quitados = a.index.difference(f.index), f.index.difference(a.index)
        if len(nuevos) or len(quitados):
            errores.append(f'{nombre}: {len(nuevos)} {llave} nuevos (ej: {list(nuevos[:3])}), '
                           f'{len(quitados)} ya no estan (ej: {list(quitados[:3])})')
        comunes = f.index.intersection(a.index)
        a, f = a.loc[comunes], f.loc[comunes]
        for col in f.columns:
            x, y = a[col], f[col]
            if pd.api.types.is_numeric_dtype(y) and pd.api.types.is_numeric_dtype(x):
                distintos = ~np.isclose(x.astype(float), y.astype(float), equal_nan=True)
            else:
                # vacios (NaN / None / <NA>) cuentan como iguales
                distintos = x.astype(object).fillna('').astype(str) != y.astype(object).fillna('').astype(str)
            if distintos.any():
                ej = [f'{c}: {f.at[c, col]} -> {a.at[c, col]}' for c in comunes[distintos][:3]]
                errores.append(f'{nombre} / {col}: {int(distintos.sum())} filas distintas. Ej: {ej}')
    assert not errores, 'Cambió el resultado frente a la foto:\n  ' + '\n  '.join(errores)