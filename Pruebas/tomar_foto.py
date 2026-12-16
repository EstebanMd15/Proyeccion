"""Guarda la foto de cada modulo con los archivos de Datos/PRUEBAS.
Correr SOLO cuando el resultado actual es el correcto:
    python -m Pruebas.tomar_foto                  -> las 3 fotos
    python -m Pruebas.tomar_foto abastecimiento   -> solo esa (proyeccion, abastecimiento, mejor_opcion)"""
import sys

import pandas as pd

from Pruebas.conftest import FOTOS, correr_proyeccion, hojas_proyeccion, correr_abastecimiento, correr_mejor_opcion

MODULOS = {
    'proyeccion': lambda: hojas_proyeccion(correr_proyeccion()),
    'abastecimiento': correr_abastecimiento,
    'mejor_opcion': correr_mejor_opcion,
}

if __name__ == '__main__':
    for modulo in sys.argv[1:] or MODULOS:
        hojas = MODULOS[modulo]()
        pd.to_pickle(hojas, FOTOS[modulo])
        print(f'--- {modulo}')
        for nombre, df in hojas.items():
            print(f'{nombre}: {len(df)} filas, {len(df.columns)} columnas')
        print(f'Foto guardada en {FOTOS[modulo]}')
