"""Comparacion de un resultado contra su foto (el resultado guardado cuando estaba bien)."""
import numpy as np
import pandas as pd
import pytest

MAX_ERRORES = 15


def comparar_con_foto(hojas, ruta_foto, llaves):
    """hojas = {nombre: DataFrame} de la corrida actual.
    llaves = {nombre de hoja: columna(s) que identifican cada fila}; la clave '*' aplica a las demas hojas.
    Falla con la lista de diferencias (hojas, columnas, filas y valores)."""
    if not ruta_foto.exists():
        pytest.skip(f'No hay foto: correr  python -m Pruebas.tomar_foto {ruta_foto.stem.removeprefix("foto_")}')
    foto = pd.read_pickle(ruta_foto)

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
        # Se compara fila contra fila por su llave (el orden de las filas puede cambiar con las cantidades)
        llave = llaves.get(nombre, llaves.get('*'))
        a, f = a.set_index(llave), f.set_index(llave)
        nuevos, quitados = a.index.difference(f.index), f.index.difference(a.index)
        if len(nuevos) or len(quitados):
            errores.append(f'{nombre}: {len(nuevos)} filas nuevas (ej: {list(nuevos[:3])}), '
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
    if len(errores) > MAX_ERRORES:   # para que el mensaje se pueda leer
        errores = errores[:MAX_ERRORES] + [f'... y {len(errores) - MAX_ERRORES} diferencias mas']
    assert not errores, 'Cambió el resultado frente a la foto:\n  ' + '\n  '.join(errores)
